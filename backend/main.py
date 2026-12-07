import os
import re
from datetime import datetime, timezone
from collections import defaultdict
from urllib.parse import urlparse, parse_qs

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="AI Clips Finder API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

YOUTUBE_API = "https://www.googleapis.com/youtube/v3"

class AnalyzeRequest(BaseModel):
    url: HttpUrl
    window_seconds: int = 60
    max_results: int = 2000

def youtube_video_id(url: str):
    parsed = urlparse(url)
    host = parsed.netloc.lower().replace("www.", "")
    if host == "youtu.be":
        return parsed.path.strip("/").split("/")[0]
    if host in ("youtube.com", "m.youtube.com", "youtube-nocookie.com"):
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]
        parts = parsed.path.strip("/").split("/")
        if len(parts) >= 2 and parts[0] in ("live", "shorts", "embed"):
            return parts[1]
    return None

def parse_time(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

@app.get("/health")
def health():
    return {"ok": True, "service": "AI Clips Finder API", "youtube_key_configured": bool(os.getenv("YOUTUBE_API_KEY"))}

@app.post("/analyze/youtube-live")
async def analyze_youtube_live(body: AnalyzeRequest):
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise HTTPException(503, "Backend missing YOUTUBE_API_KEY environment variable.")

    video_id = youtube_video_id(str(body.url))
    if not video_id:
        raise HTTPException(400, "Could not recognize a YouTube video/live URL.")

    window = max(15, min(body.window_seconds, 180))
    max_results = max(200, min(body.max_results, 2000))

    async with httpx.AsyncClient(timeout=25) as client:
        video_response = await client.get(
            f"{YOUTUBE_API}/videos",
            params={"part": "snippet,liveStreamingDetails", "id": video_id, "key": api_key},
        )
        if video_response.status_code != 200:
            raise HTTPException(video_response.status_code, "YouTube video lookup failed: " + video_response.text[:300])
        videos = video_response.json().get("items", [])
        if not videos:
            raise HTTPException(404, "YouTube video not found or not accessible.")
        video = videos[0]
        live_details = video.get("liveStreamingDetails", {})
        chat_id = live_details.get("activeLiveChatId")
        if not chat_id:
            raise HTTPException(409, "No active live chat was returned. This first real test supports currently-live broadcasts with chat enabled.")

        chat_response = await client.get(
            f"{YOUTUBE_API}/liveChat/messages",
            params={"liveChatId": chat_id, "part": "snippet,authorDetails", "maxResults": max_results, "key": api_key},
        )
        if chat_response.status_code != 200:
            reason = "YouTube live chat request failed: " + chat_response.text[:350]
            raise HTTPException(chat_response.status_code, reason)
        chat_data = chat_response.json()

    start = parse_time(live_details.get("actualStartTime"))
    messages = []
    buckets = defaultdict(int)
    for item in chat_data.get("items", []):
        snippet = item.get("snippet", {})
        published = parse_time(snippet.get("publishedAt"))
        if not published:
            continue
        text = snippet.get("displayMessage", "")
        if not text:
            continue
        offset = max(0, int((published - start).total_seconds())) if start else None
        messages.append({"published": published, "offset": offset, "text": text})
        if offset is not None:
            buckets[offset // window] += 1

    if not messages:
        return {
            "platform": "YouTube", "video_id": video_id,
            "title": video.get("snippet", {}).get("title", ""),
            "status": "no_messages", "message": "No readable chat messages were returned in this API response.",
            "message_count": 0, "clips": []
        }

    peak = max(buckets.values(), default=0)
    clips = []
    for bucket, count in sorted(buckets.items(), key=lambda pair: pair[1], reverse=True)[:12]:
        begin = max(0, bucket * window - 15)
        end = (bucket + 1) * window + 15
        score = round((count / peak) * 100) if peak else 0
        clips.append({
            "start_seconds": begin,
            "end_seconds": end,
            "start": f"{begin // 3600:02d}:{(begin % 3600) // 60:02d}:{begin % 60:02d}",
            "end": f"{end // 3600:02d}:{(end % 3600) // 60:02d}:{end % 60:02d}",
            "chat_messages": count,
            "score": score,
            "reason": f"{count} chat messages in a {window}-second window"
        })
    clips.sort(key=lambda clip: clip["start_seconds"])

    return {
        "platform": "YouTube",
        "video_id": video_id,
        "title": video.get("snippet", {}).get("title", ""),
        "status": "analyzed_chat",
        "message_count": len(messages),
        "window_seconds": window,
        "clips": clips,
        "limitations": [
            "This first engine ranks chat-density spikes only; it does not yet understand speech or video content.",
            "YouTube's official live-chat API only exposes chat while the broadcast is active.",
            "The returned timecodes are estimates based on message timestamps and the broadcast start time."
        ]
    }

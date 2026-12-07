# AI Clips Finder API

## Deploy
Deploy this repository to Render using the included `render.yaml` blueprint. During setup, provide the secret environment variable `YOUTUBE_API_KEY`. Create a YouTube Data API v3 key in Google Cloud Console and restrict it to the YouTube Data API where possible. Never put this key in frontend JavaScript or commit it to GitHub.

## Test
- `GET /health` confirms the API is running and reports whether the key is configured.
- `POST /analyze/youtube-live` with JSON body: `{"url":"https://www.youtube.com/watch?v=VIDEO_ID"}`

## What works in this first engine
- Resolves a YouTube video ID from common URL formats.
- Looks up an active live chat through YouTube Data API.
- Reads the messages currently returned by the official API.
- Counts messages in time windows and ranks high-density moments.
- Returns candidate timestamps, counts, scores, and reasons.

## Limits
- This requires a YouTube Data API key and an actively-live broadcast with chat enabled.
- It cannot retrieve the ended livestream chat through this endpoint.
- Chat density is only a first-pass signal, not semantic understanding of the moment.
- Audio/transcript analysis and Kick integration are not implemented yet.
- Only analyze content you own or are authorized to analyze.

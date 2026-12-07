# AI Clips Finder

A mobile-friendly prototype that finds candidate highlight moments from YouTube live-chat activity.

## Current implementation

- Mobile-first Arabic web interface.
- Python/FastAPI backend.
- YouTube Data API integration for currently active live chats.
- Chat-density scoring in 60-second windows.
- Candidate timestamps with message counts, scores, reasons, and links to the original video position.
- Render deployment blueprint.

## Deploy the backend

1. Create a YouTube Data API v3 project/key in Google Cloud Console.
2. On Render, create a new Blueprint and select this repository.
3. Add the secret environment variable `YOUTUBE_API_KEY` when Render asks. Do not commit the key or paste it into the website.
4. Deploy the service and copy its public URL.
5. Open the frontend and paste the Render URL into the Backend API field.

Check `/health` on the deployed service. It should return JSON with `ok: true` and `youtube_key_configured: true`.

## Test

Use a currently-live public YouTube broadcast with chat enabled. Paste its URL into the app and run the analysis. The API endpoint is `POST /analyze/youtube-live`.

## Important limitations

- The YouTube API only provides the live chat while the broadcast is active; ended streams cannot be analyzed through this live-chat endpoint.
- The first scoring engine detects chat-density spikes. It does not yet analyze speech, audio, or video semantics.
- Kick integration is not implemented yet.
- The service cannot be considered live-tested until it is deployed with a valid API key and tested against an active broadcast.
- Use only content you own or are authorized to analyze. Never enter platform passwords or session cookies.

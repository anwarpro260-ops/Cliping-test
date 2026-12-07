# AI Clips Finder

A mobile-friendly web app prototype for finding high-engagement moments in YouTube and Kick livestreams and recordings.

## Current status

This first version is a **frontend prototype only**. It validates YouTube/Kick links and explains the workflow. It does not yet fetch videos, read chat, detect highlights, or generate clips.

## Planned workflow

1. Paste a YouTube or Kick URL.
2. Identify the platform and content type.
3. Collect chat activity through authorized official integrations where available.
4. Analyze speech/audio and available video signals.
5. Rank candidate moments and return timestamps with reasons and links to original playback positions.

## Important constraints

- A URL alone does not grant access to private content, livestream chat history, or downloadable video.
- YouTube live-chat access is limited to eligible live broadcasts and official API permissions.
- Kick chat access requires the appropriate official integration and channel authorization.
- Never ask users for platform passwords or session cookies.
- Analyze content you own or have permission to use.
- GitHub Pages hosts the frontend; a separate backend/worker is needed for analysis jobs.

## Run

Open `index.html` in a browser, or publish the repository with GitHub Pages.

## Roadmap

- [x] Mobile-first Arabic interface
- [x] YouTube/Kick URL recognition and basic validation
- [ ] Backend API and job status
- [ ] Authorized YouTube live-chat connector
- [ ] Authorized Kick chat connector
- [ ] Audio/transcript analysis
- [ ] Highlight scoring and timestamp results
- [ ] Open original video at the selected timestamp

# ClipForge AI

AI-powered video clipping and editing platform.

ClipForge AI is an independently developed, cross-device web platform intended to help creators turn long-form videos into engaging short-form content.

## Current status

**Milestone 1:** Responsive Next.js dashboard foundation.  
**Milestone 2 foundation:** FastAPI backend, health endpoint, and a development-only validated local video upload endpoint.

The dashboard upload and URL controls are currently interface placeholders; frontend-to-backend integration and actual video processing are the next steps.

## Cross-device strategy

- Responsive Next.js web interface for desktop, tablet, and mobile browsers.
- Server-side video processing so users do not need powerful devices.
- Browser uploads with progress and resumable/cloud upload support planned.
- Separate API and worker services for long-running media jobs.

## Tech stack

- Frontend: Next.js App Router, React, TypeScript, Tailwind CSS
- API: Python + FastAPI
- Media processing: FFmpeg (planned)
- Transcription: Whisper-compatible speech-to-text (planned)
- Database: PostgreSQL (planned)
- Object storage: S3-compatible storage (planned)

## Getting started

### Frontend

Requirements: Node.js 20.9 or later.

```bash
npm install
npm run dev
```

Open http://localhost:3000.

### Backend

See [backend/README.md](backend/README.md) for Windows, macOS, and Linux instructions.

## Quality checks

```bash
npm run typecheck
npm run build
```

## Development principles

- Keep the code modular and typed.
- Never commit secrets or API keys.
- Validate uploads on the server.
- Process large video files in background jobs.
- Respect source-video rights and platform terms.

## License

All rights reserved. Licensing will be decided before public distribution.

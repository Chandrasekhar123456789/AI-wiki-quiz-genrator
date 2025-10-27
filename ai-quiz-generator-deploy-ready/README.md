# AI Wiki Quiz Generator - Deploy-Ready (Monorepo, FastAPI backend + static Tailwind frontend)

This repository is packaged for single-service deployment (backend serves static frontend).

## Quick start with Docker (recommended)
1. Copy `.env.example` to `.env` and edit if needed.
2. Build and start:
   ```bash
   docker compose build
   docker compose up -d
   ```
3. Open http://localhost:8000

## Deploy to Render (single service)
- Push this repository to GitHub.
- Create a new Web Service on Render, connect the repo.
- Environment: Docker
- Build command: (Render will build Dockerfile)
- Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
- Add environment variables from `.env.example` in Render's dashboard (DATABASE_URL, GOOGLE_API_KEY if using Gemini, etc.)

## Notes
- LLM integration (Gemini) is optional. The app uses a fallback generator when LLM provider isn't configured or fails.
- Logs are written to `backend/logs/llm_calls.log` and can be viewed via `/logs` endpoint or Admin section in frontend.

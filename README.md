# VideoGen API Service (Prototype)

This repository implements a staged prototype of the PRD for an AI video generation service.

## Implemented stages

1. **Phase 1 - Backend skeleton**
   - `POST /generate-video`
   - `GET /status/{job_id}`
   - SQLite job persistence
   - API key auth + 5 req/min rate limiting
2. **Phase 2 - Upload workflow scaffold**
   - Generation retries (3x)
   - Upload retries (3x)
   - YouTube title/description formatting helpers
3. **Phase 3 - Frontend prototype**
   - Streamlit chat-style input
   - Polling backend every 10 seconds
   - Embed YouTube URL when complete

> Current default pipeline is **mock generation** for fast validation.

## Run backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

### API auth

Set `VIDEOGEN_API_KEYS` (comma-separated). Default: `dev-key`.

## Run frontend

```bash
pip install streamlit requests
streamlit run frontend/app.py
```

## Tests

```bash
pytest -q
```

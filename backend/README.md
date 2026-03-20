## Backend (FastAPI)

### Env
Create `.env` with:

```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-3.5-turbo
DATABASE_URL=sqlite:///./frs.db
UPLOAD_DIR=uploads
```

### Run

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Endpoints
- POST `/upload` (multipart form with `files`[])
- POST `/confirm/{result_id}` (form field `confirmed_occupancy`)
- GET `/results`
- GET `/health`



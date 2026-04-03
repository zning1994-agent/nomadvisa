# NomadVisa — Digital Nomad Visa MVP

**Status:** 🚧 Building | **Demo:** TBD

## Quick Start

```bash
# Backend
cd backend && pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend && npm install
npm run dev
```

## Tech Stack

- **Backend:** FastAPI + SQLite
- **Frontend:** Next.js + TailwindCSS
- **Deploy:** Vercel (frontend) + Railway (backend)

## API Endpoints

- `POST /auth/register` — User registration
- `POST /auth/login` — User login (JWT)
- `GET /visas/search?origin=CN&destination=PT` — Search visas
- `GET /visas/score?origin=CN&destination=PT` — Get visa score

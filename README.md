# NomadVisa 🌍

**Digital Nomad Visa Search & Scoring Tool**

> MVP for searching visa requirements and getting Nomad Scores across 20+ countries.

[![CI](https://img.shields.io/badge/status-MVP-orange)](https://github.com/zning1994-agent/nomadvisa)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Status

🚧 **MVP Build in Progress** — Week 1 Complete

### What's Working

- ✅ FastAPI backend (SQLite + 23 mock visa records)
- ✅ `/visas/search` — filter by origin/destination
- ✅ `/visas/score` — weighted 0-100 nomad score
- ✅ JWT auth (register/login)
- ✅ Rate limiting (5 free searches/day)
- ✅ Next.js frontend (search + score views)
- ✅ 20 countries covered

## Tech Stack

| Layer | Stack |
|-------|-------|
| Backend | FastAPI + SQLite |
| Frontend | Next.js 14 + TailwindCSS |
| Deploy | Vercel (frontend) + Railway (backend) |

## Quick Start

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/auth/register` | Register (email + password) |
| POST | `/auth/login` | Login → JWT token |
| GET | `/auth/me` | Current user info |
| GET | `/visas/search?origin=CN&destination=PT` | Search visas |
| GET | `/visas/destinations?origin=CN` | List destinations |
| GET | `/visas/score?origin=CN&destination=PT` | Get nomad score |
| GET | `/visas/usage` | Rate limit status |

## Nomad Score (0-100)

Weighted algorithm:
- Freedom Score: 40%
- Nomad-Friendly: 20%
- Cost of Living: 20%
- Internet Speed: 20%

## Countries Covered (MVP)

Portugal, Spain, Estonia, Germany, UAE, Croatia, Albania, Thailand, Indonesia, Turkey, Mexico, Brazil, Colombia, Georgia, Malaysia, Philippines, Costa Rica, Mauritius, Iceland, Japan

## Repo Structure

```
nomadvisa/
├── backend/
│   ├── main.py          # FastAPI app
│   ├── models.py        # Pydantic schemas
│   ├── database.py      # SQLite setup
│   ├── auth.py          # JWT auth
│   ├── rate_limiter.py  # Daily limits
│   └── data/
│       └── visa_data.json  # 23 mock records
└── frontend/
    ├── app/page.tsx     # Main search page
    └── lib/api.ts       # API client
```

## Deployment

### Railway (Backend)

1. Connect GitHub repo to [Railway](https://railway.app)
2. Railway auto-detects Nixpacks config
3. Set env: `PORT=8000`
4. Domain: `https://nomadvisa-api.up.railway.app`

### Vercel (Frontend)

```bash
cd frontend
vercel --prod
```

Set `NEXT_PUBLIC_API_URL` to your Railway backend URL.

## Data Disclaimer

⚠️ All visa data in this MVP is **mock data for demonstration only**. Do not use for actual visa applications. Always verify with official government sources.

## License

MIT

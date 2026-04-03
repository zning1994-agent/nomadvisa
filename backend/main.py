"""
NomadVisa API — FastAPI backend for Digital Nomad Visa MVP.
"""
import json
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

import database
from models import (
    UserCreate, UserLogin, TokenResponse, UserResponse,
    VisaSearchResponse, VisaPolicyResponse,
    VisaScoreResponse, SearchUsageResponse,
)
from auth import (
    hash_password, verify_password, create_access_token,
    get_current_user, get_optional_user,
)
from rate_limiter import check_and_increment, get_usage, DAILY_LIMIT

app = FastAPI(
    title="NomadVisa API",
    description="Digital Nomad Visa search & scoring API",
    version="0.1.0",
)

# CORS — allow Next.js dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Startup ──────────────────────────────────────────────────────────────────

@app.on_event("startup")
def startup():
    database.init_db()
    print("[API] NomadVisa API started.")


# ─── Health ──────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "service": "nomadvisa-api"}


# ─── Auth ─────────────────────────────────────────────────────────────────────

@app.post("/auth/register", response_model=TokenResponse)
def register(body: UserCreate):
    if len(body.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    conn = database.get_db()
    existing = conn.execute(
        "SELECT id FROM users WHERE email = ?", (body.email,)
    ).fetchone()
    
    if existing:
        conn.close()
        raise HTTPException(status_code=409, detail="Email already registered")
    
    hashed = hash_password(body.password)
    now = datetime.now(timezone.utc).isoformat()
    cursor = conn.execute(
        "INSERT INTO users (email, hashed_password, created_at) VALUES (?, ?, ?)",
        (body.email, hashed, now),
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    
    token = create_access_token({"sub": body.email, "user_id": user_id})
    return TokenResponse(access_token=token)


@app.post("/auth/login", response_model=TokenResponse)
def login(body: UserLogin):
    conn = database.get_db()
    row = conn.execute(
        "SELECT id, email, hashed_password FROM users WHERE email = ?",
        (body.email,),
    ).fetchone()
    conn.close()
    
    if not row or not verify_password(body.password, row["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_access_token({"sub": row["email"], "user_id": row["id"]})
    return TokenResponse(access_token=token)


@app.get("/auth/me", response_model=UserResponse)
def me(user: dict = Depends(get_current_user)):
    conn = database.get_db()
    row = conn.execute(
        "SELECT id, email, created_at FROM users WHERE id = ?",
        (user["user_id"],),
    ).fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=row["id"],
        email=row["email"],
        created_at=row["created_at"],
    )


# ─── Visa Search ──────────────────────────────────────────────────────────────

def row_to_visa(row) -> VisaPolicyResponse:
    return VisaPolicyResponse(
        id=row["id"],
        origin_country=row["origin_country"],
        destination_country=row["destination_country"],
        destination_name=row["destination_name"],
        visa_type=row["visa_type"],
        duration_days=row["duration_days"],
        duration_days_max=row["duration_days_max"],
        cost_amount=row["cost_amount"],
        cost_currency=row["cost_currency"],
        cost_note=row["cost_note"],
        application_method=row["application_method"],
        processing_days=row["processing_days"],
        income_requirement=row["income_requirement"],
        income_currency=row["income_currency"],
        allowed_activities=json.loads(row["allowed_activities"]),
        restrictions=row["restrictions"],
        renewal_possible=bool(row["renewal_possible"]),
        freedom_score=row["freedom_score"],
        nomad_friendly=row["nomad_friendly"],
        cost_of_living=row["cost_of_living"],
        internet_speed=row["internet_speed"],
        source_url=row["source_url"],
        data_confidence=row["data_confidence"],
        notes=row["notes"],
    )


@app.get("/visas/search", response_model=VisaSearchResponse)
def search_visas(
    origin: str = "CN",
    destination: str | None = None,
    visa_type: str | None = None,
    user: dict | None = Depends(get_optional_user),
):
    """
    Search visas by origin (required) and optional destination/visa_type.
    Free users limited to 5 searches/day.
    """
    # Rate limit check for authenticated users
    if user:
        allowed, count, limit, remaining = check_and_increment(user["user_id"])
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail={
                    "message": f"Daily search limit reached ({limit}/day). Upgrade coming soon!",
                    "searches_today": count,
                    "limit": limit,
                    "remaining": 0,
                },
            )
    
    conn = database.get_db()
    
    query = "SELECT * FROM visa_policies WHERE origin_country = ?"
    params = [origin.upper()]
    
    if destination:
        query += " AND destination_country = ?"
        params.append(destination.upper())
    
    if visa_type:
        query += " AND visa_type = ?"
        params.append(visa_type)
    
    query += " ORDER BY freedom_score DESC"
    
    rows = conn.execute(query, params).fetchall()
    conn.close()
    
    results = [row_to_visa(row) for row in rows]
    
    return VisaSearchResponse(total=len(results), results=results)


@app.get("/visas/destinations")
def list_destinations(origin: str = "CN"):
    """List all available destination countries for a given origin."""
    conn = database.get_db()
    rows = conn.execute(
        """SELECT DISTINCT destination_country, destination_name
           FROM visa_policies WHERE origin_country = ?
           ORDER BY destination_name""",
        (origin.upper(),),
    ).fetchall()
    conn.close()
    return [{"code": r["destination_country"], "name": r["destination_name"]} for r in rows]


@app.get("/visas/usage", response_model=SearchUsageResponse)
def get_usage_info(user: dict = Depends(get_current_user)):
    searches, limit, remaining = get_usage(user["user_id"])
    return SearchUsageResponse(
        searches_today=searches,
        limit=limit,
        remaining=remaining,
    )


# ─── Visa Score ───────────────────────────────────────────────────────────────

@app.get("/visas/score", response_model=VisaScoreResponse)
def get_visa_score(
    origin: str = "CN",
    destination: str | None = None,
    user: dict | None = Depends(get_optional_user),
):
    """
    Calculate NomadVisa Score (0-100) for a destination.
    Factors: freedom_score (40%), nomad_friendly (20%),
             cost_of_living (20%), internet_speed (20%).
    """
    # Rate limit
    if user:
        allowed, count, limit, remaining = check_and_increment(user["user_id"])
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail=f"Daily search limit reached ({limit}/day). Upgrade coming soon!",
            )
    
    conn = database.get_db()
    
    if destination:
        rows = conn.execute(
            "SELECT * FROM visa_policies WHERE origin_country = ? AND destination_country = ? ORDER BY freedom_score DESC LIMIT 1",
            (origin.upper(), destination.upper()),
        ).fetchall()
    else:
        # Return top-scoring visa for each destination
        rows = conn.execute(
            """SELECT * FROM (
                SELECT *, ROW_NUMBER() OVER (PARTITION BY destination_country ORDER BY freedom_score DESC) as rn
                FROM visa_policies WHERE origin_country = ?
            ) WHERE rn = 1 ORDER BY freedom_score DESC LIMIT 5""",
            (origin.upper(),),
        ).fetchall()
    
    conn.close()
    
    if not rows:
        raise HTTPException(status_code=404, detail="No visa data found for this route")
    
    scores = []
    for row in rows:
        freedom = row["freedom_score"] or 5
        nomad = row["nomad_friendly"] or 5
        col = row["cost_of_living"] or 5  # higher = cheaper = better
        inet = row["internet_speed"] or 5
        
        # Normalize to 0-10, then weight to 100
        total = (
            freedom * 4.0 +   # 40%
            nomad   * 2.0 +   # 20%
            col     * 2.0 +   # 20%
            inet    * 2.0     # 20%
        )
        
        scores.append({
            "destination_country": row["destination_country"],
            "destination_name": row["destination_name"],
            "visa_type": row["visa_type"],
            "total_score": round(total, 1),
            "breakdown": {
                "freedom_score": round(freedom * 10, 1),
                "nomad_friendly": round(nomad * 10, 1),
                "cost_of_living": round(col * 10, 1),
                "internet_speed": round(inet * 10, 1),
            },
            "factors": {
                "duration_days": row["duration_days"],
                "cost_amount": row["cost_amount"],
                "cost_currency": row["cost_currency"],
                "application_method": row["application_method"],
                "income_requirement": row["income_requirement"],
                "renewal_possible": bool(row["renewal_possible"]),
            },
            "advice": _generate_advice(row, total),
        })
    
    if len(scores) == 1:
        return VisaScoreResponse(**scores[0])
    
    # Return top 5 if no destination specified
    return JSONResponse(content={"scores": scores, "total": len(scores)})


def _generate_advice(row, total_score: float) -> str:
    if total_score >= 80:
        return f"🌴 Excellent choice! {row['destination_name']} is highly recommended for digital nomads. Apply soon!"
    elif total_score >= 70:
        return f"👍 Good option. {row['destination_name']} offers solid nomad infrastructure. Consider your income requirements."
    elif total_score >= 60:
        return f"💡 Viable choice. {row['destination_name']} is workable but check internet speed and cost of living carefully."
    else:
        return f"⚠️ {row['destination_name']} has limited nomad infrastructure. Research thoroughly before committing."

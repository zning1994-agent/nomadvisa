"""
Pydantic models for API request/response schemas.
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr


# ─── Auth ───────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    created_at: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ─── Visa ────────────────────────────────────────────────────────────────────

class VisaPolicyResponse(BaseModel):
    id: str
    origin_country: str
    destination_country: str
    destination_name: str
    visa_type: str
    duration_days: int
    duration_days_max: Optional[int]
    cost_amount: float
    cost_currency: str
    cost_note: Optional[str]
    application_method: str
    processing_days: Optional[int]
    income_requirement: Optional[float]
    income_currency: Optional[str]
    allowed_activities: List[str]
    restrictions: Optional[str]
    renewal_possible: bool
    freedom_score: float
    nomad_friendly: Optional[float]
    cost_of_living: Optional[float]
    internet_speed: Optional[float]
    source_url: Optional[str]
    data_confidence: str
    notes: Optional[str]


class VisaSearchResponse(BaseModel):
    total: int
    results: List[VisaPolicyResponse]


# ─── Score ───────────────────────────────────────────────────────────────────

class VisaScoreResponse(BaseModel):
    destination_country: str
    destination_name: str
    visa_type: str
    total_score: float
    breakdown: dict
    factors: dict
    advice: str


class SearchUsageResponse(BaseModel):
    searches_today: int
    limit: int
    remaining: int

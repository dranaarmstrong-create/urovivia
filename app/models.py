"""Pydantic schemas for sessions, intake profiles, risk signals, and chat API."""

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class UrologyTopic(str, Enum):
    PROSTATE = "prostate"
    BPH = "bph"
    BLADDER_URINARY = "bladder_urinary"
    PROSTATITIS_PELVIC = "prostatitis_pelvic"
    GENERAL = "general"


class RiskTier(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class IntakeStep(str, Enum):
    GREETING = "greeting"
    AGE = "age"
    FAMILY_HISTORY = "family_history"
    SCREENING_HISTORY = "screening_history"
    LIFESTYLE = "lifestyle"
    SYMPTOMS = "symptoms"
    COMPLETED = "completed"


class IntakeProfile(BaseModel):
    age: Optional[int] = Field(default=None, ge=18, le=120)
    age_group: Optional[str] = None
    family_history: List[str] = Field(default_factory=list)
    family_history_raw: Optional[str] = None
    higher_risk_ancestry: Optional[bool] = None
    screening_history_raw: Optional[str] = None
    had_psa_test: Optional[bool] = None
    history_of_bph_or_uti: Optional[bool] = None
    lifestyle_factors: List[str] = Field(default_factory=list)
    lifestyle_raw: Optional[str] = None
    symptoms: List[str] = Field(default_factory=list)
    symptoms_raw: Optional[str] = None


class AwarenessArticle(BaseModel):
    id: str
    title: str
    source: str
    url: str
    topics: List[UrologyTopic]
    summary: str


class HospitalDirectoryEntry(BaseModel):
    id: str
    name: str
    region: str  # "uk" | "us" | "eu" | "global"
    region_label: str
    organization: str
    url: str
    description: str


class RiskAssessment(BaseModel):
    tier: RiskTier
    headline: str
    summary: str
    triggered_indicators: List[str] = Field(default_factory=list)
    screening_recommendations: List[str] = Field(default_factory=list)
    relevant_topics: List[UrologyTopic] = Field(default_factory=list)
    recommend_doctor_visit: bool = False
    urgent_evaluation_advised: bool = False


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class QuickReply(BaseModel):
    label: str
    value: str


class SessionState(BaseModel):
    session_id: str
    language: str = "en"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    intake_step: IntakeStep = IntakeStep.GREETING
    guided_mode: bool = True
    profile: IntakeProfile = Field(default_factory=IntakeProfile)
    risk_assessment: Optional[RiskAssessment] = None
    messages: List[ChatMessage] = Field(default_factory=list)


class StartSessionRequest(BaseModel):
    guided_mode: bool = True
    language: str = "en"


class ChatRequest(BaseModel):
    session_id: str
    message: str = Field(..., min_length=1, max_length=4000)
    language: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    language: str = "en"
    rtl: bool = False
    reply: str
    intake_step: IntakeStep
    guided_mode: bool
    profile: IntakeProfile
    risk_assessment: Optional[RiskAssessment] = None
    recommended_articles: List[AwarenessArticle] = Field(default_factory=list)
    quick_replies: List[QuickReply] = Field(default_factory=list)
    mode: str  # "gemini" | "demo"
    disclaimer: str


class VisitPrepRequest(BaseModel):
    target_language: Optional[str] = None


class VisitPrepResponse(BaseModel):
    session_id: str
    language: str
    language_name: str
    rtl: bool = False
    generated_at: str
    profile_summary: List[str]
    risk_tier: str
    risk_headline: str
    risk_summary: str
    screening_notes: List[str]
    questions_for_doctor: List[str]
    disclaimer: str


class ReportAnalysisResponse(BaseModel):
    session_id: str
    report_type: str
    filename: str
    language: str
    rtl: bool = False
    explanation: str
    disclaimer: str
    mode: str


class AuthRegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=8, max_length=128)
    encrypted_vault: Optional[str] = Field(default=None, max_length=2_000_000)


class AuthLoginRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=1, max_length=128)


class AuthResponse(BaseModel):
    token: str
    email: str
    encrypted_vault: Optional[str] = None
    updated_at: Optional[str] = None
    vault_backend: str


class VaultSyncRequest(BaseModel):
    encrypted_vault: str = Field(..., min_length=2, max_length=2_000_000)


class VaultSyncResponse(BaseModel):
    encrypted_vault: Optional[str] = None
    updated_at: Optional[str] = None
    vault_backend: str


class TtsRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2500)
    language: Optional[str] = "en"
    voice: Optional[str] = None

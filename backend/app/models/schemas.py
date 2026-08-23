"""Typed data model for SceneCheck.

These schemas are the single source of truth for what an "analysis" is:
screenplay -> scenes -> production breakdown -> risk findings -> research ->
recommendations -> human decisions -> final plan. Every agent and API route
reads/writes these shapes so Gemini output can be validated instead of trusted
blindly (see integrations/gemini.py).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


def _id() -> str:
    return uuid.uuid4().hex[:12]


def _now() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class ProductionType(str, Enum):
    SHORT_FILM = "Short Film"
    FEATURE = "Feature"
    DOCUMENTARY = "Documentary"
    STUDENT_FILM = "Student Film"
    COMMERCIAL = "Commercial"
    OTHER = "Other"


class InteriorExterior(str, Enum):
    INT = "INT"
    EXT = "EXT"
    INT_EXT = "INT/EXT"


class TimeOfDay(str, Enum):
    DAY = "DAY"
    NIGHT = "NIGHT"
    DAWN = "DAWN"
    DUSK = "DUSK"
    CONTINUOUS = "CONTINUOUS"
    UNKNOWN = "UNKNOWN"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RiskCategory(str, Enum):
    SAFETY = "SAFETY"
    LOGISTICS = "LOGISTICS"
    SCHEDULING = "SCHEDULING"
    LOCATION = "LOCATION"
    ACCESSIBILITY = "ACCESSIBILITY"
    UNCERTAINTY = "UNCERTAINTY"


class ConfidenceLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class RecommendationCategory(str, Enum):
    SAFETY = "SAFETY"
    LOCATION = "LOCATION"
    SCHEDULING = "SCHEDULING"
    ACCESSIBILITY = "ACCESSIBILITY"
    COST = "COST"
    LOGISTICS = "LOGISTICS"
    CAST = "CAST"
    EQUIPMENT = "EQUIPMENT"
    LEGAL_OR_PERMIT = "LEGAL_OR_PERMIT"
    CONTINUITY = "CONTINUITY"
    OTHER = "OTHER"


class RecommendationStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    MODIFIED = "MODIFIED"
    REJECTED = "REJECTED"


class AgentStepName(str, Enum):
    READING_SCREENPLAY = "reading_screenplay"
    SEGMENTING_SCENES = "segmenting_scenes"
    EXTRACTING_ELEMENTS = "extracting_elements"
    CHECKING_COMPLEXITY = "checking_complexity"
    RESEARCHING_CONSTRAINTS = "researching_constraints"
    IDENTIFYING_SAFETY = "identifying_safety"
    GENERATING_RECOMMENDATIONS = "generating_recommendations"
    BUILDING_DASHBOARD = "building_dashboard"


class AgentStepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    ERROR = "error"


class AnalysisStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ResearchProvider(str, Enum):
    PARALLEL = "parallel"
    PARALLEL_MOCK = "parallel_mock_dev_only"


# ---------------------------------------------------------------------------
# Screenplay structure (ScriptParserAgent output)
# ---------------------------------------------------------------------------


class ParsedScene(BaseModel):
    scene_number: int
    heading: str
    interior_exterior: InteriorExterior
    location: str
    time_of_day: TimeOfDay
    raw_text: str
    characters: list[str] = Field(default_factory=list)


class ParsedScreenplay(BaseModel):
    title: Optional[str] = None
    scenes: list[ParsedScene]


# ---------------------------------------------------------------------------
# Production breakdown (ProductionBreakdownAgent output)
# ---------------------------------------------------------------------------


class SceneBreakdown(BaseModel):
    scene_number: int
    cast: list[str] = Field(default_factory=list)
    background_actors: list[str] = Field(default_factory=list)
    props: list[str] = Field(default_factory=list)
    wardrobe: list[str] = Field(default_factory=list)
    vehicles: list[str] = Field(default_factory=list)
    animals: list[str] = Field(default_factory=list)
    makeup_sfx: list[str] = Field(default_factory=list)
    vfx: list[str] = Field(default_factory=list)
    equipment: list[str] = Field(default_factory=list)
    weather_environment: list[str] = Field(default_factory=list)
    stunts_actions: list[str] = Field(default_factory=list)
    crowd_requirements: Optional[str] = None
    sound_considerations: list[str] = Field(default_factory=list)
    lighting_considerations: list[str] = Field(default_factory=list)
    production_notes: Optional[str] = None


# ---------------------------------------------------------------------------
# Risk findings (RiskAndConstraintAgent output)
# ---------------------------------------------------------------------------


class RiskFinding(BaseModel):
    id: str = Field(default_factory=_id)
    scene_number: int
    category: RiskCategory
    title: str
    description: str
    evidence: str
    severity: RiskLevel
    confidence: ConfidenceLevel


class SceneRiskAssessment(BaseModel):
    scene_number: int
    risk_level: RiskLevel
    complexity_score: int = Field(ge=1, le=10)
    findings: list[RiskFinding] = Field(default_factory=list)
    research_triggers: list[str] = Field(default_factory=list)
    """Deterministic reasons (not model output) this scene qualified for
    Parallel research -- e.g. 'HIGH risk', 'public street', 'user city set'."""


# ---------------------------------------------------------------------------
# Research (ProductionResearchAgent output -- Parallel Search API)
# ---------------------------------------------------------------------------


class ResearchResult(BaseModel):
    id: str = Field(default_factory=_id)
    scene_number: int
    query: str
    title: str
    url: str
    domain: str
    summary: str
    provider: ResearchProvider
    created_at: datetime = Field(default_factory=_now)


# ---------------------------------------------------------------------------
# Recommendations (RecommendationAgent output + human decisions)
# ---------------------------------------------------------------------------


class RecommendationSource(BaseModel):
    title: str
    url: str
    domain: str


class Recommendation(BaseModel):
    id: str = Field(default_factory=_id)
    scene_number: int
    title: str
    summary: str
    reason: str
    evidence: str
    category: RecommendationCategory
    severity: RiskLevel
    confidence: ConfidenceLevel
    suggested_action: str
    sources: list[RecommendationSource] = Field(default_factory=list)

    status: RecommendationStatus = RecommendationStatus.PENDING
    human_comment: Optional[str] = None
    original_recommendation: Optional[str] = None
    """Snapshot of suggested_action, populated the first time it is modified."""
    final_decision: Optional[str] = None
    """The human's final text -- equals suggested_action unless MODIFIED."""
    decided_at: Optional[datetime] = None


class RecommendationPatch(BaseModel):
    status: RecommendationStatus
    human_comment: Optional[str] = None
    final_decision: Optional[str] = None


# ---------------------------------------------------------------------------
# Agent run tracking (drives the live progress UI)
# ---------------------------------------------------------------------------


class AgentStep(BaseModel):
    step: AgentStepName
    status: AgentStepStatus = AgentStepStatus.PENDING
    label: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_ms: Optional[int] = None
    error: Optional[str] = None
    detail: Optional[str] = None


class AgentRun(BaseModel):
    id: str = Field(default_factory=_id)
    production_id: str
    steps: list[AgentStep]
    status: AnalysisStatus = AnalysisStatus.NOT_STARTED
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# Scene (fully assembled -- what the frontend renders)
# ---------------------------------------------------------------------------


class Scene(BaseModel):
    id: str
    production_id: str
    scene_number: int
    heading: str
    interior_exterior: InteriorExterior
    location: str
    time_of_day: TimeOfDay
    raw_text: str
    characters: list[str] = Field(default_factory=list)

    breakdown: Optional[SceneBreakdown] = None
    risk_level: RiskLevel = RiskLevel.LOW
    complexity_score: int = 1
    findings: list[RiskFinding] = Field(default_factory=list)
    research: list[ResearchResult] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Production
# ---------------------------------------------------------------------------


class ProductionCreate(BaseModel):
    title: str
    city: Optional[str] = None
    production_type: ProductionType = ProductionType.OTHER
    # Only meaningful when production_type == OTHER -- the user's own label,
    # e.g. "Music Video". Ignored otherwise.
    production_type_other: Optional[str] = None


class Production(BaseModel):
    id: str = Field(default_factory=_id)
    title: str
    city: Optional[str] = None
    production_type: ProductionType = ProductionType.OTHER
    production_type_other: Optional[str] = None
    created_at: datetime = Field(default_factory=_now)
    status: str = "DRAFT"
    screenplay_filename: Optional[str] = None
    screenplay_text: Optional[str] = None
    analysis_status: AnalysisStatus = AnalysisStatus.NOT_STARTED
    readiness_score: Optional[int] = None
    is_demo: bool = False


class ProductionSummary(BaseModel):
    """Cheap aggregate counters for dashboard summary cards."""

    cast_count: int = 0
    location_count: int = 0
    prop_count: int = 0
    scene_count: int = 0
    high_risk_scene_count: int = 0
    recommendations_pending: int = 0
    scheduling_concerns: int = 0
    safety_concerns: int = 0
    accessibility_concerns: int = 0


class ReadinessBreakdown(BaseModel):
    score: int
    starting_score: int = 100
    deductions: list[dict] = Field(default_factory=list)
    """[{reason, points}] -- see services/readiness.py for the formula."""


class ProductionDetail(BaseModel):
    production: Production
    summary: ProductionSummary
    readiness: ReadinessBreakdown
    scenes: list[Scene]


# ---------------------------------------------------------------------------
# Final production plan
# ---------------------------------------------------------------------------


class FinalPlan(BaseModel):
    production: Production
    readiness: ReadinessBreakdown
    generated_at: datetime = Field(default_factory=_now)

    scene_breakdown: list[Scene]
    cast: list[str]
    locations: list[str]
    props: list[str]
    equipment: list[str]

    safety_considerations: list[RiskFinding]
    accessibility_considerations: list[RiskFinding]
    scheduling_considerations: list[RiskFinding]

    external_context: list[ResearchResult]

    approved_recommendations: list[Recommendation]
    modified_decisions: list[Recommendation]
    unresolved_risks: list[RiskFinding]
    rejected_suggestions: list[Recommendation]

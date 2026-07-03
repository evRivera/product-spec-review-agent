from typing import Literal, TypedDict
from pydantic import BaseModel, Field


# ── Per-step Pydantic output models ───────────────────────────────────────────

class ExtractedStructure(BaseModel):
    problem_statement: str = Field(description="The core problem or opportunity this PRD addresses")
    goals: list[str] = Field(description="High-level product goals")
    functional_requirements: list[str] = Field(description="What the system must do")
    non_functional_requirements: list[str] = Field(description="Performance, security, reliability constraints")
    user_stories: list[str] = Field(description="User-facing requirements in 'as a / I want / so that' form")
    success_metrics: list[str] = Field(description="How success will be measured")
    out_of_scope: list[str] = Field(description="Explicitly excluded features or use cases")
    assumptions: list[str] = Field(description="Things assumed to be true but not validated")


class AmbiguityReport(BaseModel):
    vague_terms: list[str] = Field(description="Terms used without clear definition (e.g. 'fast', 'easy', 'scalable')")
    undefined_concepts: list[str] = Field(description="References to things not explained in the PRD")
    conflicting_statements: list[str] = Field(description="Requirements that contradict each other")
    missing_context: list[str] = Field(description="Areas where more background is needed to understand intent")
    ambiguity_score: float = Field(ge=0.0, le=1.0, description="0 = crystal clear, 1 = extremely ambiguous")
    summary: str = Field(description="1-2 sentence summary of the ambiguity situation")


class GapAnalysis(BaseModel):
    missing_edge_cases: list[str] = Field(description="Scenarios not addressed by the requirements")
    missing_error_states: list[str] = Field(description="Error conditions and failure modes not specified")
    missing_non_functional_requirements: list[str] = Field(description="NFRs that should be specified but aren't")
    missing_stakeholder_considerations: list[str] = Field(description="Stakeholder needs not addressed")
    missing_dependencies: list[str] = Field(description="External systems or teams whose input is needed")
    gap_severity: Literal["low", "medium", "high", "critical"] = Field(
        description="Overall severity of gaps found"
    )
    summary: str = Field(description="1-2 sentence summary of the gap situation")


class Risk(BaseModel):
    description: str = Field(description="Clear description of the risk")
    severity: Literal["low", "medium", "high", "critical"]
    category: Literal["technical", "scope", "dependency", "resource", "timeline", "stakeholder"]
    mitigation: str = Field(description="Concrete step to reduce or eliminate this risk")


class RiskAssessment(BaseModel):
    risks: list[Risk]
    overall_risk_level: Literal["low", "medium", "high", "critical"]
    summary: str = Field(description="1-2 sentence summary of the risk situation")


class ActionItem(BaseModel):
    description: str = Field(description="Specific action to take")
    priority: int = Field(ge=1, le=5, description="1 = must do before sharing, 5 = nice to have")
    owner: Literal["PM", "Engineering", "Design", "Stakeholder", "All"]
    blocking: bool = Field(description="True if this must be resolved before engineering can begin")


class StructuredReview(BaseModel):
    executive_summary: str = Field(description="2-3 sentence summary a VP could read in 60 seconds")
    critical_issues: list[str] = Field(description="Issues that must be resolved before this PRD is ready")
    action_items: list[ActionItem]
    overall_score: float = Field(ge=0.0, le=10.0, description="PRD quality score")
    verdict: Literal["approve", "revise", "reject"]
    reviewer_notes: str = Field(description="Additional context or encouragement for the author")


# ── LangGraph state ────────────────────────────────────────────────────────────

class PRDReviewState(TypedDict):
    prd_text: str
    variant: str                        # "terse" or "detailed"
    extracted_structure: dict | None
    ambiguity_report: dict | None
    gap_analysis: dict | None
    risk_assessment: dict | None
    final_review: dict | None

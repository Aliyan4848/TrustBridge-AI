from __future__ import annotations

from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field


class UserRole(str, Enum):
    CUSTOMER = "customer"
    MERCHANT = "merchant"
    MODERATOR = "moderator"


class ReviewState(str, Enum):
    UNVERIFIED = "Unverified"
    EVIDENCE_SUBMITTED = "Evidence submitted"
    EVIDENCE_VERIFIED = "Evidence verified"
    UNDER_DISPUTE = "Under dispute"
    MODERATED = "Moderated"


class ComplaintStatus(str, Enum):
    SUBMITTED = "Submitted"
    INVESTIGATING = "Investigating"
    AWAITING_CUSTOMER_EVIDENCE = "Awaiting Customer Evidence"
    AWAITING_MERCHANT_RESPONSE = "Awaiting Merchant Response"
    REINVESTIGATING = "Reinvestigating"
    RECOMMENDATION_READY = "Recommendation Ready"
    HUMAN_REVIEW = "Human Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    ESCALATED = "Escalated"
    RESOLVED = "Resolved"


class ConfidenceLevel(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INSUFFICIENT_EVIDENCE = "Insufficient evidence"


class RecommendedAction(str, Enum):
    REFUND = "Refund"
    PARTIAL_REFUND = "Partial refund"
    REPLACEMENT = "Replacement"
    DISCOUNT_CORRECTION = "Discount correction"
    MERCHANT_APOLOGY = "Merchant apology"
    ADDITIONAL_INVESTIGATION = "Additional investigation"
    COMPLAINT_REJECTION = "Complaint rejection"
    ESCALATION = "Escalation"


class ComplaintCreateRequest(BaseModel):
    merchant_id: str
    product_id: Optional[str] = None
    offer_id: Optional[str] = None
    transaction_id: Optional[str] = None
    category: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=10, max_length=3000)
    purchase_date: Optional[str] = Field(default=None, max_length=30)
    amount_pkr: float = Field(..., gt=0, le=10000000)
    requested_resolution: str = Field(..., min_length=3, max_length=300)


class ReviewCreateRequest(BaseModel):
    merchant_id: str
    product_id: Optional[str] = None
    transaction_id: Optional[str] = None
    overall_rating: int = Field(..., ge=1, le=5)
    quality_rating: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=5, max_length=2000)


class MerchantResponseRequest(BaseModel):
    response_text: str = Field(..., min_length=5, max_length=3000)
    claim_responses: list[dict[str, str]] = Field(default_factory=list)
    proposed_resolution: str = Field(..., min_length=3, max_length=300)
    transaction_id: Optional[str] = None
    trigger_reinvestigation: bool = True


class ModeratorDecisionRequest(BaseModel):
    action: str = Field(..., pattern="^(approve|reject|request_evidence|escalate|override)$")
    final_resolution: str = Field(..., min_length=3, max_length=300)
    reason: str = Field(..., min_length=5, max_length=2000)


class AgentDecisionOutput(BaseModel):
    """Structured output schema enforced for Gemini investigation recommendations."""
    complaint_summary: str
    customer_claims: list[str]
    merchant_claims: list[str]
    evidence_references: list[str]
    verified_facts: list[str]
    contradictions: list[str]
    missing_information: list[str]
    applicable_policy_references: list[str]
    resolution_options: list[str]
    recommended_resolution: RecommendedAction
    recommended_amount_pkr: float = 0.0
    confidence_level: ConfidenceLevel
    confidence_explanation: str
    escalation_required: bool
    human_approval_required: bool = True
    changes_from_previous: list[str] = Field(default_factory=list)
    unchanged_findings: list[str] = Field(default_factory=list)
    reason_for_change: str = ""


class TrustScoreBreakdown(BaseModel):
    merchant_id: str
    overall_score: float
    rating_component: float
    resolution_component: float
    offer_compliance_component: float
    response_perf_component: float
    repeat_issue_component: float
    insufficient_data: bool
    verified_review_count: int
    finalized_complaint_count: int
    explanation: dict[str, Any]
    limitations: list[str]

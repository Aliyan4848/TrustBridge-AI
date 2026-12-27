from __future__ import annotations

from datetime import datetime, timezone
import uuid
from fastapi import APIRouter, Depends, HTTPException

from app.db.interface import StorageBackend
from app.models.schemas import ComplaintStatus, ModeratorDecisionRequest, UserRole
from app.services.auth import get_storage, require_roles
from app.services.state_machine import InvalidStateTransitionError, transition_complaint_status
from app.services.trust_score import compute_merchant_trust_score

router = APIRouter(prefix="/api/complaints", tags=["moderator"])

ACTION_TO_STATUS = {
    "approve": ComplaintStatus.APPROVED,
    "reject": ComplaintStatus.REJECTED,
    "request_evidence": ComplaintStatus.AWAITING_CUSTOMER_EVIDENCE,
    "escalate": ComplaintStatus.ESCALATED,
    "override": ComplaintStatus.RESOLVED,
}


@router.post("/{complaint_id}/moderator-decision")
def record_moderator_decision(
    complaint_id: str,
    payload: ModeratorDecisionRequest,
    user: dict = Depends(require_roles(UserRole.MODERATOR)),
    store: StorageBackend = Depends(get_storage),
):
    c = store.get_complaint(complaint_id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    recs = store.list_recommendations(complaint_id)
    latest_rec_id = recs[-1]["id"] if recs else None

    now = datetime.now(timezone.utc).isoformat()
    decision = store.add_moderator_decision(
        {
            "id": f"mdec-{uuid.uuid4().hex[:10]}",
            "complaint_id": complaint_id,
            "recommendation_id": latest_rec_id,
            "moderator_id": user["id"],
            "action": payload.action,
            "final_resolution": payload.final_resolution,
            "reason": payload.reason,
            "created_at": now,
        }
    )

    target_status = ACTION_TO_STATUS[payload.action]
    try:
        updated = transition_complaint_status(
            store,
            complaint_id,
            target_status,
            actor_id=user["id"],
            actor_role=user["role"],
            details=f"Moderator {payload.action}: {payload.final_resolution} ({payload.reason})",
        )
    except InvalidStateTransitionError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    # Recompute deterministic trust score after finalized decision
    compute_merchant_trust_score(store, c["merchant_id"])

    return {"decision": decision, "complaint": updated}

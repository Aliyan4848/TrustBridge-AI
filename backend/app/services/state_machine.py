from __future__ import annotations

from datetime import datetime, timezone
import uuid
from app.db.interface import StorageBackend
from app.models.schemas import ComplaintStatus


VALID_TRANSITIONS: dict[ComplaintStatus, set[ComplaintStatus]] = {
    ComplaintStatus.SUBMITTED: {
        ComplaintStatus.INVESTIGATING,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.INVESTIGATING: {
        ComplaintStatus.AWAITING_CUSTOMER_EVIDENCE,
        ComplaintStatus.AWAITING_MERCHANT_RESPONSE,
        ComplaintStatus.REINVESTIGATING,
        ComplaintStatus.RECOMMENDATION_READY,
        ComplaintStatus.HUMAN_REVIEW,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.AWAITING_CUSTOMER_EVIDENCE: {
        ComplaintStatus.REINVESTIGATING,
        ComplaintStatus.INVESTIGATING,
        ComplaintStatus.AWAITING_MERCHANT_RESPONSE,
        ComplaintStatus.HUMAN_REVIEW,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.AWAITING_MERCHANT_RESPONSE: {
        ComplaintStatus.REINVESTIGATING,
        ComplaintStatus.RECOMMENDATION_READY,
        ComplaintStatus.HUMAN_REVIEW,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.REINVESTIGATING: {
        ComplaintStatus.AWAITING_CUSTOMER_EVIDENCE,
        ComplaintStatus.AWAITING_MERCHANT_RESPONSE,
        ComplaintStatus.RECOMMENDATION_READY,
        ComplaintStatus.HUMAN_REVIEW,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.RECOMMENDATION_READY: {
        ComplaintStatus.HUMAN_REVIEW,
        ComplaintStatus.AWAITING_CUSTOMER_EVIDENCE,
        ComplaintStatus.AWAITING_MERCHANT_RESPONSE,
        ComplaintStatus.REINVESTIGATING,
        ComplaintStatus.APPROVED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.HUMAN_REVIEW: {
        ComplaintStatus.REINVESTIGATING,
        ComplaintStatus.AWAITING_CUSTOMER_EVIDENCE,
        ComplaintStatus.AWAITING_MERCHANT_RESPONSE,
        ComplaintStatus.APPROVED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
        ComplaintStatus.RESOLVED,
    },
    ComplaintStatus.ESCALATED: {
        ComplaintStatus.REINVESTIGATING,
        ComplaintStatus.HUMAN_REVIEW,
        ComplaintStatus.APPROVED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.RESOLVED,
    },
    ComplaintStatus.APPROVED: {
        ComplaintStatus.RESOLVED,
        ComplaintStatus.REINVESTIGATING,
    },
    ComplaintStatus.REJECTED: {
        ComplaintStatus.RESOLVED,
        ComplaintStatus.REINVESTIGATING,
    },
    ComplaintStatus.RESOLVED: {
        ComplaintStatus.REINVESTIGATING,
    },
}


class InvalidStateTransitionError(ValueError):
    pass


def transition_complaint_status(
    store: StorageBackend,
    complaint_id: str,
    target_status: ComplaintStatus,
    actor_id: str,
    actor_role: str,
    details: str = "",
) -> dict:
    complaint = store.get_complaint(complaint_id)
    if not complaint:
        raise ValueError(f"Complaint {complaint_id} not found")

    current_status = ComplaintStatus(complaint["status"])
    if current_status == target_status:
        return complaint

    allowed = VALID_TRANSITIONS.get(current_status, set())
    if target_status not in allowed:
        raise InvalidStateTransitionError(
            f"Invalid transition from '{current_status.value}' to '{target_status.value}'"
        )

    now = datetime.now(timezone.utc).isoformat()
    updated = store.update_complaint(
        complaint_id,
        {"status": target_status.value, "updated_at": now},
    )
    store.add_audit_log(
        {
            "id": f"aud-{uuid.uuid4().hex[:10]}",
            "entity_type": "complaint",
            "entity_id": complaint_id,
            "action": "status_transition",
            "actor_id": actor_id,
            "actor_role": actor_role,
            "old_value": current_status.value,
            "new_value": target_status.value,
            "details": details,
            "created_at": now,
        }
    )
    return updated  # type: ignore

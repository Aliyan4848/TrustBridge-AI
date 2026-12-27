from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.db.interface import StorageBackend
from app.services.agent.orchestrator import (
    AgentServiceUnavailableError,
    DuplicateInvestigationError,
    run_investigation,
)
from app.services.auth import get_current_user, get_storage
from app.services.state_machine import InvalidStateTransitionError

router = APIRouter(prefix="/api/complaints", tags=["investigations"])


@router.post("/{complaint_id}/investigate")
def trigger_investigation(
    complaint_id: str,
    trigger_reason: str = Query(default="manual_investigation"),
    user: dict = Depends(get_current_user),
    store: StorageBackend = Depends(get_storage),
):
    c = store.get_complaint(complaint_id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    try:
        result = run_investigation(
            store,
            complaint_id,
            trigger_reason=trigger_reason,
            actor_id=user["id"],
            actor_role=user["role"],
        )
        return result
    except DuplicateInvestigationError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    except InvalidStateTransitionError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    except AgentServiceUnavailableError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))

from pathlib import Path
import pytest
from app.db.sqlite_store import SQLiteStorage
from app.db.seed import seed_database
from app.models.schemas import ComplaintStatus
from app.services.state_machine import InvalidStateTransitionError, transition_complaint_status


def test_valid_and_invalid_transitions(tmp_path: Path):
    store = SQLiteStorage(tmp_path / "sm.db")
    store.init_schema()
    seed_database(store)

    # Valid: Submitted -> Investigating
    updated = transition_complaint_status(
        store, "case-flagship-30", ComplaintStatus.INVESTIGATING, "agent", "agent", "start"
    )
    assert updated["status"] == ComplaintStatus.INVESTIGATING.value

    # Invalid: Investigating -> Resolved directly (must go through review/approval)
    with pytest.raises(InvalidStateTransitionError):
        transition_complaint_status(
            store, "case-flagship-30", ComplaintStatus.RESOLVED, "mod-01", "moderator", "skip"
        )

    # Valid: Investigating -> Reinvestigating (retrying after a failed v1 run)
    reinv = transition_complaint_status(
        store, "case-flagship-30", ComplaintStatus.REINVESTIGATING, "agent", "agent", "retry"
    )
    assert reinv["status"] == ComplaintStatus.REINVESTIGATING.value

    logs = store.list_audit_logs(entity_id="case-flagship-30")
    assert any(l["action"] == "status_transition" and l["new_value"] == "Investigating" for l in logs)

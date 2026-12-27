from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app, storage
from app.db.seed import seed_database


def _client():
    storage.init_schema()
    storage.reset_all()
    seed_database(storage)
    return TestClient(app)


def test_unauthorized_moderator_action_rejected():
    client = _client()
    # Customer tries to approve a moderator decision -> 403 Forbidden
    resp = client.post(
        "/api/complaints/case-flagship-30/moderator-decision",
        headers={"X-Demo-User-Id": "cust-01"},
        json={"action": "approve", "final_resolution": "Refund PKR 1200", "reason": "Unauthorized attempt"},
    )
    assert resp.status_code == 403


def test_cross_merchant_response_rejected():
    client = _client()
    # Indus Tech merchant rep tries to respond to Khyber Flame complaint -> 403 Forbidden
    resp = client.post(
        "/api/complaints/case-flagship-30/merchant-response",
        headers={"X-Demo-User-Id": "merch-user-02"},
        json={
            "response_text": "We did not serve this order.",
            "claim_responses": [],
            "proposed_resolution": "Reject",
            "trigger_reinvestigation": False,
        },
    )
    assert resp.status_code == 403


def test_invalid_file_upload_rejected():
    client = _client()
    resp = client.post(
        "/api/complaints/case-flagship-30/evidence",
        headers={"X-Demo-User-Id": "cust-01"},
        data={"evidence_type": "receipt_image"},
        files={"file": ("malware.exe", b"MZ\x90\x00evil", "application/x-msdownload")},
    )
    assert resp.status_code == 400

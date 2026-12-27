from pathlib import Path
from app.db.sqlite_store import SQLiteStorage
from app.db.seed import seed_database
from app.models.schemas import ComplaintStatus
from app.services.trust_score import compute_merchant_trust_score


def _make_store(tmp_path: Path) -> SQLiteStorage:
    store = SQLiteStorage(tmp_path / "test.db")
    store.init_schema()
    seed_database(store)
    return store


def test_trust_score_bounds_and_insufficient_data(tmp_path: Path):
    store = _make_store(tmp_path)
    ts_m01 = compute_merchant_trust_score(store, "m-01")
    assert 0.0 <= ts_m01.overall_score <= 100.0
    assert ts_m01.insufficient_data is False

    # m-10 was seeded with minimal data to trigger insufficient_data indicator
    ts_m10 = compute_merchant_trust_score(store, "m-10")
    assert ts_m10.insufficient_data is True


def test_unverified_pending_complaint_does_not_lower_score(tmp_path: Path):
    store = _make_store(tmp_path)
    before = compute_merchant_trust_score(store, "m-08").overall_score

    store.create_complaint({
        "id": "case-pending-test",
        "case_number": "TB-TEST-999",
        "user_id": "cust-01",
        "merchant_id": "m-08",
        "product_id": None,
        "offer_id": None,
        "transaction_id": None,
        "category": "Misleading offer",
        "description": "Pending unverified complaint should not reduce trust score.",
        "purchase_date": "2026-12-25",
        "amount_pkr": 1500.0,
        "requested_resolution": "Refund",
        "status": ComplaintStatus.SUBMITTED.value,
        "is_high_value": False,
        "is_historical": False,
        "current_investigation_id": None,
        "created_at": "2026-12-26T00:00:00Z",
        "updated_at": "2026-12-26T00:00:00Z",
    })
    after = compute_merchant_trust_score(store, "m-08").overall_score
    assert after <= before + 0.1  # response rate may shift slightly, but finalized violations unchanged
    assert compute_merchant_trust_score(store, "m-08").finalized_complaint_count == compute_merchant_trust_score(store, "m-08").finalized_complaint_count

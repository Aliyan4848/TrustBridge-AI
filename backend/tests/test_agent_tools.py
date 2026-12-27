from pathlib import Path
from app.db.sqlite_store import SQLiteStorage
from app.db.seed import seed_database
from app.services.agent.tools import InvestigationToolkit


def _toolkit(tmp_path: Path, complaint_id: str) -> InvestigationToolkit:
    store = SQLiteStorage(tmp_path / "tools.db")
    store.init_schema()
    seed_database(store)
    return InvestigationToolkit(store, complaint_id)


def test_valid_discount_offer(tmp_path: Path):
    tk = _toolkit(tmp_path, "case-valid-discount")
    res = tk.validate_offer_eligibility("off-mr-20", amount_pkr=2200.0, purchase_date="2026-12-22", product_id="p-18")
    assert res["eligible"] is True
    assert res["expected_discount_pkr"] == 440.0


def test_expired_offer(tmp_path: Path):
    tk = _toolkit(tmp_path, "case-expired-offer")
    res = tk.validate_offer_eligibility("off-kf-15-exp", amount_pkr=2800.0, purchase_date="2026-12-10", product_id="p-02")
    assert res["eligible"] is False
    assert any(c["rule"] == "expiry_date_range" and c["passed"] is False for c in res["checks"])


def test_excluded_product(tmp_path: Path):
    tk = _toolkit(tmp_path, "case-excluded-product")
    res = tk.validate_offer_eligibility("off-it-15", amount_pkr=85000.0, purchase_date="2026-12-21", product_id="p-09")
    assert res["eligible"] is False
    assert any(c["rule"] == "product_exclusion" and c["passed"] is False for c in res["checks"])


def test_missing_receipt_date_indeterminate(tmp_path: Path):
    tk = _toolkit(tmp_path, "case-flagship-30")
    res = tk.validate_offer_eligibility("off-kf-30", amount_pkr=4000.0, purchase_date="unclear", product_id="p-01")
    assert res["eligible"] is False
    assert res["indeterminate"] is True
    assert len(res["uncertain_reasons"]) > 0


def test_honest_family_not_flagged_as_duplicate_fraud(tmp_path: Path):
    tk = _toolkit(tmp_path, "case-honest-family")
    res = tk.detect_duplicate_claim("case-honest-family")
    assert res["has_duplicate_signal"] is False
    assert "do NOT indicate fraud" in (res["shared_household_note"] or "")

import json
from types import SimpleNamespace
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app, storage
from app.db.seed import seed_database
from app.models.schemas import AgentDecisionOutput, ConfidenceLevel, RecommendedAction
from app.services.agent.orchestrator import AgentServiceUnavailableError


class _FakeGeminiClient:
    """Simulates Gemini Developer API native function-calling + structured JSON output for deterministic CI."""

    def __init__(self, version: int):
        self.version = version
        self.turn = 0
        self.models = self

    def generate_content(self, model, contents, config):
        for item in contents:
            if hasattr(item, "role") and item.role is not None:
                assert item.role in {"user", "model"}, f"Invalid Gemini API role: {item.role}"
        self.turn += 1
        if self.turn == 1:
            if self.version == 1:
                calls = [
                    SimpleNamespace(name="get_offer_terms", args={"offer_id": "off-kf-30"}),
                    SimpleNamespace(name="analyze_evidence", args={"complaint_id": "case-flagship-30"}),
                    SimpleNamespace(name="validate_offer_eligibility", args={"offer_id": "off-kf-30", "amount_pkr": 4000, "purchase_date": "unclear", "product_id": "p-01"}),
                    SimpleNamespace(name="identify_missing_evidence", args={"complaint_id": "case-flagship-30"}),
                    SimpleNamespace(name="request_additional_evidence", args={"complaint_id": "case-flagship-30", "target_party": "customer_or_merchant", "requested_item": "Clear dated receipt or POS transaction record"}),
                ]
            else:
                calls = [
                    SimpleNamespace(name="get_transaction_record", args={"transaction_id": "txn-flagship-sat"}),
                    SimpleNamespace(name="get_offer_terms", args={"offer_id": "off-kf-30"}),
                    SimpleNamespace(name="validate_offer_eligibility", args={"offer_id": "off-kf-30", "amount_pkr": 4000, "purchase_date": "2026-12-19", "product_id": "p-01"}),
                ]
            return SimpleNamespace(
                function_calls=calls,
                candidates=[SimpleNamespace(content={"role": "model", "parts": []})],
            )
        if self.turn == 2:
            return SimpleNamespace(function_calls=[], candidates=[])

        if self.version == 1:
            out = AgentDecisionOutput(
                complaint_summary="Customer claims 30% discount (PKR 1,200) on PKR 4,000 order was not applied; receipt date is unclear.",
                customer_claims=["Spent PKR 4,000 and expected 30% discount (PKR 1,200)."],
                merchant_claims=[],
                evidence_references=["ev-flagship-01", "off-kf-30"],
                verified_facts=["Minimum spend PKR 2,000 is met (bill PKR 4,000)."],
                contradictions=[],
                missing_information=["Clear transaction date on receipt or verified POS transaction record."],
                applicable_policy_references=["Offer off-kf-30: 'This offer is valid Monday through Thursday only.'"],
                resolution_options=["Request clear transaction date before approving PKR 1,200 discount correction."],
                recommended_resolution=RecommendedAction.ADDITIONAL_INVESTIGATION,
                recommended_amount_pkr=0.0,
                confidence_level=ConfidenceLevel.INSUFFICIENT_EVIDENCE,
                confidence_explanation="Transaction date is smudged/unclear, so valid-day eligibility (Mon-Thu) cannot be verified.",
                escalation_required=True,
                human_approval_required=True,
            )
        else:
            out = AgentDecisionOutput(
                complaint_summary="Merchant submitted POS record txn-flagship-sat showing purchase occurred on Saturday 2026-12-19.",
                customer_claims=["Spent PKR 4,000 and expected 30% discount (PKR 1,200)."],
                merchant_claims=["Purchase occurred on Saturday 2026-12-19, outside Mon-Thu offer window."],
                evidence_references=["ev-flagship-01", "txn-flagship-sat", "off-kf-30"],
                verified_facts=[
                    "Minimum spend PKR 2,000 was met (PKR 4,000).",
                    "Verified POS transaction txn-flagship-sat occurred on Saturday 2026-12-19.",
                ],
                contradictions=["Saturday purchase conflicts with offer valid days (Monday through Thursday)."],
                missing_information=[],
                applicable_policy_references=["Offer off-kf-30: 'This offer is valid Monday through Thursday only.'"],
                resolution_options=["Complaint rejection with exact offer term explanation."],
                recommended_resolution=RecommendedAction.COMPLAINT_REJECTION,
                recommended_amount_pkr=0.0,
                confidence_level=ConfidenceLevel.HIGH,
                confidence_explanation="Verified POS record proves Saturday purchase, which violates the Monday-Thursday term.",
                escalation_required=False,
                human_approval_required=True,
                changes_from_previous=[
                    "Transaction date resolved from 'unclear' to Saturday 2026-12-19 via POS record txn-flagship-sat.",
                    "Recommendation changed from 'Additional investigation' to 'Complaint rejection'.",
                ],
                unchanged_findings=["Bill amount PKR 4,000 met the PKR 2,000 minimum spend requirement."],
                reason_for_change="New merchant POS record proved the transaction occurred on Saturday, outside the Monday-Thursday valid days.",
            )
        return SimpleNamespace(text=out.model_dump_json())


def test_flagship_disputed_30_discount_lifecycle():
    storage.init_schema()
    storage.reset_all()
    seed_database(storage)
    client = TestClient(app)

    # 1. Initial Investigation (v1)
    with patch("app.services.agent.orchestrator._create_gemini_client", return_value=_FakeGeminiClient(version=1)):
        r1 = client.post("/api/complaints/case-flagship-30/investigate", headers={"X-Demo-User-Id": "cust-01"})
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["version"] == 1
    assert d1["recommendation"]["recommended_resolution"] == "Additional investigation"
    assert d1["recommendation"]["confidence_level"] == "Insufficient evidence"
    assert len(d1["tool_logs"]) >= 4

    # 2. Merchant submits Saturday POS counter-evidence -> triggers v2 Reinvestigation
    with patch("app.services.agent.orchestrator._create_gemini_client", return_value=_FakeGeminiClient(version=2)):
        r2 = client.post(
            "/api/complaints/case-flagship-30/merchant-response",
            headers={"X-Demo-User-Id": "merch-user-01"},
            json={
                "response_text": "Attached POS record KFK-2026-8841 showing purchase was on Saturday 2026-12-19.",
                "claim_responses": [{"claim": "30% discount", "stance": "disputed"}],
                "proposed_resolution": "Complaint rejection per Mon-Thu offer terms",
                "transaction_id": "txn-flagship-sat",
                "trigger_reinvestigation": True,
            },
        )
    assert r2.status_code == 200
    reinv = r2.json()["reinvestigation"]
    assert reinv["version"] == 2
    assert reinv["recommendation"]["recommended_resolution"] == "Complaint rejection"
    assert len(reinv["recommendation"]["changes_from_previous"]) >= 1

    # 3. Verify both v1 and v2 remain preserved in complaint detail
    detail = client.get("/api/complaints/case-flagship-30").json()
    assert len(detail["recommendations"]) == 2
    assert detail["complaint"]["status"] == "Human Review"

    # 4. Moderator approves v2 recommendation
    r3 = client.post(
        "/api/complaints/case-flagship-30/moderator-decision",
        headers={"X-Demo-User-Id": "mod-01"},
        json={
            "action": "reject",
            "final_resolution": "Complaint rejected — Saturday purchase outside Mon-Thu offer terms",
            "reason": "Verified POS record txn-flagship-sat confirms Saturday 2026-12-19.",
        },
    )
    assert r3.status_code == 200
    assert r3.json()["complaint"]["status"] == "Rejected"


def test_gemini_unavailable_returns_graceful_503():
    storage.init_schema()
    storage.reset_all()
    seed_database(storage)
    client = TestClient(app)

    with patch("app.services.agent.orchestrator._create_gemini_client", side_effect=AgentServiceUnavailableError("Quota exhausted")):
        r = client.post("/api/complaints/case-valid-discount/investigate", headers={"X-Demo-User-Id": "cust-01"})
    assert r.status_code == 503
    assert "Quota exhausted" in r.json()["detail"]


def test_missing_gemini_api_key_returns_503_without_secret_leak(monkeypatch):
    from app.config import settings
    monkeypatch.setattr(settings, "gemini_api_key", "")
    storage.init_schema()
    storage.reset_all()
    seed_database(storage)
    client = TestClient(app)

    r = client.post("/api/complaints/case-valid-discount/investigate", headers={"X-Demo-User-Id": "cust-01"})
    assert r.status_code == 503
    assert "GEMINI_API_KEY" in r.json()["detail"]
    health = client.get("/api/health").json()
    assert health["gemini_api_configured"] is False
    assert "gemini_api_key" not in health

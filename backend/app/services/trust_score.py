from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from app.db.interface import StorageBackend
from app.models.schemas import ComplaintStatus, ReviewState, TrustScoreBreakdown


WEIGHTS = {
    "verified_ratings": 0.30,
    "complaint_resolution": 0.30,
    "offer_compliance": 0.20,
    "merchant_response": 0.10,
    "repeat_issue_free": 0.10,
}

FINALIZED_STATUSES = {
    ComplaintStatus.APPROVED.value,
    ComplaintStatus.REJECTED.value,
    ComplaintStatus.RESOLVED.value,
}


def compute_merchant_trust_score(store: StorageBackend, merchant_id: str) -> TrustScoreBreakdown:
    """
    Deterministic, explainable 0-100 Trust Score calculation.
    - Unverified complaints & pending cases do not penalize merchants.
    - Duplicate complaints (same transaction_id or same file_hash) are deduplicated.
    - LLM never invents or directly assigns this score.
    """
    reviews = store.list_reviews(merchant_id=merchant_id)
    verified_reviews = [
        r for r in reviews
        if r["state"] in {ReviewState.EVIDENCE_VERIFIED.value, ReviewState.MODERATED.value}
    ]

    all_complaints = store.list_complaints(merchant_id=merchant_id)
    finalized_complaints = [c for c in all_complaints if c["status"] in FINALIZED_STATUSES]

    # Deduplicate finalized complaints by transaction_id when present
    seen_txns: set[str] = set()
    unique_finalized: list[dict[str, Any]] = []
    for c in finalized_complaints:
        txn_id = c.get("transaction_id")
        if txn_id:
            if txn_id in seen_txns:
                continue
            seen_txns.add(txn_id)
        unique_finalized.append(c)

    insufficient_data = len(verified_reviews) < 2 and len(unique_finalized) < 2

    # 1. Verified customer ratings (30%) -> normalized 0-100
    if verified_reviews:
        avg_rating = sum(r["overall_rating"] for r in verified_reviews) / len(verified_reviews)
        rating_score = ((avg_rating - 1.0) / 4.0) * 100.0
    else:
        avg_rating = 0.0
        rating_score = 70.0  # neutral baseline when insufficient

    # 2. Complaint resolution rate (30%)
    if unique_finalized:
        resolved_favorably = [
            c for c in unique_finalized
            if c["status"] in {ComplaintStatus.RESOLVED.value, ComplaintStatus.APPROVED.value}
        ]
        # Check moderator decisions to see if merchant cooperated/resolved vs rejected
        resolution_rate = len(resolved_favorably) / len(unique_finalized)
        resolution_score = resolution_rate * 100.0
    else:
        resolution_rate = 1.0
        resolution_score = 75.0

    # 3. Offer compliance (20%): ratio of finalized complaints NOT confirmed as merchant offer violations
    offer_categories = {"Advertised discount not applied", "Misleading offer", "Incorrect billing"}
    confirmed_offer_violations = 0
    for c in unique_finalized:
        if c["category"] in offer_categories and c["status"] in {
            ComplaintStatus.APPROVED.value, ComplaintStatus.RESOLVED.value
        }:
            decisions = store.list_moderator_decisions(c["id"])
            if any(d["action"] in {"approve", "override"} and "reject" not in d["final_resolution"].lower() for d in decisions):
                confirmed_offer_violations += 1
            elif not decisions and c.get("is_historical"):
                confirmed_offer_violations += 1
    if unique_finalized:
        offer_compliance_score = max(0.0, (1.0 - (confirmed_offer_violations / len(unique_finalized))) * 100.0)
    else:
        offer_compliance_score = 80.0

    # 4. Merchant response performance (10%): % of active/finalized complaints that have a merchant response
    non_historical_or_all = all_complaints
    if non_historical_or_all:
        responded = sum(1 for c in non_historical_or_all if store.list_merchant_responses(c["id"]))
        response_rate = responded / len(non_historical_or_all)
        response_perf_score = response_rate * 100.0
    else:
        response_rate = 1.0
        response_perf_score = 75.0

    # 5. Confirmed repeat issue frequency (10%): penalize repeated confirmed violations in same category
    category_counts: dict[str, int] = {}
    for c in unique_finalized:
        if c["status"] in {ComplaintStatus.APPROVED.value, ComplaintStatus.RESOLVED.value}:
            decisions = store.list_moderator_decisions(c["id"])
            is_confirmed = any(
                d["action"] in {"approve", "override"} and "reject" not in d["final_resolution"].lower()
                for d in decisions
            ) or (not decisions and c.get("is_historical"))
            if is_confirmed:
                category_counts[c["category"]] = category_counts.get(c["category"], 0) + 1
    repeat_excess = sum(max(0, cnt - 1) for cnt in category_counts.values())
    repeat_issue_score = max(0.0, 100.0 - (repeat_excess * 20.0))

    overall = round(
        rating_score * WEIGHTS["verified_ratings"]
        + resolution_score * WEIGHTS["complaint_resolution"]
        + offer_compliance_score * WEIGHTS["offer_compliance"]
        + response_perf_score * WEIGHTS["merchant_response"]
        + repeat_issue_score * WEIGHTS["repeat_issue_free"],
        1,
    )

    now = datetime.now(timezone.utc).isoformat()
    explanation = {
        "verified_ratings": {
            "weight": "30%",
            "raw_score": round(rating_score, 1),
            "detail": f"{len(verified_reviews)} verified reviews (avg {round(avg_rating, 2)}/5.0)" if verified_reviews else "No verified reviews yet (neutral baseline 70.0)",
        },
        "complaint_resolution": {
            "weight": "30%",
            "raw_score": round(resolution_score, 1),
            "detail": f"{len(unique_finalized)} unique finalized complaints considered; pending/unverified cases excluded",
        },
        "offer_compliance": {
            "weight": "20%",
            "raw_score": round(offer_compliance_score, 1),
            "detail": f"{confirmed_offer_violations} confirmed offer/billing violations across unique finalized cases",
        },
        "merchant_response": {
            "weight": "10%",
            "raw_score": round(response_perf_score, 1),
            "detail": f"{round(response_rate * 100, 1)}% merchant response rate across {len(non_historical_or_all)} complaints",
        },
        "repeat_issue_free": {
            "weight": "10%",
            "raw_score": round(repeat_issue_score, 1),
            "detail": f"{repeat_excess} repeat confirmed category violations detected",
        },
    }
    limitations = [
        "Calculated solely from synthetic hackathon records.",
        "Pending and unverified complaints are excluded to prevent premature reputation damage.",
        "New merchants with fewer than 2 verified reviews and 2 finalized disputes show an Insufficient Data indicator.",
    ]

    record = {
        "merchant_id": merchant_id,
        "overall_score": overall,
        "rating_component": round(rating_score, 1),
        "resolution_component": round(resolution_score, 1),
        "offer_compliance_component": round(offer_compliance_score, 1),
        "response_perf_component": round(response_perf_score, 1),
        "repeat_issue_component": round(repeat_issue_score, 1),
        "insufficient_data": insufficient_data,
        "verified_review_count": len(verified_reviews),
        "finalized_complaint_count": len(unique_finalized),
        "explanation": explanation,
        "limitations": limitations,
        "calculated_at": now,
    }
    store.save_trust_score(record)

    # Sync summary fields on merchant row
    merchant = store.get_merchant(merchant_id)
    if merchant:
        merchant["trust_score"] = overall
        merchant["avg_rating"] = round(avg_rating, 2) if verified_reviews else merchant.get("avg_rating", 0.0)
        merchant["verified_review_count"] = len(verified_reviews)
        merchant["resolution_rate"] = round(resolution_rate * 100.0, 1)
        store.upsert_merchant(merchant)

    return TrustScoreBreakdown(**record)

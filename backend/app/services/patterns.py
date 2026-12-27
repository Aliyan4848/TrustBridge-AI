from __future__ import annotations

from collections import Counter
from typing import Any
from app.db.interface import StorageBackend
from app.models.schemas import ComplaintStatus


def compute_merchant_pattern_stats(store: StorageBackend, merchant_id: str) -> dict[str, Any]:
    """
    Deterministically computes recurring complaint patterns from synthetic records.
    Every statistic references underlying complaint IDs; never fabricates trends.
    """
    complaints = store.list_complaints(merchant_id=merchant_id)
    total = len(complaints)
    if total == 0:
        return {
            "merchant_id": merchant_id,
            "total_complaints": 0,
            "by_category": [],
            "by_day_of_week": [],
            "avg_amount_pkr": 0.0,
            "unresponded_count": 0,
            "recurring_issues": [],
            "preventive_recommendations": [
                "No historical complaints recorded yet. Maintain clear offer terms and prompt customer responses."
            ],
            "source_complaint_ids": [],
        }

    cat_counts: Counter[str] = Counter()
    day_counts: Counter[str] = Counter()
    cat_ids: dict[str, list[str]] = {}
    unresponded = 0
    total_amount = 0.0

    for c in complaints:
        cat = c["category"]
        cat_counts[cat] += 1
        cat_ids.setdefault(cat, []).append(c["case_number"])
        total_amount += float(c.get("amount_pkr", 0.0))

        if c.get("transaction_id"):
            txn = store.get_transaction(c["transaction_id"])
            if txn and txn.get("day_of_week"):
                day_counts[txn["day_of_week"]] += 1

        if not store.list_merchant_responses(c["id"]) and c["status"] not in {
            ComplaintStatus.RESOLVED.value,
            ComplaintStatus.REJECTED.value,
        }:
            unresponded += 1

    by_category = [
        {"category": cat, "count": cnt, "percentage": round((cnt / total) * 100, 1), "cases": cat_ids[cat]}
        for cat, cnt in cat_counts.most_common()
    ]
    by_day = [{"day": day, "count": cnt} for day, cnt in day_counts.most_common()]

    recurring_issues = [item for item in by_category if item["count"] >= 2]
    preventive: list[str] = []
    for issue in recurring_issues:
        cat = issue["category"]
        if "discount" in cat.lower() or "offer" in cat.lower():
            preventive.append(
                f"Recurring '{cat}' ({issue['count']} cases: {', '.join(issue['cases'][:3])}): "
                "Display valid days, minimum spend, and excluded items prominently at POS and in-app banners."
            )
        elif "billing" in cat.lower() or "duplicate" in cat.lower():
            preventive.append(
                f"Recurring '{cat}' ({issue['count']} cases: {', '.join(issue['cases'][:3])}): "
                "Add automated POS reconciliation and itemized digital receipts before payment capture."
            )
        elif "quality" in cat.lower() or "damaged" in cat.lower():
            preventive.append(
                f"Recurring '{cat}' ({issue['count']} cases: {', '.join(issue['cases'][:3])}): "
                "Implement pre-dispatch quality checklist and packaging verification."
            )
        else:
            preventive.append(
                f"Recurring '{cat}' ({issue['count']} cases: {', '.join(issue['cases'][:3])}): "
                "Review staff training and SLA for this category."
            )

    if unresponded > 0:
        preventive.append(
            f"{unresponded} complaint(s) currently lack a merchant response; responding within 24h improves Merchant Response Performance (10% of Trust Score)."
        )

    if not preventive:
        preventive.append("No recurring multi-case patterns detected; continue monitoring individual cases.")

    return {
        "merchant_id": merchant_id,
        "total_complaints": total,
        "by_category": by_category,
        "by_day_of_week": by_day,
        "avg_amount_pkr": round(total_amount / total, 2),
        "unresponded_count": unresponded,
        "recurring_issues": recurring_issues,
        "preventive_recommendations": preventive,
        "source_complaint_ids": [c["case_number"] for c in complaints],
    }

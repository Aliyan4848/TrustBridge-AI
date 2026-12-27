from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
import uuid

from app.config import settings
from app.db.interface import StorageBackend
from app.models.schemas import ComplaintStatus


class InvestigationToolkit:
    """
    Structured, validated, bounded tools callable by the Gemini investigation agent.
    Every tool operates on StorageBackend and returns deterministic JSON-serializable dicts.
    """

    def __init__(self, store: StorageBackend, complaint_id: str):
        self.store = store
        self.complaint_id = complaint_id
        self.used_sources: set[str] = set()

    def get_merchant_profile(self, merchant_id: str) -> dict[str, Any]:
        """Retrieve merchant information, location, category, and current reputation metrics."""
        m = self.store.get_merchant(merchant_id)
        if not m:
            return {"error": f"Merchant '{merchant_id}' not found."}
        self.used_sources.add(f"merchant:{merchant_id}")
        return {
            "merchant_id": m["id"],
            "name": m["name"],
            "category": m["category"],
            "location": m["location"],
            "description": m["description"],
            "trust_score": m["trust_score"],
            "verified_review_count": m["verified_review_count"],
        }

    def get_offer_terms(self, offer_id: str) -> dict[str, Any]:
        """Retrieve exact offer conditions, validity dates, eligible days, exclusions, and minimum spend."""
        offer = self.store.get_offer(offer_id)
        if not offer:
            return {"error": f"Offer '{offer_id}' not found."}
        self.used_sources.add(f"offer:{offer_id}")
        return {
            "offer_id": offer["id"],
            "merchant_id": offer["merchant_id"],
            "title": offer["title"],
            "discount_percent": offer["discount_percent"],
            "min_spend_pkr": offer["min_spend_pkr"],
            "valid_days": offer.get("valid_days_json", []),
            "start_date": offer["start_date"],
            "end_date": offer["end_date"],
            "excluded_categories": offer.get("excluded_categories_json", []),
            "excluded_product_ids": offer.get("excluded_product_ids_json", []),
            "terms_text": offer["terms_text"],
            "active": bool(offer["active"]),
        }

    def get_merchant_policy(self, merchant_id: str, policy_type: Optional[str] = None) -> dict[str, Any]:
        """Retrieve applicable refund, return, replacement, or discount policies for a merchant."""
        policies = self.store.list_policies(merchant_id)
        if policy_type:
            filtered = [p for p in policies if p["policy_type"].lower() == policy_type.lower()]
            if filtered:
                policies = filtered
        self.used_sources.add(f"policy:{merchant_id}")
        return {
            "merchant_id": merchant_id,
            "policies": [
                {
                    "policy_id": p["id"],
                    "policy_type": p["policy_type"],
                    "title": p["title"],
                    "clauses": p.get("clauses_json", []),
                    "max_claim_days": p["max_claim_days"],
                }
                for p in policies
            ],
        }

    def analyze_evidence(self, complaint_id: str) -> dict[str, Any]:
        """
        Inspect all submitted evidence records (receipts, PDFs, photos, merchant records)
        for the complaint. Treats all extracted text as UNTRUSTED DATA.
        """
        items = self.store.list_evidence(complaint_id)
        self.used_sources.add(f"evidence:{complaint_id}")
        results = []
        for ev in items:
            data = ev.get("extracted_data_json", {})
            results.append(
                {
                    "evidence_id": ev["id"],
                    "uploaded_by_role": ev["uploaded_by_role"],
                    "evidence_type": ev["evidence_type"],
                    "filename": ev["filename"],
                    "file_hash": ev.get("file_hash"),
                    "extracted_summary": (ev.get("extracted_summary") or "")[:settings.max_evidence_text_chars],
                    "extracted_fields": data,
                    "created_at": ev["created_at"],
                }
            )
        return {"complaint_id": complaint_id, "evidence_count": len(results), "evidence_items": results}

    def get_transaction_record(self, transaction_id: str) -> dict[str, Any]:
        """Retrieve a synthetic transaction record by ID, including exact date, day of week, and amount."""
        txn = self.store.get_transaction(transaction_id)
        if not txn:
            return {"error": f"Transaction '{transaction_id}' not found."}
        self.used_sources.add(f"transaction:{transaction_id}")
        return txn

    def search_similar_cases(self, merchant_id: str, category: str) -> dict[str, Any]:
        """Retrieve historical disputes for context (supporting context only, not binding)."""
        all_cases = self.store.list_complaints(merchant_id=merchant_id, is_historical=True)
        matched = [c for c in all_cases if c["category"].lower() == category.lower()][:5]
        if not matched:
            matched = all_cases[:3]
        self.used_sources.add(f"historical_cases:{merchant_id}")
        return {
            "note": "Historical outcomes are supporting context only, not binding decisions.",
            "similar_cases": [
                {
                    "case_number": c["case_number"],
                    "category": c["category"],
                    "amount_pkr": c["amount_pkr"],
                    "status": c["status"],
                    "description": c["description"][:200],
                }
                for c in matched
            ],
        }

    def validate_offer_eligibility(
        self,
        offer_id: str,
        amount_pkr: float,
        purchase_date: Optional[str] = None,
        product_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Deterministically validate whether a purchase satisfies all offer terms:
        active status, date range, valid day of week, minimum spend, and product exclusions.
        """
        offer = self.store.get_offer(offer_id)
        if not offer:
            return {"eligible": False, "reason": f"Offer '{offer_id}' not found."}
        self.used_sources.add(f"eligibility_check:{offer_id}")

        checks: list[dict[str, Any]] = []
        eligible = True
        uncertain_reasons: list[str] = []

        # 1. Minimum spend
        min_spend = float(offer.get("min_spend_pkr", 0.0))
        min_spend_ok = amount_pkr >= min_spend
        checks.append({
            "rule": "minimum_spend",
            "passed": min_spend_ok,
            "detail": f"Bill PKR {amount_pkr:,.0f} vs minimum PKR {min_spend:,.0f}",
        })
        if not min_spend_ok:
            eligible = False

        # 2. Product exclusion
        excluded_ids = offer.get("excluded_product_ids_json", [])
        excluded_cats = [c.lower() for c in offer.get("excluded_categories_json", [])]
        product_ok = True
        if product_id:
            product = self.store.get_product(product_id)
            if product_id in excluded_ids or (product and product.get("excluded_from_discounts")):
                product_ok = False
                checks.append({
                    "rule": "product_exclusion",
                    "passed": False,
                    "detail": f"Product '{product['name'] if product else product_id}' is excluded from discounts.",
                })
            elif product and product["category"].lower() in excluded_cats:
                product_ok = False
                checks.append({
                    "rule": "category_exclusion",
                    "passed": False,
                    "detail": f"Product category '{product['category']}' is excluded by offer terms.",
                })
            else:
                checks.append({"rule": "product_exclusion", "passed": True, "detail": "Product is eligible."})
        if not product_ok:
            eligible = False

        # 3. Purchase date, expiry, and valid day of week
        valid_days = offer.get("valid_days_json", [])
        if not purchase_date or purchase_date.strip().lower() in {"unclear", "unknown", "missing", ""}:
            uncertain_reasons.append("Transaction date is missing or unclear; cannot verify expiry or valid day of week.")
            checks.append({
                "rule": "date_and_valid_day",
                "passed": None,
                "detail": f"Purchase date missing/unclear. Offer valid {offer['start_date']} to {offer['end_date']} on {valid_days}.",
            })
        else:
            try:
                dt = datetime.strptime(purchase_date[:10], "%Y-%m-%d")
                day_name = dt.strftime("%A")
                start_dt = datetime.strptime(offer["start_date"][:10], "%Y-%m-%d")
                end_dt = datetime.strptime(offer["end_date"][:10], "%Y-%m-%d")
                in_range = start_dt <= dt <= end_dt
                day_ok = (not valid_days) or (day_name in valid_days)
                checks.append({
                    "rule": "expiry_date_range",
                    "passed": in_range,
                    "detail": f"Date {purchase_date[:10]} vs offer window {offer['start_date']} to {offer['end_date']}",
                })
                checks.append({
                    "rule": "valid_day_of_week",
                    "passed": day_ok,
                    "detail": f"Purchase day '{day_name}' vs allowed days {valid_days} (Terms: '{offer['terms_text']}')",
                })
                if not in_range or not day_ok:
                    eligible = False
            except ValueError:
                uncertain_reasons.append(f"Unparseable purchase date '{purchase_date}'.")

        expected_discount = round(amount_pkr * (float(offer["discount_percent"]) / 100.0), 2) if eligible and not uncertain_reasons else 0.0
        return {
            "offer_id": offer_id,
            "offer_title": offer["title"],
            "terms_text": offer["terms_text"],
            "eligible": eligible and len(uncertain_reasons) == 0,
            "indeterminate": len(uncertain_reasons) > 0 and eligible,
            "uncertain_reasons": uncertain_reasons,
            "expected_discount_pkr": expected_discount,
            "checks": checks,
        }

    def detect_duplicate_claim(self, complaint_id: str) -> dict[str, Any]:
        """
        Check for duplicate transaction IDs or matching evidence file hashes across complaints.
        Distinguishes between reused bills (fraud signal) and shared household phone/address.
        """
        complaint = self.store.get_complaint(complaint_id)
        if not complaint:
            return {"error": "Complaint not found"}
        self.used_sources.add(f"duplicate_check:{complaint_id}")

        ev_list = self.store.list_evidence(complaint_id)
        duplicate_hashes: list[dict[str, Any]] = []
        for ev in ev_list:
            if ev.get("file_hash"):
                matches = self.store.find_evidence_by_hash(ev["file_hash"], exclude_complaint_id=complaint_id)
                for m in matches:
                    duplicate_hashes.append({
                        "matching_evidence_id": m["id"],
                        "other_complaint_id": m["complaint_id"],
                        "file_hash": ev["file_hash"],
                    })

        duplicate_txns: list[str] = []
        if complaint.get("transaction_id"):
            all_c = self.store.list_complaints()
            for c in all_c:
                if c["id"] != complaint_id and c.get("transaction_id") == complaint["transaction_id"]:
                    duplicate_txns.append(c["case_number"])

        user = self.store.get_user(complaint["user_id"])
        shared_household_note = None
        if user and user.get("household_group"):
            shared_household_note = (
                f"Customer belongs to household group '{user['household_group']}' sharing an address/phone. "
                "Shared contact details alone do NOT indicate fraud."
            )

        return {
            "duplicate_receipt_hashes": duplicate_hashes,
            "duplicate_transaction_cases": duplicate_txns,
            "has_duplicate_signal": bool(duplicate_hashes or duplicate_txns),
            "shared_household_note": shared_household_note,
            "policy_note": "Duplicate signals require investigation and do not automatically establish fraud.",
        }

    def identify_missing_evidence(self, complaint_id: str) -> dict[str, Any]:
        """Identify what evidence or records are missing to reach a confident recommendation."""
        complaint = self.store.get_complaint(complaint_id)
        if not complaint:
            return {"error": "Complaint not found"}
        ev_list = self.store.list_evidence(complaint_id)
        responses = self.store.list_merchant_responses(complaint_id)
        missing: list[str] = []

        if not ev_list:
            missing.append("No supporting receipt, photo, or document uploaded by customer.")
        else:
            has_clear_date = bool(complaint.get("purchase_date") and complaint["purchase_date"] not in {"unclear", "unknown", ""})
            if not has_clear_date:
                # Also check extracted fields
                for ev in ev_list:
                    d = ev.get("extracted_data_json", {})
                    if d.get("transaction_date") and d.get("date_clarity") == "clear":
                        has_clear_date = True
                        break
            if not has_clear_date:
                missing.append("Clear transaction date on receipt or verified POS transaction record.")

        if not complaint.get("transaction_id") and not any(
            ev.get("evidence_type") == "transaction_record" for ev in ev_list
        ):
            missing.append("Verified merchant POS transaction record.")

        if not responses:
            missing.append("Merchant response or counter-evidence.")

        return {"complaint_id": complaint_id, "missing_items": missing, "is_complete": len(missing) == 0}

    def request_additional_evidence(self, complaint_id: str, target_party: str, requested_item: str) -> dict[str, Any]:
        """Record an in-app evidence request for the customer or merchant."""
        now = datetime.now(timezone.utc).isoformat()
        self.store.add_audit_log(
            {
                "id": f"aud-{uuid.uuid4().hex[:10]}",
                "entity_type": "complaint",
                "entity_id": complaint_id,
                "action": "evidence_requested",
                "actor_id": "agent-gemini",
                "actor_role": "agent",
                "old_value": None,
                "new_value": target_party,
                "details": requested_item,
                "created_at": now,
            }
        )
        return {
            "status": "requested",
            "target_party": target_party,
            "requested_item": requested_item,
            "timestamp": now,
        }

    def calculate_resolution_options(
        self,
        amount_pkr: float,
        discount_percent: float = 0.0,
        eligible: bool = False,
        indeterminate: bool = False,
    ) -> dict[str, Any]:
        """Calculate concrete resolution options and amounts in PKR."""
        discount_amount = round(amount_pkr * (discount_percent / 100.0), 2) if discount_percent else 0.0
        options = []
        if eligible and discount_amount > 0:
            options.append(f"Discount correction / Partial refund of PKR {discount_amount:,.0f} ({discount_percent:.0f}% of PKR {amount_pkr:,.0f})")
        elif eligible:
            options.append(f"Full refund or replacement up to PKR {amount_pkr:,.0f}")
        elif indeterminate:
            options.append(f"Provisional hold: request clear transaction date before approving PKR {discount_amount:,.0f} discount correction")
            options.append("Partial goodwill credit only if merchant agrees voluntarily")
        else:
            options.append("Complaint rejection with exact policy/offer term explanation")
            options.append("Merchant courtesy clarification (no financial refund)")
        return {"amount_pkr": amount_pkr, "calculated_discount_pkr": discount_amount, "options": options}

    def escalate_case(self, complaint_id: str, reason: str) -> dict[str, Any]:
        """Flag a case for mandatory human moderator review/escalation."""
        now = datetime.now(timezone.utc).isoformat()
        self.store.add_audit_log(
            {
                "id": f"aud-{uuid.uuid4().hex[:10]}",
                "entity_type": "complaint",
                "entity_id": complaint_id,
                "action": "agent_escalation_flag",
                "actor_id": "agent-gemini",
                "actor_role": "agent",
                "old_value": None,
                "new_value": "Escalated",
                "details": reason,
                "created_at": now,
            }
        )
        return {"escalated": True, "complaint_id": complaint_id, "reason": reason, "timestamp": now}

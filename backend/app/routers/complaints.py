from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status

from app.config import settings
from app.db.interface import StorageBackend
from app.models.schemas import (
    ComplaintCreateRequest,
    ComplaintStatus,
    MerchantResponseRequest,
    UserRole,
)
from app.services.agent.orchestrator import (
    AgentServiceUnavailableError,
    DuplicateInvestigationError,
    extract_evidence_multimodal,
    run_investigation,
)
from app.services.auth import get_current_user, get_storage, require_roles
from app.services.state_machine import transition_complaint_status
from app.services.uploads import save_validated_upload

router = APIRouter(prefix="/api/complaints", tags=["complaints"])


@router.get("")
def list_complaints(
    merchant_id: Optional[str] = Query(default=None),
    user_id: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    include_historical: bool = Query(default=False),
    store: StorageBackend = Depends(get_storage),
):
    items = store.list_complaints(
        merchant_id=merchant_id,
        user_id=user_id,
        status=status_filter,
        is_historical=None if include_historical else False,
    )
    enriched = []
    for c in items:
        m = store.get_merchant(c["merchant_id"])
        recs = store.list_recommendations(c["id"])
        latest_rec = recs[-1] if recs else None
        enriched.append({
            **c,
            "merchant_name": m["name"] if m else c["merchant_id"],
            "latest_recommendation": latest_rec,
        })
    return {"complaints": enriched}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_complaint(
    payload: ComplaintCreateRequest,
    user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    store: StorageBackend = Depends(get_storage),
):
    merchant = store.get_merchant(payload.merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    now = datetime.now(timezone.utc).isoformat()
    cid = f"case-{uuid.uuid4().hex[:8]}"
    case_number = f"TB-2026-{uuid.uuid4().hex[:4].upper()}"
    is_high_value = payload.amount_pkr >= settings.high_value_threshold_pkr

    complaint = store.create_complaint(
        {
            "id": cid,
            "case_number": case_number,
            "user_id": user["id"],
            "merchant_id": payload.merchant_id,
            "product_id": payload.product_id,
            "offer_id": payload.offer_id,
            "transaction_id": payload.transaction_id,
            "category": payload.category,
            "description": payload.description,
            "purchase_date": payload.purchase_date,
            "amount_pkr": payload.amount_pkr,
            "requested_resolution": payload.requested_resolution,
            "status": ComplaintStatus.SUBMITTED.value,
            "is_high_value": is_high_value,
            "is_historical": False,
            "current_investigation_id": None,
            "created_at": now,
            "updated_at": now,
        }
    )
    store.add_claim({
        "id": f"clm-{uuid.uuid4().hex[:8]}",
        "complaint_id": cid,
        "claim_text": payload.description[:300],
        "status": "unverified",
    })
    store.add_audit_log({
        "id": f"aud-{uuid.uuid4().hex[:10]}",
        "entity_type": "complaint",
        "entity_id": cid,
        "action": "complaint_created",
        "actor_id": user["id"],
        "actor_role": user["role"],
        "old_value": None,
        "new_value": ComplaintStatus.SUBMITTED.value,
        "details": f"Created {case_number} (PKR {payload.amount_pkr:,.0f})",
        "created_at": now,
    })
    return {"complaint": complaint}


@router.get("/{complaint_id}")
def get_complaint_detail(complaint_id: str, store: StorageBackend = Depends(get_storage)):
    c = store.get_complaint(complaint_id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    merchant = store.get_merchant(c["merchant_id"])
    customer = store.get_user(c["user_id"])
    offer = store.get_offer(c["offer_id"]) if c.get("offer_id") else None
    product = store.get_product(c["product_id"]) if c.get("product_id") else None
    transaction = store.get_transaction(c["transaction_id"]) if c.get("transaction_id") else None
    evidence = store.list_evidence(complaint_id)
    merchant_responses = store.list_merchant_responses(complaint_id)
    runs = store.list_investigation_runs(complaint_id)
    runs_with_logs = [
        {**r, "tool_logs": store.list_tool_logs(r["id"])}
        for r in runs
    ]
    recommendations = store.list_recommendations(complaint_id)
    moderator_decisions = store.list_moderator_decisions(complaint_id)
    audit_logs = store.list_audit_logs(entity_id=complaint_id)

    return {
        "complaint": c,
        "merchant": merchant,
        "customer": {"id": customer["id"], "name": customer["name"]} if customer else None,
        "offer": offer,
        "product": product,
        "transaction": transaction,
        "evidence": evidence,
        "merchant_responses": merchant_responses,
        "investigation_runs": runs_with_logs,
        "recommendations": recommendations,
        "moderator_decisions": moderator_decisions,
        "audit_logs": audit_logs,
    }


@router.post("/{complaint_id}/evidence")
async def upload_evidence(
    complaint_id: str,
    evidence_type: str = Form(default="receipt_image"),
    note: str = Form(default=""),
    file: Optional[UploadFile] = File(default=None),
    user: dict = Depends(require_roles(UserRole.CUSTOMER, UserRole.MERCHANT, UserRole.MODERATOR)),
    store: StorageBackend = Depends(get_storage),
):
    c = store.get_complaint(complaint_id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    now = datetime.now(timezone.utc).isoformat()
    if file is not None:
        meta = await save_validated_upload(file)
        with open(str(meta["stored_path"]), "rb") as fh:
            raw_bytes = fh.read()
        extracted = extract_evidence_multimodal(
            raw_bytes, str(meta["mime_type"]), str(meta["original_filename"])
        )
        ev_record = store.add_evidence(
            {
                "id": f"ev-{uuid.uuid4().hex[:10]}",
                "complaint_id": complaint_id,
                "uploaded_by_user_id": user["id"],
                "uploaded_by_role": user["role"],
                "evidence_type": evidence_type,
                "filename": str(meta["original_filename"]),
                "file_path": str(meta["stored_path"]),
                "mime_type": str(meta["mime_type"]),
                "file_hash": str(meta["file_hash"]),
                "extracted_summary": extracted["summary"],
                "extracted_data": extracted["fields"],
                "created_at": now,
            }
        )
    else:
        if not note.strip():
            raise HTTPException(status_code=400, detail="Provide either a file or a text evidence note.")
        ev_record = store.add_evidence(
            {
                "id": f"ev-{uuid.uuid4().hex[:10]}",
                "complaint_id": complaint_id,
                "uploaded_by_user_id": user["id"],
                "uploaded_by_role": user["role"],
                "evidence_type": evidence_type,
                "filename": "text_evidence_note.txt",
                "file_path": None,
                "mime_type": "text/plain",
                "file_hash": hashlib.sha256(note.encode("utf-8")).hexdigest(),
                "extracted_summary": note[:500],
                "extracted_data": {"note": note[:2000]},
                "created_at": now,
            }
        )

    store.add_audit_log({
        "id": f"aud-{uuid.uuid4().hex[:10]}",
        "entity_type": "complaint",
        "entity_id": complaint_id,
        "action": "evidence_uploaded",
        "actor_id": user["id"],
        "actor_role": user["role"],
        "old_value": None,
        "new_value": ev_record["filename"],
        "details": f"Uploaded {evidence_type}",
        "created_at": now,
    })
    return {"evidence": ev_record}


@router.post("/{complaint_id}/merchant-response")
def submit_merchant_response(
    complaint_id: str,
    payload: MerchantResponseRequest,
    user: dict = Depends(require_roles(UserRole.MERCHANT)),
    store: StorageBackend = Depends(get_storage),
):
    c = store.get_complaint(complaint_id)
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")

    if user.get("merchant_id") and user["merchant_id"] != c["merchant_id"]:
        raise HTTPException(
            status_code=403,
            detail="Merchant user is not authorized to respond to another merchant's complaint.",
        )

    now = datetime.now(timezone.utc).isoformat()
    evidence_id = None

    # If merchant provides a synthetic transaction_id (e.g. txn-flagship-sat), link it & record evidence!
    if payload.transaction_id:
        txn = store.get_transaction(payload.transaction_id)
        if not txn or txn["merchant_id"] != c["merchant_id"]:
            raise HTTPException(status_code=400, detail="Invalid transaction_id for this merchant.")
        store.update_complaint(
            complaint_id,
            {
                "transaction_id": txn["id"],
                "purchase_date": txn["transaction_date"],
                "updated_at": now,
            },
        )
        ev = store.add_evidence(
            {
                "id": f"ev-{uuid.uuid4().hex[:10]}",
                "complaint_id": complaint_id,
                "uploaded_by_user_id": user["id"],
                "uploaded_by_role": "merchant",
                "evidence_type": "transaction_record",
                "filename": f"POS_Record_{txn['receipt_number']}.json",
                "file_path": None,
                "mime_type": "application/json",
                "file_hash": hashlib.sha256(txn["id"].encode("utf-8")).hexdigest(),
                "extracted_summary": (
                    f"Verified POS Transaction {txn['receipt_number']}: Date {txn['transaction_date']} "
                    f"({txn['day_of_week']}), Amount PKR {txn['amount_pkr']:,.0f}, Discount Applied PKR {txn['discount_applied_pkr']:,.0f}."
                ),
                "extracted_data": {
                    "transaction_id": txn["id"],
                    "transaction_date": txn["transaction_date"],
                    "day_of_week": txn["day_of_week"],
                    "amount_pkr": txn["amount_pkr"],
                    "date_clarity": "clear",
                },
                "created_at": now,
            }
        )
        evidence_id = ev["id"]

    resp = store.add_merchant_response(
        {
            "id": f"mresp-{uuid.uuid4().hex[:10]}",
            "complaint_id": complaint_id,
            "merchant_user_id": user["id"],
            "response_text": payload.response_text,
            "claim_responses": payload.claim_responses,
            "proposed_resolution": payload.proposed_resolution,
            "evidence_id": evidence_id,
            "created_at": now,
        }
    )

    store.add_audit_log({
        "id": f"aud-{uuid.uuid4().hex[:10]}",
        "entity_type": "complaint",
        "entity_id": complaint_id,
        "action": "merchant_response_submitted",
        "actor_id": user["id"],
        "actor_role": user["role"],
        "old_value": None,
        "new_value": payload.proposed_resolution,
        "details": f"Transaction linked: {payload.transaction_id or 'none'}",
        "created_at": now,
    })

    reinvestigation = None
    if payload.trigger_reinvestigation:
        try:
            reinvestigation = run_investigation(
                store,
                complaint_id,
                trigger_reason="merchant_counter_evidence_submitted",
                actor_id=user["id"],
                actor_role=user["role"],
            )
        except AgentServiceUnavailableError as exc:
            return {
                "merchant_response": resp,
                "reinvestigation_error": str(exc),
            }
        except DuplicateInvestigationError as exc:
            raise HTTPException(status_code=409, detail=str(exc))

    return {"merchant_response": resp, "reinvestigation": reinvestigation}

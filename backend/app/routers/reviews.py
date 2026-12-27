from __future__ import annotations

from datetime import datetime, timezone
import uuid
from fastapi import APIRouter, Depends, HTTPException

from app.db.interface import StorageBackend
from app.models.schemas import ReviewCreateRequest, ReviewState, UserRole
from app.services.auth import get_storage, require_roles
from app.services.trust_score import compute_merchant_trust_score

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


@router.post("")
def create_review(
    payload: ReviewCreateRequest,
    user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    store: StorageBackend = Depends(get_storage),
):
    merchant = store.get_merchant(payload.merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    # Deterministic verification rule: never mark verified just because AI thinks so.
    state = ReviewState.UNVERIFIED.value
    if payload.transaction_id:
        txn = store.get_transaction(payload.transaction_id)
        if txn and txn["merchant_id"] == payload.merchant_id and txn["user_id"] == user["id"]:
            state = ReviewState.EVIDENCE_VERIFIED.value
        else:
            state = ReviewState.EVIDENCE_SUBMITTED.value

    review = store.create_review(
        {
            "id": f"rev-{uuid.uuid4().hex[:10]}",
            "merchant_id": payload.merchant_id,
            "user_id": user["id"],
            "product_id": payload.product_id,
            "transaction_id": payload.transaction_id,
            "overall_rating": payload.overall_rating,
            "quality_rating": payload.quality_rating,
            "comment": payload.comment,
            "state": state,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    compute_merchant_trust_score(store, payload.merchant_id)
    return {"review": review}

from __future__ import annotations

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.interface import StorageBackend
from app.services.auth import get_storage
from app.services.patterns import compute_merchant_pattern_stats
from app.services.trust_score import compute_merchant_trust_score

router = APIRouter(prefix="/api", tags=["merchants"])


@router.get("/merchants")
def list_merchants(
    category: Optional[str] = Query(default=None),
    location: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    store: StorageBackend = Depends(get_storage),
):
    merchants = store.list_merchants(category=category, location=location, search=search)
    result = []
    for m in merchants:
        offers = [o for o in store.list_offers(m["id"]) if o["active"]]
        ts = store.get_trust_score(m["id"])
        result.append({
            **m,
            "active_offer_count": len(offers),
            "offers": offers[:3],
            "insufficient_data": bool(ts.get("insufficient_data")) if ts else True,
        })
    return {"merchants": result}


@router.get("/merchants/{merchant_id}")
def get_merchant_detail(merchant_id: str, store: StorageBackend = Depends(get_storage)):
    merchant = store.get_merchant(merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    products = store.list_products(merchant_id)
    offers = store.list_offers(merchant_id)
    policies = store.list_policies(merchant_id)
    reviews = store.list_reviews(merchant_id=merchant_id)
    trust_score = compute_merchant_trust_score(store, merchant_id)
    patterns = compute_merchant_pattern_stats(store, merchant_id)

    return {
        "merchant": store.get_merchant(merchant_id),
        "products": products,
        "offers": offers,
        "policies": policies,
        "reviews": reviews,
        "trust_score": trust_score.model_dump(),
        "complaint_stats": {
            "total_complaints": patterns["total_complaints"],
            "by_category": patterns["by_category"],
            "unresponded_count": patterns["unresponded_count"],
        },
    }


@router.get("/merchants/{merchant_id}/patterns")
def get_merchant_patterns(merchant_id: str, store: StorageBackend = Depends(get_storage)):
    merchant = store.get_merchant(merchant_id)
    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")
    return compute_merchant_pattern_stats(store, merchant_id)


@router.get("/offers/{offer_id}")
def get_offer_detail(offer_id: str, store: StorageBackend = Depends(get_storage)):
    offer = store.get_offer(offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    merchant = store.get_merchant(offer["merchant_id"])
    return {"offer": offer, "merchant": merchant}

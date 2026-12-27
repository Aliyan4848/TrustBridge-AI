from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from app.db.interface import StorageBackend
from app.models.schemas import ComplaintStatus, ReviewState
from app.services.trust_score import compute_merchant_trust_score


def seed_database(store: StorageBackend) -> None:
    if store.is_seeded():
        return

    now = datetime.now(timezone.utc).isoformat()

    # 1. Users (15 customers + 3 merchants + 2 moderators = 20 fictional accounts)
    users = [
        {"id": "cust-01", "name": "Amina Tariq (Demo Customer)", "email": "amina.tariq@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-01", "created_at": now},
        {"id": "cust-02", "name": "Bilal Afridi", "email": "bilal.afridi@demo.local", "role": "customer", "household_group": "family-khan-01", "phone_hash": "ph-family-01", "created_at": now},
        {"id": "cust-03", "name": "Sana Afridi", "email": "sana.afridi@demo.local", "role": "customer", "household_group": "family-khan-01", "phone_hash": "ph-family-01", "created_at": now},
        {"id": "cust-04", "name": "Usman Qureshi", "email": "usman.q@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-04", "created_at": now},
        {"id": "cust-05", "name": "Zainab Malik", "email": "zainab.m@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-05", "created_at": now},
        {"id": "cust-06", "name": "Hamza Siddiqui", "email": "hamza.s@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-06", "created_at": now},
        {"id": "cust-07", "name": "Hira Nawaz", "email": "hira.n@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-07", "created_at": now},
        {"id": "cust-08", "name": "Fawad Raza", "email": "fawad.r@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-08", "created_at": now},
        {"id": "cust-09", "name": "Maham Yousaf", "email": "maham.y@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-09", "created_at": now},
        {"id": "cust-10", "name": "Saad Khattak", "email": "saad.k@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-10", "created_at": now},
        {"id": "cust-11", "name": "Nadia Gul", "email": "nadia.g@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-11", "created_at": now},
        {"id": "cust-12", "name": "Omar Farooq", "email": "omar.f@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-12", "created_at": now},
        {"id": "cust-13", "name": "Ayesha Javed", "email": "ayesha.j@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-13", "created_at": now},
        {"id": "cust-14", "name": "Taimoor Shah", "email": "taimoor.s@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-14", "created_at": now},
        {"id": "cust-15", "name": "Komal Rehman", "email": "komal.r@demo.local", "role": "customer", "household_group": None, "phone_hash": "ph-15", "created_at": now},
        # Merchants
        {"id": "merch-user-01", "name": "Khyber Flame Manager (Demo Merchant)", "email": "manager@khyberflame.demo", "role": "merchant", "merchant_id": "m-01", "created_at": now},
        {"id": "merch-user-02", "name": "Indus Tech Rep (Demo Merchant)", "email": "support@industech.demo", "role": "merchant", "merchant_id": "m-04", "created_at": now},
        {"id": "merch-user-03", "name": "Margalla Roasters Rep", "email": "hello@margallaroasters.demo", "role": "merchant", "merchant_id": "m-08", "created_at": now},
        # Moderators
        {"id": "mod-01", "name": "Tariq Mahmood (Demo Moderator)", "email": "tariq.mod@trustbridge.demo", "role": "moderator", "created_at": now},
        {"id": "mod-02", "name": "Sadia Humayun (Senior Moderator)", "email": "sadia.mod@trustbridge.demo", "role": "moderator", "created_at": now},
    ]
    for u in users:
        store.upsert_user(u)

    # 2. Merchants (10 fictional merchants across 6 categories)
    merchants = [
        {"id": "m-01", "name": "Khyber Flame Kitchen", "category": "Restaurants", "location": "University Town, Peshawar", "description": "Fictional traditional BBQ and family dining restaurant.", "verified": True, "created_at": now},
        {"id": "m-02", "name": "Peshawar Heritage Bistro", "category": "Restaurants", "location": "Saddar, Peshawar", "description": "Fictional fusion cafe and dinner spot.", "verified": True, "created_at": now},
        {"id": "m-03", "name": "Saffron Silk Apparel", "category": "Clothing", "location": "Gulberg, Lahore", "description": "Fictional seasonal pret and formal clothing boutique.", "verified": True, "created_at": now},
        {"id": "m-04", "name": "Indus Tech Hub", "category": "Electronics", "location": "Blue Area, Islamabad", "description": "Fictional consumer electronics, audio, and accessories store.", "verified": True, "created_at": now},
        {"id": "m-05", "name": "BazaarDirect Online", "category": "Online retail", "location": "Karachi (Nationwide)", "description": "Fictional multi-category e-commerce marketplace.", "verified": True, "created_at": now},
        {"id": "m-06", "name": "Noor Glow Salon & Spa", "category": "Beauty and salons", "location": "Hayatabad, Peshawar", "description": "Fictional hair, skincare, and bridal salon.", "verified": True, "created_at": now},
        {"id": "m-07", "name": "GreenBasket Mart", "category": "Grocery stores", "location": "F-10 Markaz, Islamabad", "description": "Fictional neighborhood organic and daily grocery mart.", "verified": True, "created_at": now},
        {"id": "m-08", "name": "Margalla Coffee Roasters", "category": "Restaurants", "location": "F-6, Islamabad", "description": "Fictional specialty coffee house and bakery.", "verified": True, "created_at": now},
        {"id": "m-09", "name": "Karakoram Outdoors", "category": "Clothing", "location": "Rawalpindi", "description": "Fictional trekking apparel and outdoor gear retailer.", "verified": True, "created_at": now},
        {"id": "m-10", "name": "Chinar Book & Tech", "category": "Online retail", "location": "Lahore", "description": "Fictional online bookstore and stationery hub (new merchant).", "verified": True, "created_at": now},
    ]
    for m in merchants:
        store.upsert_merchant(m)

    # 3. Products (25 synthetic products)
    products = [
        {"id": "p-01", "merchant_id": "m-01", "name": "Family Peshawari Platter", "category": "Main Course", "price_pkr": 4000, "excluded_from_discounts": False, "description": "Mixed grill platter for 4 persons."},
        {"id": "p-02", "merchant_id": "m-01", "name": "Chapli Kabab Special", "category": "Main Course", "price_pkr": 1400, "excluded_from_discounts": False, "description": "Traditional spiced beef kabab."},
        {"id": "p-03", "merchant_id": "m-01", "name": "Imported Beverage Pack", "category": "Beverages", "price_pkr": 800, "excluded_from_discounts": True, "description": "Excluded from promotional discounts."},
        {"id": "p-04", "merchant_id": "m-02", "name": "Saffron Chicken Karahi", "category": "Main Course", "price_pkr": 2600, "excluded_from_discounts": False, "description": "Signature clay-pot karahi."},
        {"id": "p-05", "merchant_id": "m-02", "name": "Artisan Dessert Trio", "category": "Desserts", "price_pkr": 1200, "excluded_from_discounts": False, "description": "Three house-made desserts."},
        {"id": "p-06", "merchant_id": "m-03", "name": "Embroidered Lawn 3-Piece", "category": "Apparel", "price_pkr": 6500, "excluded_from_discounts": False, "description": "Summer unstitched collection."},
        {"id": "p-07", "merchant_id": "m-03", "name": "Bridal Silk Shawl", "category": "Formal", "price_pkr": 14500, "excluded_from_discounts": True, "description": "Limited edition excluded from seasonal promos."},
        {"id": "p-08", "merchant_id": "m-04", "name": "Nova ANC Wireless Headphones", "category": "Audio", "price_pkr": 12500, "excluded_from_discounts": False, "description": "Active noise cancelling over-ear headphones."},
        {"id": "p-09", "merchant_id": "m-04", "name": "Apex Pro Smartphone 256GB", "category": "Flagship Phones", "price_pkr": 85000, "excluded_from_discounts": True, "description": "Flagship phone excluded from coupon discounts."},
        {"id": "p-10", "merchant_id": "m-04", "name": "USB-C Fast GaN Charger 65W", "category": "Accessories", "price_pkr": 4200, "excluded_from_discounts": False, "description": "Dual-port GaN wall adapter."},
        {"id": "p-11", "merchant_id": "m-05", "name": "Smart Air Fryer 5L", "category": "Home Appliances", "price_pkr": 18000, "excluded_from_discounts": False, "description": "Digital air fryer with 1-year warranty."},
        {"id": "p-12", "merchant_id": "m-05", "name": "Ergonomic Desk Lamp", "category": "Home Office", "price_pkr": 3500, "excluded_from_discounts": False, "description": "LED dimmable study lamp."},
        {"id": "p-13", "merchant_id": "m-05", "name": "Ceramic Knife Set", "category": "Kitchen", "price_pkr": 2900, "excluded_from_discounts": False, "description": "5-piece kitchen knife set."},
        {"id": "p-14", "merchant_id": "m-06", "name": "Hydra Facial Session", "category": "Skincare", "price_pkr": 5500, "excluded_from_discounts": False, "description": "60-minute deep hydration treatment."},
        {"id": "p-15", "merchant_id": "m-06", "name": "Keratin Hair Treatment", "category": "Haircare", "price_pkr": 9000, "excluded_from_discounts": False, "description": "Formaldehyde-free smoothing treatment."},
        {"id": "p-16", "merchant_id": "m-07", "name": "Organic Honey & Pantry Box", "category": "Pantry", "price_pkr": 3200, "excluded_from_discounts": False, "description": "Curated organic pantry staples."},
        {"id": "p-17", "merchant_id": "m-07", "name": "Fresh Produce Weekly Basket", "category": "Produce", "price_pkr": 2400, "excluded_from_discounts": False, "description": "Seasonal fruits and vegetables."},
        {"id": "p-18", "merchant_id": "m-08", "name": "Single Origin Pour-Over & Pastry", "category": "Cafe", "price_pkr": 2200, "excluded_from_discounts": False, "description": "Two specialty coffees and croissants."},
        {"id": "p-19", "merchant_id": "m-08", "name": "Roasted Arabica Beans 500g", "category": "Retail Beans", "price_pkr": 2800, "excluded_from_discounts": False, "description": "Whole bean medium roast."},
        {"id": "p-20", "merchant_id": "m-09", "name": "All-Weather Trekking Jacket", "category": "Outerwear", "price_pkr": 11000, "excluded_from_discounts": False, "description": "Waterproof breathable shell."},
        {"id": "p-21", "merchant_id": "m-09", "name": "Thermal Hiking Socks (3-Pack)", "category": "Accessories", "price_pkr": 1800, "excluded_from_discounts": False, "description": "Merino blend socks."},
        {"id": "p-22", "merchant_id": "m-10", "name": "Systems Design Hardcover", "category": "Books", "price_pkr": 3100, "excluded_from_discounts": False, "description": "Technical reference book."},
        {"id": "p-23", "merchant_id": "m-10", "name": "Fountain Pen Gift Set", "category": "Stationery", "price_pkr": 2500, "excluded_from_discounts": False, "description": "Fine nib pen with ink bottle."},
        {"id": "p-24", "merchant_id": "m-02", "name": "Weekend Brunch Combo", "category": "Breakfast", "price_pkr": 2800, "excluded_from_discounts": False, "description": "Weekend-only brunch platter."},
        {"id": "p-25", "merchant_id": "m-03", "name": "Cotton Kurta Classic", "category": "Apparel", "price_pkr": 4200, "excluded_from_discounts": False, "description": "Breathable cotton kurta."},
    ]
    for p in products:
        store.upsert_product(p)

    # 4. Offers (30 synthetic offers)
    offers = [
        {
            "id": "off-kf-30",
            "merchant_id": "m-01",
            "title": "Weekday Feast 30% Off",
            "discount_percent": 30,
            "min_spend_pkr": 2000,
            "valid_days": ["Monday", "Tuesday", "Wednesday", "Thursday"],
            "start_date": "2026-10-01",
            "end_date": "2026-12-31",
            "excluded_categories": ["Beverages"],
            "excluded_product_ids": ["p-03"],
            "terms_text": "This offer is valid Monday through Thursday only. Minimum spend PKR 2,000. Excludes imported beverages.",
            "active": True,
        },
        {
            "id": "off-kf-15-exp",
            "merchant_id": "m-01",
            "title": "Autumn Lunch 15% Off (Expired)",
            "discount_percent": 15,
            "min_spend_pkr": 1500,
            "valid_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "start_date": "2026-09-01",
            "end_date": "2026-11-15",
            "excluded_categories": [],
            "excluded_product_ids": [],
            "terms_text": "Valid 2026-09-01 to 2026-11-15 only. Expired after 2026-11-15.",
            "active": False,
        },
        {
            "id": "off-mr-20",
            "merchant_id": "m-08",
            "title": "Midweek Coffee & Pastry 20% Off",
            "discount_percent": 20,
            "min_spend_pkr": 1500,
            "valid_days": ["Monday", "Tuesday", "Wednesday", "Thursday"],
            "start_date": "2026-11-01",
            "end_date": "2026-12-31",
            "excluded_categories": [],
            "excluded_product_ids": [],
            "terms_text": "20% off on orders of PKR 1,500 or more, valid Monday through Thursday.",
            "active": True,
        },
        {
            "id": "off-it-15",
            "merchant_id": "m-04",
            "title": "Accessories & Audio 15% Off",
            "discount_percent": 15,
            "min_spend_pkr": 3000,
            "valid_days": [],
            "start_date": "2026-11-01",
            "end_date": "2026-12-31",
            "excluded_categories": ["Flagship Phones"],
            "excluded_product_ids": ["p-09"],
            "terms_text": "15% off on audio and accessories. Flagship smartphones (including Apex Pro Smartphone) are strictly excluded.",
            "active": True,
        },
    ]
    # Add 26 additional synthetic offers across all 10 merchants to total 30 offers
    merchant_ids = [f"m-{i:02d}" for i in range(1, 11)]
    for idx in range(5, 31):
        mid = merchant_ids[(idx - 1) % len(merchant_ids)]
        offers.append({
            "id": f"off-gen-{idx:02d}",
            "merchant_id": mid,
            "title": f"Seasonal Member Saver {10 + (idx % 3) * 5}% Off",
            "discount_percent": 10 + (idx % 3) * 5,
            "min_spend_pkr": 1500 + (idx % 4) * 500,
            "valid_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "start_date": "2026-11-01",
            "end_date": "2026-12-31",
            "excluded_categories": [],
            "excluded_product_ids": [],
            "terms_text": f"Save {10 + (idx % 3) * 5}% on eligible items above minimum spend PKR {1500 + (idx % 4) * 500}.",
            "active": True,
        })
    for o in offers:
        store.upsert_offer(o)

    # 5. Merchant Policies
    policies = [
        {
            "id": "pol-m01-disc",
            "merchant_id": "m-01",
            "policy_type": "discount",
            "title": "Khyber Flame Promotional Discount Policy",
            "clauses": [
                "Discounts apply strictly on the eligible days stated in the offer terms.",
                "Customers must present a valid dated receipt or POS transaction ID.",
                "If a valid weekday offer was missed at billing, a discount correction refund is issued within 3 business days.",
            ],
            "max_claim_days": 14,
        },
        {
            "id": "pol-m04-ref",
            "merchant_id": "m-04",
            "policy_type": "refund",
            "title": "Indus Tech Hub Return & Discount Policy",
            "clauses": [
                "Defective electronics may be replaced or refunded within 7 days with original packaging.",
                "Flagship smartphones are excluded from percentage coupon promotions unless explicitly listed.",
                "High-value claims above PKR 10,000 require serial verification and moderator sign-off.",
            ],
            "max_claim_days": 7,
        },
        {
            "id": "pol-m08-disc",
            "merchant_id": "m-08",
            "policy_type": "discount",
            "title": "Margalla Coffee Roasters Offer Guarantee",
            "clauses": [
                "If an active offer's conditions (day, minimum spend) are met and POS failed to apply it, a full discount difference refund is guaranteed.",
            ],
            "max_claim_days": 10,
        },
    ]
    for mid in merchant_ids:
        if mid not in {"m-01", "m-04", "m-08"}:
            policies.append({
                "id": f"pol-{mid}-std",
                "merchant_id": mid,
                "policy_type": "refund",
                "title": "Standard Merchant Fair Resolution Policy",
                "clauses": [
                    "Claims supported by dated receipts within 7 days are eligible for review.",
                    "Valid offer terms are honored as advertised at the time of purchase.",
                ],
                "max_claim_days": 7,
            })
    for pol in policies:
        store.upsert_policy(pol)

    # 6. Transactions (40 synthetic transactions)
    txns = [
        # Flagship Saturday transaction for Khyber Flame Kitchen (2026-12-19 was a Saturday!)
        {
            "id": "txn-flagship-sat",
            "user_id": "cust-01",
            "merchant_id": "m-01",
            "product_id": "p-01",
            "offer_id": "off-kf-30",
            "amount_pkr": 4000.0,
            "discount_applied_pkr": 0.0,
            "transaction_date": "2026-12-19",
            "day_of_week": "Saturday",
            "payment_method": "Card",
            "status": "completed",
            "receipt_number": "KFK-2026-8841",
        },
        # Valid Tuesday transaction for Margalla Coffee Roasters (2026-12-22 was Tuesday)
        {
            "id": "txn-valid-tue",
            "user_id": "cust-04",
            "merchant_id": "m-08",
            "product_id": "p-18",
            "offer_id": "off-mr-20",
            "amount_pkr": 2200.0,
            "discount_applied_pkr": 0.0,
            "transaction_date": "2026-12-22",
            "day_of_week": "Tuesday",
            "payment_method": "Cash",
            "status": "completed",
            "receipt_number": "MCR-2026-3102",
        },
        # Excluded product transaction at Indus Tech Hub
        {
            "id": "txn-excl-phone",
            "user_id": "cust-05",
            "merchant_id": "m-04",
            "product_id": "p-09",
            "offer_id": "off-it-15",
            "amount_pkr": 85000.0,
            "discount_applied_pkr": 0.0,
            "transaction_date": "2026-12-21",
            "day_of_week": "Monday",
            "payment_method": "Card",
            "status": "completed",
            "receipt_number": "ITH-2026-9910",
        },
        # Expired offer transaction
        {
            "id": "txn-exp-offer",
            "user_id": "cust-06",
            "merchant_id": "m-01",
            "product_id": "p-02",
            "offer_id": "off-kf-15-exp",
            "amount_pkr": 2800.0,
            "discount_applied_pkr": 0.0,
            "transaction_date": "2026-12-10",
            "day_of_week": "Thursday",
            "payment_method": "Card",
            "status": "completed",
            "receipt_number": "KFK-2026-7720",
        },
    ]
    for i in range(5, 41):
        mid = merchant_ids[(i - 1) % len(merchant_ids)]
        txns.append({
            "id": f"txn-gen-{i:02d}",
            "user_id": f"cust-{((i - 1) % 15) + 1:02d}",
            "merchant_id": mid,
            "product_id": f"p-{((i - 1) % 25) + 1:02d}",
            "offer_id": None,
            "amount_pkr": float(1500 + (i * 250) % 8000),
            "discount_applied_pkr": 0.0,
            "transaction_date": f"2026-12-{(i % 20) + 1:02d}",
            "day_of_week": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][i % 7],
            "payment_method": "Card" if i % 2 == 0 else "Cash",
            "status": "completed",
            "receipt_number": f"REC-2026-{1000 + i}",
        })
    for t in txns:
        store.upsert_transaction(t)

    # 7. Reviews (30 synthetic reviews)
    for i in range(1, 31):
        mid = merchant_ids[(i - 1) % len(merchant_ids)]
        # Keep m-10 with only 1 review so it demonstrates "Insufficient Data" indicator
        if mid == "m-10" and i > 10:
            mid = "m-01"
        state = ReviewState.EVIDENCE_VERIFIED.value if i % 4 != 0 else ReviewState.UNVERIFIED.value
        rating = 5 if mid in {"m-08", "m-04"} else (4 if i % 3 != 0 else 3)
        store.create_review({
            "id": f"rev-{i:02d}",
            "merchant_id": mid,
            "user_id": f"cust-{((i - 1) % 15) + 1:02d}",
            "product_id": None,
            "transaction_id": f"txn-gen-{i:02d}" if state == ReviewState.EVIDENCE_VERIFIED.value else None,
            "overall_rating": rating,
            "quality_rating": rating,
            "comment": f"Synthetic demo review #{i} evaluating service quality and offer clarity.",
            "state": state,
            "created_at": now,
        })

    # 8. Historical Complaints (20 historical cases for pattern intelligence & trust scores)
    hist_cats = [
        "Advertised discount not applied",
        "Advertised discount not applied",
        "Incorrect billing",
        "Product quality issue",
        "Refund dispute",
    ]
    for i in range(1, 21):
        mid = merchant_ids[(i - 1) % 9]  # leave m-10 clean for insufficient data
        cat = hist_cats[i % len(hist_cats)]
        status = ComplaintStatus.RESOLVED.value if i % 4 != 0 else ComplaintStatus.REJECTED.value
        store.create_complaint({
            "id": f"hist-{i:02d}",
            "case_number": f"TB-HIST-{i:03d}",
            "user_id": f"cust-{((i - 1) % 15) + 1:02d}",
            "merchant_id": mid,
            "product_id": None,
            "offer_id": None,
            "transaction_id": f"txn-gen-{i:02d}",
            "category": cat,
            "description": f"Historical synthetic dispute #{i}: {cat}.",
            "purchase_date": f"2026-12-{(i % 18) + 1:02d}",
            "amount_pkr": float(2000 + i * 300),
            "requested_resolution": "Discount correction" if "discount" in cat.lower() else "Partial refund",
            "status": status,
            "is_high_value": False,
            "is_historical": True,
            "current_investigation_id": None,
            "created_at": now,
            "updated_at": now,
        })
        store.add_merchant_response({
            "id": f"mresp-hist-{i:02d}",
            "complaint_id": f"hist-{i:02d}",
            "merchant_user_id": "merch-user-01",
            "response_text": "Merchant acknowledged and provided POS record for historical resolution.",
            "claim_responses": [],
            "proposed_resolution": "Resolved per policy",
            "evidence_id": None,
            "created_at": now,
        })

    # 9. Active Disputes (5 active cases, starting with the Mandatory Flagship Scenario)
    shared_receipt_hash = hashlib.sha256(b"SYNTHETIC_DUPLICATE_RECEIPT_KFK_9901").hexdigest()

    active_cases = [
        {
            "id": "case-flagship-30",
            "case_number": "TB-2026-001",
            "user_id": "cust-01",
            "merchant_id": "m-01",
            "product_id": "p-01",
            "offer_id": "off-kf-30",
            "transaction_id": None,  # Merchant submits txn-flagship-sat as counter-evidence!
            "category": "Advertised discount not applied",
            "description": (
                "I ordered the Family Peshawari Platter at Khyber Flame Kitchen for PKR 4,000. "
                "The 'Weekday Feast 30% Off' offer (min spend PKR 2,000) was advertised, so I expected a PKR 1,200 discount, "
                "but the cashier charged the full PKR 4,000. My paper receipt photo has a smudged/unclear date."
            ),
            "purchase_date": "unclear",
            "amount_pkr": 4000.0,
            "requested_resolution": "Discount correction of PKR 1,200",
            "status": ComplaintStatus.SUBMITTED.value,
            "is_high_value": False,
            "is_historical": False,
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": "case-valid-discount",
            "case_number": "TB-2026-002",
            "user_id": "cust-04",
            "merchant_id": "m-08",
            "product_id": "p-18",
            "offer_id": "off-mr-20",
            "transaction_id": "txn-valid-tue",
            "category": "Advertised discount not applied",
            "description": (
                "Visited Margalla Coffee Roasters on Tuesday 2026-12-22 and spent PKR 2,200 on Pour-Over & Pastry. "
                "The Midweek Coffee 20% Off offer (min spend PKR 1,500, Mon-Thu) was not applied at checkout."
            ),
            "purchase_date": "2026-12-22",
            "amount_pkr": 2200.0,
            "requested_resolution": "Discount correction of PKR 440",
            "status": ComplaintStatus.SUBMITTED.value,
            "is_high_value": False,
            "is_historical": False,
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": "case-excluded-product",
            "case_number": "TB-2026-003",
            "user_id": "cust-05",
            "merchant_id": "m-04",
            "product_id": "p-09",
            "offer_id": "off-it-15",
            "transaction_id": "txn-excl-phone",
            "category": "Misleading offer",
            "description": (
                "Bought Apex Pro Smartphone 256GB for PKR 85,000 on Monday 2026-12-21 using the 15% off promo, "
                "but Indus Tech Hub refused the discount."
            ),
            "purchase_date": "2026-12-21",
            "amount_pkr": 85000.0,
            "requested_resolution": "Discount correction of PKR 12,750",
            "status": ComplaintStatus.SUBMITTED.value,
            "is_high_value": True,
            "is_historical": False,
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": "case-expired-offer",
            "case_number": "TB-2026-004",
            "user_id": "cust-06",
            "merchant_id": "m-01",
            "product_id": "p-02",
            "offer_id": "off-kf-15-exp",
            "transaction_id": "txn-exp-offer",
            "category": "Advertised discount not applied",
            "description": "Requested 15% Autumn Lunch discount on my PKR 2,800 meal on 2026-12-10.",
            "purchase_date": "2026-12-10",
            "amount_pkr": 2800.0,
            "requested_resolution": "Discount correction of PKR 420",
            "status": ComplaintStatus.SUBMITTED.value,
            "is_high_value": False,
            "is_historical": False,
            "created_at": now,
            "updated_at": now,
        },
        {
            "id": "case-honest-family",
            "case_number": "TB-2026-005",
            "user_id": "cust-02",
            "merchant_id": "m-08",
            "product_id": "p-19",
            "offer_id": "off-mr-20",
            "transaction_id": None,
            "category": "Incorrect billing",
            "description": "Charged twice for Roasted Arabica Beans (PKR 2,800). Note: my sister Sana (cust-03) shares our family phone number.",
            "purchase_date": "2026-12-23",
            "amount_pkr": 2800.0,
            "requested_resolution": "Refund of duplicate charge PKR 2,800",
            "status": ComplaintStatus.SUBMITTED.value,
            "is_high_value": False,
            "is_historical": False,
            "created_at": now,
            "updated_at": now,
        },
    ]
    for c in active_cases:
        store.create_complaint(c)

    # Seed initial evidence for active cases
    seed_evidence = [
        {
            "id": "ev-flagship-01",
            "complaint_id": "case-flagship-30",
            "uploaded_by_user_id": "cust-01",
            "uploaded_by_role": "customer",
            "evidence_type": "receipt_image",
            "filename": "khyber_flame_receipt_smudged.txt",
            "file_path": None,
            "mime_type": "text/plain",
            "file_hash": hashlib.sha256(b"flagship-smudged-receipt").hexdigest(),
            "extracted_summary": "Receipt from Khyber Flame Kitchen: Family Peshawari Platter, Total PKR 4,000, Discount PKR 0. Transaction date is smudged/unclear.",
            "extracted_data": {
                "merchant_name": "Khyber Flame Kitchen",
                "total_amount_pkr": 4000,
                "discount_applied_pkr": 0,
                "transaction_date": "unclear",
                "date_clarity": "unclear",
            },
            "created_at": now,
        },
        {
            "id": "ev-valid-01",
            "complaint_id": "case-valid-discount",
            "uploaded_by_user_id": "cust-04",
            "uploaded_by_role": "customer",
            "evidence_type": "receipt_image",
            "filename": "margalla_receipt_tue.txt",
            "file_path": None,
            "mime_type": "text/plain",
            "file_hash": hashlib.sha256(b"valid-tue-receipt").hexdigest(),
            "extracted_summary": "Receipt MCR-2026-3102 from Margalla Coffee Roasters dated 2026-12-22 (Tuesday), Total PKR 2,200, Discount PKR 0.",
            "extracted_data": {
                "merchant_name": "Margalla Coffee Roasters",
                "transaction_date": "2026-12-22",
                "date_clarity": "clear",
                "total_amount_pkr": 2200,
                "discount_applied_pkr": 0,
            },
            "created_at": now,
        },
        {
            "id": "ev-excl-01",
            "complaint_id": "case-excluded-product",
            "uploaded_by_user_id": "cust-05",
            "uploaded_by_role": "customer",
            "evidence_type": "receipt_image",
            "filename": "industech_invoice_9910.txt",
            "file_path": None,
            "mime_type": "text/plain",
            "file_hash": shared_receipt_hash,
            "extracted_summary": "Invoice ITH-2026-9910: Apex Pro Smartphone 256GB (p-09), PKR 85,000, Date 2026-12-21.",
            "extracted_data": {
                "merchant_name": "Indus Tech Hub",
                "product_id": "p-09",
                "transaction_date": "2026-12-21",
                "date_clarity": "clear",
                "total_amount_pkr": 85000,
            },
            "created_at": now,
        },
    ]
    for ev in seed_evidence:
        store.add_evidence(ev)

    # Calculate initial Trust Scores for all 10 merchants
    for m in merchants:
        compute_merchant_trust_score(store, m["id"])

from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any, Optional

from app.db.interface import StorageBackend


class SQLiteStorage(StorageBackend):
    """Thread-safe SQLite implementation of StorageBackend."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON;")
        self._conn.execute("PRAGMA journal_mode = WAL;")
        self._conn.execute("PRAGMA synchronous = NORMAL;")

    def _connect(self) -> sqlite3.Connection:
        return self._conn

    def _decode_row(self, row: Optional[sqlite3.Row], json_fields: tuple[str, ...] = ()) -> Optional[dict[str, Any]]:
        if row is None:
            return None
        d = dict(row)
        for field in json_fields:
            if field in d and isinstance(d[field], str):
                try:
                    d[field] = json.loads(d[field])
                except json.JSONDecodeError:
                    pass
        return d

    def init_schema(self) -> None:
        with self._lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    role TEXT NOT NULL,
                    merchant_id TEXT,
                    household_group TEXT,
                    phone_hash TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS merchants (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    location TEXT NOT NULL,
                    description TEXT NOT NULL,
                    verified INTEGER NOT NULL DEFAULT 1,
                    trust_score REAL NOT NULL DEFAULT 50.0,
                    avg_rating REAL NOT NULL DEFAULT 0.0,
                    verified_review_count INTEGER NOT NULL DEFAULT 0,
                    resolution_rate REAL NOT NULL DEFAULT 0.0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS products (
                    id TEXT PRIMARY KEY,
                    merchant_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price_pkr REAL NOT NULL,
                    excluded_from_discounts INTEGER NOT NULL DEFAULT 0,
                    description TEXT NOT NULL,
                    FOREIGN KEY (merchant_id) REFERENCES merchants(id)
                );

                CREATE TABLE IF NOT EXISTS offers (
                    id TEXT PRIMARY KEY,
                    merchant_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    discount_percent REAL NOT NULL,
                    min_spend_pkr REAL NOT NULL DEFAULT 0.0,
                    valid_days_json TEXT NOT NULL DEFAULT '[]',
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    excluded_categories_json TEXT NOT NULL DEFAULT '[]',
                    excluded_product_ids_json TEXT NOT NULL DEFAULT '[]',
                    terms_text TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (merchant_id) REFERENCES merchants(id)
                );

                CREATE TABLE IF NOT EXISTS merchant_policies (
                    id TEXT PRIMARY KEY,
                    merchant_id TEXT NOT NULL,
                    policy_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    clauses_json TEXT NOT NULL DEFAULT '[]',
                    max_claim_days INTEGER NOT NULL DEFAULT 7,
                    FOREIGN KEY (merchant_id) REFERENCES merchants(id)
                );

                CREATE TABLE IF NOT EXISTS transactions (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    merchant_id TEXT NOT NULL,
                    product_id TEXT,
                    offer_id TEXT,
                    amount_pkr REAL NOT NULL,
                    discount_applied_pkr REAL NOT NULL DEFAULT 0.0,
                    transaction_date TEXT NOT NULL,
                    day_of_week TEXT NOT NULL,
                    payment_method TEXT NOT NULL,
                    status TEXT NOT NULL,
                    receipt_number TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS reviews (
                    id TEXT PRIMARY KEY,
                    merchant_id TEXT NOT NULL,
                    user_id TEXT NOT NULL,
                    product_id TEXT,
                    transaction_id TEXT,
                    overall_rating INTEGER NOT NULL,
                    quality_rating INTEGER NOT NULL,
                    comment TEXT NOT NULL,
                    state TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS complaints (
                    id TEXT PRIMARY KEY,
                    case_number TEXT NOT NULL UNIQUE,
                    user_id TEXT NOT NULL,
                    merchant_id TEXT NOT NULL,
                    product_id TEXT,
                    offer_id TEXT,
                    transaction_id TEXT,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    purchase_date TEXT,
                    amount_pkr REAL NOT NULL,
                    requested_resolution TEXT NOT NULL,
                    status TEXT NOT NULL,
                    is_high_value INTEGER NOT NULL DEFAULT 0,
                    is_historical INTEGER NOT NULL DEFAULT 0,
                    current_investigation_id TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS complaint_claims (
                    id TEXT PRIMARY KEY,
                    complaint_id TEXT NOT NULL,
                    claim_text TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'unverified'
                );

                CREATE TABLE IF NOT EXISTS evidence (
                    id TEXT PRIMARY KEY,
                    complaint_id TEXT NOT NULL,
                    uploaded_by_user_id TEXT NOT NULL,
                    uploaded_by_role TEXT NOT NULL,
                    evidence_type TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    file_path TEXT,
                    mime_type TEXT,
                    file_hash TEXT,
                    extracted_summary TEXT,
                    extracted_data_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS merchant_responses (
                    id TEXT PRIMARY KEY,
                    complaint_id TEXT NOT NULL,
                    merchant_user_id TEXT NOT NULL,
                    response_text TEXT NOT NULL,
                    claim_responses_json TEXT NOT NULL DEFAULT '[]',
                    proposed_resolution TEXT NOT NULL,
                    evidence_id TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS investigation_runs (
                    id TEXT PRIMARY KEY,
                    complaint_id TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    trigger_reason TEXT NOT NULL,
                    status TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    error_message TEXT
                );

                CREATE TABLE IF NOT EXISTS tool_execution_logs (
                    id TEXT PRIMARY KEY,
                    investigation_run_id TEXT NOT NULL,
                    step_number INTEGER NOT NULL,
                    tool_name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    evidence_source TEXT NOT NULL,
                    input_summary TEXT NOT NULL,
                    result_summary TEXT NOT NULL,
                    duration_ms INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS recommendations (
                    id TEXT PRIMARY KEY,
                    investigation_run_id TEXT NOT NULL,
                    complaint_id TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    complaint_summary TEXT NOT NULL,
                    customer_claims_json TEXT NOT NULL DEFAULT '[]',
                    merchant_claims_json TEXT NOT NULL DEFAULT '[]',
                    evidence_references_json TEXT NOT NULL DEFAULT '[]',
                    verified_facts_json TEXT NOT NULL DEFAULT '[]',
                    contradictions_json TEXT NOT NULL DEFAULT '[]',
                    missing_information_json TEXT NOT NULL DEFAULT '[]',
                    applicable_policy_references_json TEXT NOT NULL DEFAULT '[]',
                    resolution_options_json TEXT NOT NULL DEFAULT '[]',
                    recommended_resolution TEXT NOT NULL,
                    recommended_amount_pkr REAL NOT NULL DEFAULT 0.0,
                    confidence_level TEXT NOT NULL,
                    confidence_explanation TEXT NOT NULL,
                    escalation_required INTEGER NOT NULL DEFAULT 0,
                    human_approval_required INTEGER NOT NULL DEFAULT 1,
                    changes_from_previous_json TEXT NOT NULL DEFAULT '[]',
                    unchanged_findings_json TEXT NOT NULL DEFAULT '[]',
                    reason_for_change TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS moderator_decisions (
                    id TEXT PRIMARY KEY,
                    complaint_id TEXT NOT NULL,
                    recommendation_id TEXT,
                    moderator_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    final_resolution TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS trust_score_records (
                    merchant_id TEXT PRIMARY KEY,
                    overall_score REAL NOT NULL,
                    rating_component REAL NOT NULL,
                    resolution_component REAL NOT NULL,
                    offer_compliance_component REAL NOT NULL,
                    response_perf_component REAL NOT NULL,
                    repeat_issue_component REAL NOT NULL,
                    insufficient_data INTEGER NOT NULL DEFAULT 0,
                    verified_review_count INTEGER NOT NULL DEFAULT 0,
                    finalized_complaint_count INTEGER NOT NULL DEFAULT 0,
                    explanation_json TEXT NOT NULL DEFAULT '{}',
                    limitations_json TEXT NOT NULL DEFAULT '[]',
                    calculated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_logs (
                    id TEXT PRIMARY KEY,
                    entity_type TEXT NOT NULL,
                    entity_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    actor_role TEXT NOT NULL,
                    old_value TEXT,
                    new_value TEXT,
                    details TEXT,
                    created_at TEXT NOT NULL
                );
                """
            )

    def reset_all(self) -> None:
        with self._lock, self._connect() as conn:
            tables = [
                "audit_logs", "trust_score_records", "moderator_decisions",
                "recommendations", "tool_execution_logs", "investigation_runs",
                "merchant_responses", "evidence", "complaint_claims", "complaints",
                "reviews", "transactions", "merchant_policies", "offers",
                "products", "merchants", "users"
            ]
            for t in tables:
                conn.execute(f"DELETE FROM {t};")

    def is_seeded(self) -> bool:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) as cnt FROM merchants;").fetchone()
            return bool(row and row["cnt"] > 0)

    def list_users(self, role: Optional[str] = None) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            if role:
                rows = conn.execute("SELECT * FROM users WHERE role = ? ORDER BY name;", (role,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM users ORDER BY role, name;").fetchall()
            return [dict(r) for r in rows]

    def get_user(self, user_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?;", (user_id,)).fetchone()
            return dict(row) if row else None

    def upsert_user(self, user: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO users (id, name, email, role, merchant_id, household_group, phone_hash, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    user["id"], user["name"], user["email"], user["role"],
                    user.get("merchant_id"), user.get("household_group"),
                    user.get("phone_hash"), user["created_at"],
                ),
            )

    def list_merchants(
        self,
        category: Optional[str] = None,
        location: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM merchants WHERE 1=1"
        params: list[Any] = []
        if category:
            query += " AND LOWER(category) = LOWER(?)"
            params.append(category)
        if location:
            query += " AND LOWER(location) LIKE LOWER(?)"
            params.append(f"%{location}%")
        if search:
            query += " AND (LOWER(name) LIKE LOWER(?) OR LOWER(description) LIKE LOWER(?) OR LOWER(category) LIKE LOWER(?))"
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
        query += " ORDER BY trust_score DESC, name ASC;"
        with self._lock, self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def get_merchant(self, merchant_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM merchants WHERE id = ?;", (merchant_id,)).fetchone()
            return dict(row) if row else None

    def upsert_merchant(self, merchant: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO merchants
                   (id, name, category, location, description, verified, trust_score, avg_rating, verified_review_count, resolution_rate, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    merchant["id"], merchant["name"], merchant["category"], merchant["location"],
                    merchant["description"], int(merchant.get("verified", True)),
                    merchant.get("trust_score", 50.0), merchant.get("avg_rating", 0.0),
                    merchant.get("verified_review_count", 0), merchant.get("resolution_rate", 0.0),
                    merchant["created_at"],
                ),
            )

    def list_products(self, merchant_id: Optional[str] = None) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            if merchant_id:
                rows = conn.execute("SELECT * FROM products WHERE merchant_id = ? ORDER BY name;", (merchant_id,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM products ORDER BY name;").fetchall()
            return [dict(r) for r in rows]

    def get_product(self, product_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM products WHERE id = ?;", (product_id,)).fetchone()
            return dict(row) if row else None

    def upsert_product(self, product: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO products (id, merchant_id, name, category, price_pkr, excluded_from_discounts, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?);""",
                (
                    product["id"], product["merchant_id"], product["name"], product["category"],
                    product["price_pkr"], int(product.get("excluded_from_discounts", False)),
                    product["description"],
                ),
            )

    def list_offers(self, merchant_id: Optional[str] = None) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            if merchant_id:
                rows = conn.execute("SELECT * FROM offers WHERE merchant_id = ? ORDER BY title;", (merchant_id,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM offers ORDER BY title;").fetchall()
            return [
                self._decode_row(r, ("valid_days_json", "excluded_categories_json", "excluded_product_ids_json"))
                for r in rows
            ]  # type: ignore

    def get_offer(self, offer_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM offers WHERE id = ?;", (offer_id,)).fetchone()
            return self._decode_row(row, ("valid_days_json", "excluded_categories_json", "excluded_product_ids_json"))

    def upsert_offer(self, offer: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO offers
                   (id, merchant_id, title, discount_percent, min_spend_pkr, valid_days_json, start_date, end_date,
                    excluded_categories_json, excluded_product_ids_json, terms_text, active)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    offer["id"], offer["merchant_id"], offer["title"], offer["discount_percent"],
                    offer.get("min_spend_pkr", 0.0), json.dumps(offer.get("valid_days", [])),
                    offer["start_date"], offer["end_date"],
                    json.dumps(offer.get("excluded_categories", [])),
                    json.dumps(offer.get("excluded_product_ids", [])),
                    offer["terms_text"], int(offer.get("active", True)),
                ),
            )

    def list_policies(self, merchant_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute("SELECT * FROM merchant_policies WHERE merchant_id = ?;", (merchant_id,)).fetchall()
            return [self._decode_row(r, ("clauses_json",)) for r in rows]  # type: ignore

    def upsert_policy(self, policy: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO merchant_policies (id, merchant_id, policy_type, title, clauses_json, max_claim_days)
                   VALUES (?, ?, ?, ?, ?, ?);""",
                (
                    policy["id"], policy["merchant_id"], policy["policy_type"],
                    policy["title"], json.dumps(policy.get("clauses", [])), policy.get("max_claim_days", 7),
                ),
            )

    def list_transactions(
        self, merchant_id: Optional[str] = None, user_id: Optional[str] = None
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM transactions WHERE 1=1"
        params: list[Any] = []
        if merchant_id:
            query += " AND merchant_id = ?"
            params.append(merchant_id)
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        query += " ORDER BY transaction_date DESC;"
        with self._lock, self._connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def get_transaction(self, transaction_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM transactions WHERE id = ?;", (transaction_id,)).fetchone()
            return dict(row) if row else None

    def upsert_transaction(self, txn: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO transactions
                   (id, user_id, merchant_id, product_id, offer_id, amount_pkr, discount_applied_pkr,
                    transaction_date, day_of_week, payment_method, status, receipt_number)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    txn["id"], txn["user_id"], txn["merchant_id"], txn.get("product_id"), txn.get("offer_id"),
                    txn["amount_pkr"], txn.get("discount_applied_pkr", 0.0), txn["transaction_date"],
                    txn["day_of_week"], txn["payment_method"], txn["status"], txn["receipt_number"],
                ),
            )

    def list_reviews(
        self, merchant_id: Optional[str] = None, user_id: Optional[str] = None
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM reviews WHERE 1=1"
        params: list[Any] = []
        if merchant_id:
            query += " AND merchant_id = ?"
            params.append(merchant_id)
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        query += " ORDER BY created_at DESC;"
        with self._lock, self._connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def create_review(self, review: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO reviews (id, merchant_id, user_id, product_id, transaction_id, overall_rating, quality_rating, comment, state, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    review["id"], review["merchant_id"], review["user_id"], review.get("product_id"),
                    review.get("transaction_id"), review["overall_rating"], review["quality_rating"],
                    review["comment"], review["state"], review["created_at"],
                ),
            )
        return review

    def list_complaints(
        self,
        merchant_id: Optional[str] = None,
        user_id: Optional[str] = None,
        status: Optional[str] = None,
        is_historical: Optional[bool] = None,
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM complaints WHERE 1=1"
        params: list[Any] = []
        if merchant_id:
            query += " AND merchant_id = ?"
            params.append(merchant_id)
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        if status:
            query += " AND status = ?"
            params.append(status)
        if is_historical is not None:
            query += " AND is_historical = ?"
            params.append(int(is_historical))
        query += " ORDER BY updated_at DESC;"
        with self._lock, self._connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def get_complaint(self, complaint_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM complaints WHERE id = ?;", (complaint_id,)).fetchone()
            return dict(row) if row else None

    def create_complaint(self, complaint: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO complaints
                   (id, case_number, user_id, merchant_id, product_id, offer_id, transaction_id, category,
                    description, purchase_date, amount_pkr, requested_resolution, status, is_high_value,
                    is_historical, current_investigation_id, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    complaint["id"], complaint["case_number"], complaint["user_id"], complaint["merchant_id"],
                    complaint.get("product_id"), complaint.get("offer_id"), complaint.get("transaction_id"),
                    complaint["category"], complaint["description"], complaint.get("purchase_date"),
                    complaint["amount_pkr"], complaint["requested_resolution"], complaint["status"],
                    int(complaint.get("is_high_value", False)), int(complaint.get("is_historical", False)),
                    complaint.get("current_investigation_id"), complaint["created_at"], complaint["updated_at"],
                ),
            )
        return complaint

    def update_complaint(self, complaint_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        if not updates:
            return self.get_complaint(complaint_id)
        allowed = {
            "status", "current_investigation_id", "updated_at", "transaction_id",
            "purchase_date", "is_high_value", "offer_id", "product_id",
        }
        filtered = {k: v for k, v in updates.items() if k in allowed}
        if not filtered:
            return self.get_complaint(complaint_id)
        set_clause = ", ".join(f"{k} = ?" for k in filtered.keys())
        values = list(filtered.values()) + [complaint_id]
        with self._lock, self._connect() as conn:
            conn.execute(f"UPDATE complaints SET {set_clause} WHERE id = ?;", values)
        return self.get_complaint(complaint_id)

    def list_claims(self, complaint_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute("SELECT * FROM complaint_claims WHERE complaint_id = ?;", (complaint_id,)).fetchall()
            return [dict(r) for r in rows]

    def add_claim(self, claim: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO complaint_claims (id, complaint_id, claim_text, status) VALUES (?, ?, ?, ?);",
                (claim["id"], claim["complaint_id"], claim["claim_text"], claim.get("status", "unverified")),
            )

    def list_evidence(self, complaint_id: Optional[str] = None) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            if complaint_id:
                rows = conn.execute(
                    "SELECT * FROM evidence WHERE complaint_id = ? ORDER BY created_at ASC;", (complaint_id,)
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM evidence ORDER BY created_at DESC;").fetchall()
            return [self._decode_row(r, ("extracted_data_json",)) for r in rows]  # type: ignore

    def find_evidence_by_hash(self, file_hash: str, exclude_complaint_id: Optional[str] = None) -> list[dict[str, Any]]:
        if not file_hash:
            return []
        with self._lock, self._connect() as conn:
            if exclude_complaint_id:
                rows = conn.execute(
                    "SELECT * FROM evidence WHERE file_hash = ? AND complaint_id != ?;",
                    (file_hash, exclude_complaint_id),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM evidence WHERE file_hash = ?;", (file_hash,)).fetchall()
            return [self._decode_row(r, ("extracted_data_json",)) for r in rows]  # type: ignore

    def add_evidence(self, evidence: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO evidence
                   (id, complaint_id, uploaded_by_user_id, uploaded_by_role, evidence_type, filename, file_path,
                    mime_type, file_hash, extracted_summary, extracted_data_json, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    evidence["id"], evidence["complaint_id"], evidence["uploaded_by_user_id"],
                    evidence["uploaded_by_role"], evidence["evidence_type"], evidence["filename"],
                    evidence.get("file_path"), evidence.get("mime_type"), evidence.get("file_hash"),
                    evidence.get("extracted_summary"), json.dumps(evidence.get("extracted_data", {})),
                    evidence["created_at"],
                ),
            )
        return evidence

    def update_evidence(self, evidence_id: str, updates: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            if "extracted_summary" in updates:
                conn.execute(
                    "UPDATE evidence SET extracted_summary = ? WHERE id = ?;",
                    (updates["extracted_summary"], evidence_id),
                )
            if "extracted_data" in updates:
                conn.execute(
                    "UPDATE evidence SET extracted_data_json = ? WHERE id = ?;",
                    (json.dumps(updates["extracted_data"]), evidence_id),
                )

    def list_merchant_responses(self, complaint_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM merchant_responses WHERE complaint_id = ? ORDER BY created_at ASC;", (complaint_id,)
            ).fetchall()
            return [self._decode_row(r, ("claim_responses_json",)) for r in rows]  # type: ignore

    def add_merchant_response(self, resp: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO merchant_responses
                   (id, complaint_id, merchant_user_id, response_text, claim_responses_json, proposed_resolution, evidence_id, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    resp["id"], resp["complaint_id"], resp["merchant_user_id"], resp["response_text"],
                    json.dumps(resp.get("claim_responses", [])), resp["proposed_resolution"],
                    resp.get("evidence_id"), resp["created_at"],
                ),
            )
        return resp

    def list_investigation_runs(self, complaint_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM investigation_runs WHERE complaint_id = ? ORDER BY version ASC;", (complaint_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def create_investigation_run(self, run: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO investigation_runs
                   (id, complaint_id, version, trigger_reason, status, started_at, completed_at, error_message)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    run["id"], run["complaint_id"], run["version"], run["trigger_reason"],
                    run["status"], run["started_at"], run.get("completed_at"), run.get("error_message"),
                ),
            )
        return run

    def update_investigation_run(self, run_id: str, updates: dict[str, Any]) -> None:
        allowed = {"status", "completed_at", "error_message"}
        filtered = {k: v for k, v in updates.items() if k in allowed}
        if not filtered:
            return
        set_clause = ", ".join(f"{k} = ?" for k in filtered.keys())
        values = list(filtered.values()) + [run_id]
        with self._lock, self._connect() as conn:
            conn.execute(f"UPDATE investigation_runs SET {set_clause} WHERE id = ?;", values)

    def list_tool_logs(self, investigation_run_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM tool_execution_logs WHERE investigation_run_id = ? ORDER BY step_number ASC;",
                (investigation_run_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def add_tool_log(self, log: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO tool_execution_logs
                   (id, investigation_run_id, step_number, tool_name, status, evidence_source,
                    input_summary, result_summary, duration_ms, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    log["id"], log["investigation_run_id"], log["step_number"], log["tool_name"],
                    log["status"], log["evidence_source"], log["input_summary"], log["result_summary"],
                    log.get("duration_ms", 0), log["created_at"],
                ),
            )
        return log

    def list_recommendations(self, complaint_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM recommendations WHERE complaint_id = ? ORDER BY version ASC;", (complaint_id,)
            ).fetchall()
            json_cols = (
                "customer_claims_json", "merchant_claims_json", "evidence_references_json",
                "verified_facts_json", "contradictions_json", "missing_information_json",
                "applicable_policy_references_json", "resolution_options_json",
                "changes_from_previous_json", "unchanged_findings_json",
            )
            return [self._decode_row(r, json_cols) for r in rows]  # type: ignore

    def get_recommendation(self, recommendation_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM recommendations WHERE id = ?;", (recommendation_id,)).fetchone()
            json_cols = (
                "customer_claims_json", "merchant_claims_json", "evidence_references_json",
                "verified_facts_json", "contradictions_json", "missing_information_json",
                "applicable_policy_references_json", "resolution_options_json",
                "changes_from_previous_json", "unchanged_findings_json",
            )
            return self._decode_row(row, json_cols)

    def add_recommendation(self, rec: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO recommendations
                   (id, investigation_run_id, complaint_id, version, complaint_summary,
                    customer_claims_json, merchant_claims_json, evidence_references_json,
                    verified_facts_json, contradictions_json, missing_information_json,
                    applicable_policy_references_json, resolution_options_json,
                    recommended_resolution, recommended_amount_pkr, confidence_level,
                    confidence_explanation, escalation_required, human_approval_required,
                    changes_from_previous_json, unchanged_findings_json, reason_for_change, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    rec["id"], rec["investigation_run_id"], rec["complaint_id"], rec["version"],
                    rec["complaint_summary"], json.dumps(rec.get("customer_claims", [])),
                    json.dumps(rec.get("merchant_claims", [])), json.dumps(rec.get("evidence_references", [])),
                    json.dumps(rec.get("verified_facts", [])), json.dumps(rec.get("contradictions", [])),
                    json.dumps(rec.get("missing_information", [])),
                    json.dumps(rec.get("applicable_policy_references", [])),
                    json.dumps(rec.get("resolution_options", [])), rec["recommended_resolution"],
                    rec.get("recommended_amount_pkr", 0.0), rec["confidence_level"],
                    rec["confidence_explanation"], int(rec.get("escalation_required", False)),
                    int(rec.get("human_approval_required", True)),
                    json.dumps(rec.get("changes_from_previous", [])),
                    json.dumps(rec.get("unchanged_findings", [])),
                    rec.get("reason_for_change", ""), rec["created_at"],
                ),
            )
        return rec

    def list_moderator_decisions(self, complaint_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM moderator_decisions WHERE complaint_id = ? ORDER BY created_at ASC;", (complaint_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def add_moderator_decision(self, decision: dict[str, Any]) -> dict[str, Any]:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO moderator_decisions
                   (id, complaint_id, recommendation_id, moderator_id, action, final_resolution, reason, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    decision["id"], decision["complaint_id"], decision.get("recommendation_id"),
                    decision["moderator_id"], decision["action"], decision["final_resolution"],
                    decision["reason"], decision["created_at"],
                ),
            )
        return decision

    def get_trust_score(self, merchant_id: str) -> Optional[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM trust_score_records WHERE merchant_id = ?;", (merchant_id,)).fetchone()
            return self._decode_row(row, ("explanation_json", "limitations_json"))

    def save_trust_score(self, record: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO trust_score_records
                   (merchant_id, overall_score, rating_component, resolution_component, offer_compliance_component,
                    response_perf_component, repeat_issue_component, insufficient_data, verified_review_count,
                    finalized_complaint_count, explanation_json, limitations_json, calculated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    record["merchant_id"], record["overall_score"], record["rating_component"],
                    record["resolution_component"], record["offer_compliance_component"],
                    record["response_perf_component"], record["repeat_issue_component"],
                    int(record.get("insufficient_data", False)), record.get("verified_review_count", 0),
                    record.get("finalized_complaint_count", 0), json.dumps(record.get("explanation", {})),
                    json.dumps(record.get("limitations", [])), record["calculated_at"],
                ),
            )

    def list_audit_logs(self, entity_id: Optional[str] = None, limit: int = 100) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            if entity_id:
                rows = conn.execute(
                    "SELECT * FROM audit_logs WHERE entity_id = ? ORDER BY created_at DESC LIMIT ?;",
                    (entity_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT ?;", (limit,)
                ).fetchall()
            return [dict(r) for r in rows]

    def add_audit_log(self, log: dict[str, Any]) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """INSERT INTO audit_logs
                   (id, entity_type, entity_id, action, actor_id, actor_role, old_value, new_value, details, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                (
                    log["id"], log["entity_type"], log["entity_id"], log["action"],
                    log["actor_id"], log["actor_role"], log.get("old_value"),
                    log.get("new_value"), log.get("details"), log["created_at"],
                ),
            )

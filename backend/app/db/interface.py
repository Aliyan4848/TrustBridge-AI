from abc import ABC, abstractmethod
from typing import Any, Optional


class StorageBackend(ABC):
    """Abstract storage interface so SQLite can be swapped for PostgreSQL/Firestore later."""

    @abstractmethod
    def init_schema(self) -> None: ...

    @abstractmethod
    def reset_all(self) -> None: ...

    @abstractmethod
    def is_seeded(self) -> bool: ...

    # Users
    @abstractmethod
    def list_users(self, role: Optional[str] = None) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_user(self, user_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def upsert_user(self, user: dict[str, Any]) -> None: ...

    # Merchants, Products, Offers, Policies
    @abstractmethod
    def list_merchants(
        self,
        category: Optional[str] = None,
        location: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_merchant(self, merchant_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def upsert_merchant(self, merchant: dict[str, Any]) -> None: ...

    @abstractmethod
    def list_products(self, merchant_id: Optional[str] = None) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_product(self, product_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def upsert_product(self, product: dict[str, Any]) -> None: ...

    @abstractmethod
    def list_offers(self, merchant_id: Optional[str] = None) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_offer(self, offer_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def upsert_offer(self, offer: dict[str, Any]) -> None: ...

    @abstractmethod
    def list_policies(self, merchant_id: str) -> list[dict[str, Any]]: ...

    @abstractmethod
    def upsert_policy(self, policy: dict[str, Any]) -> None: ...

    # Transactions
    @abstractmethod
    def list_transactions(
        self, merchant_id: Optional[str] = None, user_id: Optional[str] = None
    ) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_transaction(self, transaction_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def upsert_transaction(self, txn: dict[str, Any]) -> None: ...

    # Reviews
    @abstractmethod
    def list_reviews(
        self, merchant_id: Optional[str] = None, user_id: Optional[str] = None
    ) -> list[dict[str, Any]]: ...

    @abstractmethod
    def create_review(self, review: dict[str, Any]) -> dict[str, Any]: ...

    # Complaints & Claims
    @abstractmethod
    def list_complaints(
        self,
        merchant_id: Optional[str] = None,
        user_id: Optional[str] = None,
        status: Optional[str] = None,
        is_historical: Optional[bool] = None,
    ) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_complaint(self, complaint_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def create_complaint(self, complaint: dict[str, Any]) -> dict[str, Any]: ...

    @abstractmethod
    def update_complaint(self, complaint_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def list_claims(self, complaint_id: str) -> list[dict[str, Any]]: ...

    @abstractmethod
    def add_claim(self, claim: dict[str, Any]) -> None: ...

    # Evidence
    @abstractmethod
    def list_evidence(self, complaint_id: Optional[str] = None) -> list[dict[str, Any]]: ...

    @abstractmethod
    def find_evidence_by_hash(self, file_hash: str, exclude_complaint_id: Optional[str] = None) -> list[dict[str, Any]]: ...

    @abstractmethod
    def add_evidence(self, evidence: dict[str, Any]) -> dict[str, Any]: ...

    @abstractmethod
    def update_evidence(self, evidence_id: str, updates: dict[str, Any]) -> None: ...

    # Merchant Responses
    @abstractmethod
    def list_merchant_responses(self, complaint_id: str) -> list[dict[str, Any]]: ...

    @abstractmethod
    def add_merchant_response(self, resp: dict[str, Any]) -> dict[str, Any]: ...

    # Investigations, Tool Logs, Recommendations, Moderator Decisions
    @abstractmethod
    def list_investigation_runs(self, complaint_id: str) -> list[dict[str, Any]]: ...

    @abstractmethod
    def create_investigation_run(self, run: dict[str, Any]) -> dict[str, Any]: ...

    @abstractmethod
    def update_investigation_run(self, run_id: str, updates: dict[str, Any]) -> None: ...

    @abstractmethod
    def list_tool_logs(self, investigation_run_id: str) -> list[dict[str, Any]]: ...

    @abstractmethod
    def add_tool_log(self, log: dict[str, Any]) -> dict[str, Any]: ...

    @abstractmethod
    def list_recommendations(self, complaint_id: str) -> list[dict[str, Any]]: ...

    @abstractmethod
    def get_recommendation(self, recommendation_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def add_recommendation(self, rec: dict[str, Any]) -> dict[str, Any]: ...

    @abstractmethod
    def list_moderator_decisions(self, complaint_id: str) -> list[dict[str, Any]]: ...

    @abstractmethod
    def add_moderator_decision(self, decision: dict[str, Any]) -> dict[str, Any]: ...

    # Trust Score & Audit Logs
    @abstractmethod
    def get_trust_score(self, merchant_id: str) -> Optional[dict[str, Any]]: ...

    @abstractmethod
    def save_trust_score(self, record: dict[str, Any]) -> None: ...

    @abstractmethod
    def list_audit_logs(self, entity_id: Optional[str] = None, limit: int = 100) -> list[dict[str, Any]]: ...

    @abstractmethod
    def add_audit_log(self, log: dict[str, Any]) -> None: ...

from __future__ import annotations

from fastapi import Depends, Header, HTTPException, status
from typing import Any

from app.db.interface import StorageBackend
from app.models.schemas import UserRole


def get_storage() -> StorageBackend:
    from app.main import storage
    return storage


def get_current_user(
    x_demo_user_id: str | None = Header(default=None, alias="X-Demo-User-Id"),
    store: StorageBackend = Depends(get_storage),
) -> dict[str, Any]:
    """
    Demo-mode role switcher authentication.
    Clearly labeled as demonstration authentication; server-side role checks are strictly enforced.
    """
    user_id = x_demo_user_id or "cust-01"
    user = store.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid demo user ID: {user_id}",
        )
    return user


def require_roles(*allowed_roles: UserRole):
    def _dependency(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        if user["role"] not in {r.value for r in allowed_roles}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user['role']}' is not authorized for this action. Required: {[r.value for r in allowed_roles]}",
            )
        return user

    return _dependency

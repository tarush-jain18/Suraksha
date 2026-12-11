"""Operator authentication for endpoints that change state or contact authorities.

Requests must send ``X-Admin-Key`` equal to the ``SURAKSHA_ADMIN_KEY``
environment variable. When the variable is unset the protected endpoints are
disabled (503) rather than left open.
"""

import hmac
import os
from typing import Optional

from fastapi import Header, HTTPException


def require_admin_key(x_admin_key: Optional[str] = Header(default=None)) -> None:
    expected = os.getenv("SURAKSHA_ADMIN_KEY", "")
    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Operator actions are disabled: SURAKSHA_ADMIN_KEY is not configured",
        )
    if not x_admin_key or not hmac.compare_digest(x_admin_key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Missing or invalid X-Admin-Key")

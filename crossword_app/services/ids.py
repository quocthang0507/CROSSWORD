from __future__ import annotations

import uuid


def new_id(prefix: str) -> str:
    """Generate a new stable-ish id string for entities."""
    return f"{prefix}-{uuid.uuid4().hex}" 

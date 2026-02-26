"""
Subject Pydantic schemas.
Strictly aligned with PRD, api.md, database.md.
Schema frozen — no deviations allowed.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class SubjectCreateRequest(BaseModel):
    """
    Subject creation request.
    name required, non-empty string.
    """

    name: str = Field(..., min_length=1)

    model_config = {"extra": "forbid"}


class SubjectResponse(BaseModel):
    """
    Subject creation response.
    subject_id generated server-side. No additional fields.
    """

    subject_id: UUID
    name: str
    created_at: datetime

    model_config = {"extra": "forbid"}

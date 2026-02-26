"""
Citation, ChatRequest, and ChatResponse Pydantic schemas.
Strictly aligned with PRD, api.md, and api.rules.md.
Schema frozen — no deviations allowed.
"""

from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class Confidence(str, Enum):
    """Confidence enum — LOCKED. Only High | Medium | Low allowed."""

    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class Citation(BaseModel):
    """
    Citation schema — LOCKED.
    All fields required. No additional fields allowed.
    """

    file_name: str
    chunk_id: str
    snippet: str

    model_config = {"extra": "forbid"}


class ChatRequest(BaseModel):
    """
    ChatRequest schema — LOCKED.
    Both fields required. subject_id mandatory.
    """

    subject_id: UUID
    question: str = Field(..., min_length=1)

    model_config = {"extra": "forbid"}


class ChatResponse(BaseModel):
    """
    ChatResponse schema — LOCKED.
    citations required (empty array only on refusal).
    confidence always required.
    """

    answer: str
    citations: list[Citation]
    confidence: Confidence

    model_config = {"extra": "forbid"}

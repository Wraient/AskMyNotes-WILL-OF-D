"""
StudyMode Pydantic schemas.
Strictly aligned with PRD, api.md, and api.rules.md.
Schema frozen — no deviations allowed.
"""

from uuid import UUID

from pydantic import BaseModel

from app.schemas.chat import Citation


class MCQ(BaseModel):
    """
    MCQ schema — LOCKED.
    Each MCQ must include question, 4 options, correct_answer,
    explanation, and citation (same Citation schema).
    """

    question: str
    options: list[str] = []  # Exactly 4 options
    correct_answer: str
    explanation: str
    citation: Citation

    model_config = {"extra": "forbid"}


class ShortAnswer(BaseModel):
    """
    ShortAnswer schema — LOCKED.
    Each short answer must include question, answer, and citation.
    """

    question: str
    answer: str
    citation: Citation

    model_config = {"extra": "forbid"}


class StudyModeRequest(BaseModel):
    """
    StudyMode request — subject_id required.
    """

    subject_id: UUID

    model_config = {"extra": "forbid"}


class StudyModeResponse(BaseModel):
    """
    StudyMode response — LOCKED SHAPE.
    Exactly 5 mcqs. Exactly 3 short_answers.
    No wrapper objects. No additional fields.
    """

    mcqs: list[MCQ]
    short_answers: list[ShortAnswer]

    model_config = {"extra": "forbid"}

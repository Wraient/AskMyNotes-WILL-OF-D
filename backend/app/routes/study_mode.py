"""
POST /study-mode — stub endpoint with mock response.
Phase 1: No LLM calls. Returns mocked structured response matching PRD schema.
"""

from fastapi import APIRouter, HTTPException

from app.constants import REFUSAL_TEMPLATE
from app.routes.subjects import get_subject_by_id
from app.schemas.chat import Citation, Confidence
from app.schemas.study_mode import (
    MCQ,
    ShortAnswer,
    StudyModeRequest,
    StudyModeResponse,
)

router = APIRouter()


@router.post("/study-mode", response_model=StudyModeResponse)
def study_mode(request: StudyModeRequest) -> StudyModeResponse:
    """
    Subject-scoped revision question generation (stub).

    Phase 1 behavior:
    - Validates subject_id exists in in-memory store.
    - Returns mocked StudyModeResponse with 5 MCQs and 3 short answers.
    - No embedding, no retrieval, no LLM call.
    """
    # Validate subject_id exists
    subject = get_subject_by_id(request.subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="subject_id not found")

    # --- Mock citation reused across all items ---
    mock_citation = Citation(
        file_name="mock_document.pdf",
        chunk_id="mock-chunk-001",
        snippet="This is a sample snippet from your notes.",
    )

    # --- Exactly 5 MCQs ---
    mock_mcqs = [
        MCQ(
            question=f"Sample MCQ question {i + 1} for {subject.name}?",
            options=["Option A", "Option B", "Option C", "Option D"],
            correct_answer="Option A",
            explanation=f"Explanation for MCQ {i + 1} based on your notes.",
            citation=mock_citation,
        )
        for i in range(5)
    ]

    # --- Exactly 3 short answers ---
    mock_short_answers = [
        ShortAnswer(
            question=f"Sample short-answer question {i + 1} for {subject.name}?",
            answer=f"Sample answer {i + 1} derived from your notes.",
            citation=mock_citation,
        )
        for i in range(3)
    ]

    return StudyModeResponse(
        mcqs=mock_mcqs,
        short_answers=mock_short_answers,
    )

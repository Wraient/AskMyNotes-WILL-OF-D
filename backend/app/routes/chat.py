"""
POST /chat — Subject-scoped RAG question answering.
Phase 2: Full RAG pipeline with embedding, retrieval, and LLM generation.
Strictly aligned with architecture.md, prompt.rules.md, scope.rules.md.
"""

from fastapi import APIRouter, HTTPException

from app.constants import REFUSAL_TEMPLATE, SIMILARITY_THRESHOLD
from app.generation import generate_answer, is_refusal_response
from app.retrieval import compute_confidence, create_citations_from_chunks, retrieve_chunks
from app.routes.subjects import get_subject_by_id
from app.schemas.chat import ChatRequest, ChatResponse, Confidence

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """
    Subject-scoped RAG question answering — FULL PIPELINE.

    Phase 2 flow:
    1. Validate subject_id exists.
    2. Retrieve top_k=5 chunks from subject index (similarity threshold).
    3. If no chunks pass threshold → refusal.
    4. Generate answer from context.
    5. Compute confidence from top chunk similarity.
    6. Return structured response with citations.

    Non-negotiable constraints:
    - subject_id filter enforced (no cross-subject leakage).
    - top_k = 5 (hardcoded).
    - Refusal exact format: "Not found in your notes for {subject_name}".
    - Confidence based on similarity bands.
    - Citations empty only on refusal.

    Args:
        request: ChatRequest with subject_id and question.

    Returns:
        ChatResponse with answer, citations, and confidence.

    Raises:
        HTTPException: If subject_id invalid, retrieval fails, or LLM fails.
    """
    # =========================================================================
    # Step 1: Validate subject_id
    # =========================================================================
    subject = get_subject_by_id(request.subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="subject_id not found")

    subject_name = subject.name

    # =========================================================================
    # Step 2: Retrieve subject-scoped chunks with similarity threshold
    # =========================================================================
    try:
        retrieval_result = retrieve_chunks(request.subject_id, request.question)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Retrieval failed: {str(e)}",
        )

    # =========================================================================
    # Step 3: Check if sufficient context exists
    # =========================================================================
    if not retrieval_result.has_sufficient_context or not retrieval_result.chunks:
        # Refusal: no chunks passed similarity threshold
        refusal_answer = REFUSAL_TEMPLATE.format(subject_name=subject_name)
        return ChatResponse(
            answer=refusal_answer,
            citations=[],  # Empty on refusal (per spec)
            confidence=Confidence.LOW,
        )

    # =========================================================================
    # Step 4: Generate answer from retrieved context
    # =========================================================================
    # Concatenate context chunks (top_k results, filtered by threshold)
    context_chunks = "\n\n---\n\n".join(
        [
            f"[{chunk.file_name}]\n{chunk.content}"
            for chunk in retrieval_result.chunks
            if chunk.distance < SIMILARITY_THRESHOLD
        ]
    )

    try:
        answer = generate_answer(
            question=request.question,
            context_chunks=context_chunks,
            subject_name=subject_name,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Answer generation failed: {str(e)}",
        )

    # =========================================================================
    # Step 5: Determine refusal vs. real answer
    # =========================================================================
    # Check if LLM returned the exact refusal format
    if is_refusal_response(answer, subject_name):
        return ChatResponse(
            answer=answer,
            citations=[],  # Empty on refusal
            confidence=Confidence.LOW,
        )

    # =========================================================================
    # Step 6: Compute confidence and citations
    # =========================================================================
    # Get the most similar chunk for confidence band
    top_chunk = min(retrieval_result.chunks, key=lambda c: c.distance)
    confidence = compute_confidence(top_chunk.distance)

    # Create citations from threshold-filtered chunks
    citations = create_citations_from_chunks(retrieval_result.chunks)

    # =========================================================================
    # Step 7: Return structured response
    # =========================================================================
    return ChatResponse(
        answer=answer,
        citations=citations,
        confidence=confidence,
    )


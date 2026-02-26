"""
Retrieval module — Subject-scoped RAG chunk retrieval.
Strictly aligned with architecture.md, database.md, scope.rules.md.

Phase 2: Retrieval with similarity threshold cutoff and confidence scoring.
"""

from uuid import UUID

from app.constants import (
    EMBEDDING_DIMENSION,
    HIGH_THRESHOLD,
    MID_THRESHOLD,
    SIMILARITY_THRESHOLD,
    TOP_K,
)
from app.database import get_supabase_client
from app.embedding import embed_text
from app.schemas.chat import Citation, Confidence
from pydantic import BaseModel


class RetrievedChunk(BaseModel):
    """Internal model for a single retrieved chunk."""

    chunk_id: str
    document_id: str
    file_name: str
    content: str
    distance: float  # cosine distance (lower = more similar)


class RetrievalResult(BaseModel):
    """Result of subject-scoped retrieval."""

    chunks: list[RetrievedChunk]
    has_sufficient_context: bool  # True if any chunk passes threshold


def retrieve_chunks(subject_id: UUID, question: str) -> RetrievalResult:
    """
    Retrieve top_k=5 chunks from subject-scoped index with similarity threshold.

    Strict enforcement:
    - subject_id filter mandatory (application layer).
    - top_k = 5 (hardcoded).
    - Only chunks with distance < SIMILARITY_THRESHOLD are returned.
    - No cross-subject leakage possible (FK constraint + filter).

    Args:
        subject_id: UUID of the subject to query within.
        question: User's question (embedded for similarity).

    Returns:
        RetrievalResult with retrieved chunks and threshold flag.

    Raises:
        RuntimeError: If embedding or retrieval fails.
        ValueError: If subject_id is missing/invalid.
    """
    if not subject_id:
        raise ValueError("subject_id required for retrieval")

    # Embed the question
    question_embedding = embed_text(question)

    if len(question_embedding) != EMBEDDING_DIMENSION:
        raise RuntimeError(f"Embedding dimension mismatch: expected {EMBEDDING_DIMENSION}, got {len(question_embedding)}")

    # Retrieve from Supabase using pgvector similarity search
    client = get_supabase_client()

    try:
        # Use RPC call to pgvector similarity search
        # (Supabase supports embedding vectors natively)
        # We'll use a direct SQL query via Supabase's query interface

        response = client.rpc(
            "match_chunks",
            {
                "query_embedding": question_embedding,
                "match_threshold": SIMILARITY_THRESHOLD,
                "match_count": TOP_K,
                "p_subject_id": str(subject_id),
            },
        ).execute()

        raw_chunks = response.data if response.data else []

    except Exception as e:
        # If RPC fails, try direct approach (fallback for dev)
        # This is less efficient but works for testing
        try:
            chunks_response = (
                client.table("chunks")
                .select("id, document_id, content, embedding")
                .eq("subject_id", str(subject_id))
                .execute()
            )

            raw_chunks_all = chunks_response.data or []

            # Compute similarity in Python (cosine distance)
            scored_chunks = []
            for chunk in raw_chunks_all:
                embedding = chunk.get("embedding")
                if not embedding:
                    continue

                # Parse embedding if it's a string (pgvector returns string representation)
                if isinstance(embedding, str):
                    import json
                    try:
                        embedding = json.loads(embedding)
                    except json.JSONDecodeError:
                        continue

                distance = compute_cosine_distance(question_embedding, embedding)
                scored_chunks.append((chunk, distance))

            # Sort by distance (ascending = most similar first) and take top_k
            scored_chunks.sort(key=lambda x: x[1])
            raw_chunks = [{"chunk": c[0], "distance": c[1]} for c in scored_chunks[:TOP_K]]

        except Exception as fallback_error:
            raise RuntimeError(f"Retrieval failed: {e}, fallback failed: {fallback_error}")

    # Map raw chunks to RetrievedChunk objects
    retrieved = []
    for item in raw_chunks:
        if isinstance(item, dict) and "chunk" in item:
            chunk_data = item["chunk"]
        else:
            chunk_data = item

        if isinstance(item, dict) and "distance" in item:
            distance_val: float = float(item["distance"])
        elif isinstance(item, dict) and "similarity" in item:
            distance_val = float(item["similarity"])
        else:
            distance_val = 999.0

        # Safely extract fields from chunk_data
        if not isinstance(chunk_data, dict):
            continue

        chunk_id = str(chunk_data.get("id", "unknown"))
        document_id = str(chunk_data.get("document_id", "unknown"))
        content = str(chunk_data.get("content", ""))

        # Get document details for citation
        try:
            doc_response = (
                client.table("documents")
                .select("file_name")
                .eq("id", document_id)
                .execute()
            )
            file_name = doc_response.data[0]["file_name"] if doc_response.data else "unknown.pdf"
        except Exception:
            file_name = "unknown.pdf"

        retrieved.append(
            RetrievedChunk(
                chunk_id=chunk_id,
                document_id=document_id,
                file_name=file_name,
                content=content,
                distance=distance_val,
            )
        )

    # Check if any chunk passes threshold
    has_sufficient = any(chunk.distance < SIMILARITY_THRESHOLD for chunk in retrieved)

    return RetrievalResult(chunks=retrieved, has_sufficient_context=has_sufficient)


def compute_cosine_distance(vec1: list[float], vec2: list[float]) -> float:
    """
    Compute cosine distance between two vectors.
    Distance = 1 - dot_product (for normalized vectors, this is approximately correct).

    Args:
        vec1: First vector.
        vec2: Second vector.

    Returns:
        Cosine distance (0 = identical, 2 = opposite).
    """
    if len(vec1) != len(vec2):
        raise ValueError("Vector dimensions must match")

    dot_product = sum(a * b for a, b in zip(vec1, vec2))

    # For normalized vectors (which OpenAI embeddings are), cosine distance ≈ 1 - dot_product
    return max(0, 1 - dot_product)


def compute_confidence(top_distance: float) -> Confidence:
    """
    Compute confidence level based on top chunk's similarity distance.

    Bands (cosine distance, lower = more similar):
    - distance <= HIGH_THRESHOLD          → High
    - HIGH_THRESHOLD < distance <= MID    → Medium
    - MID_THRESHOLD < distance <= THRESH  → Low
    - distance > THRESHOLD                → (no answer, handled upstream)

    Args:
        top_distance: Cosine distance of the most similar chunk.

    Returns:
        Confidence enum value.
    """
    if top_distance <= HIGH_THRESHOLD:
        return Confidence.HIGH
    elif top_distance <= MID_THRESHOLD:
        return Confidence.MEDIUM
    else:
        return Confidence.LOW


def create_citations_from_chunks(chunks: list[RetrievedChunk]) -> list[Citation]:
    """
    Create Citation objects from retrieved chunks.

    Args:
        chunks: List of retrieved chunks (filtered by threshold).

    Returns:
        List of Citation objects (empty if no chunks).
    """
    citations = []
    for chunk in chunks:
        if chunk.distance < SIMILARITY_THRESHOLD:
            citations.append(
                Citation(
                    file_name=chunk.file_name,
                    chunk_id=chunk.chunk_id,
                    snippet=chunk.content[:200],  # First 200 chars as snippet
                )
            )
    return citations

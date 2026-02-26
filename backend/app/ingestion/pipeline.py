"""
Ingestion pipeline — chunk, embed, and store in pgvector.
Strictly aligned with rag.md, database.md, architecture.md.

Phase 2: Full ingestion implementation.
- Extracts text from uploaded files (PDF/TXT).
- Chunks text (500–800 tokens fixed).
- Embeds each chunk via Azure OpenAI.
- Stores chunks with embeddings in pgvector.
- Stores metadata: subject_id, document_id, chunk_index.
- Cross-subject isolation enforced via subject_id FK.
"""

import io
import uuid

from app.database import get_supabase_client
from app.embedding import embed_text
from app.ingestion.chunker import chunk_text
from app.ingestion.pdf_extractor import extract_text_from_pdf, extract_text_from_txt


def ingest_document(
    subject_id: str,
    file_name: str,
    file_type: str,
    file_content: bytes,
) -> dict:
    """
    Full ingestion pipeline: extract → chunk → embed → store.

    Flow:
    1. Upload file to Supabase Storage.
    2. Insert document record (subject_id, file_name, type, storage_path).
    3. Extract text from file.
    4. Chunk text (500–800 tokens).
    5. Embed each chunk via Azure OpenAI.
    6. Insert chunks with embeddings into pgvector.

    Args:
        subject_id: UUID of the subject this document belongs to.
        file_name: Original file name.
        file_type: Type of file ('pdf', 'txt', 'image', 'youtube').
        file_content: Raw file bytes.

    Returns:
        dict with document_id, file_name, type, subject_id, chunk_count.

    Raises:
        ValueError: If subject_id invalid or file type unsupported.
        RuntimeError: If embedding or storage fails.
    """
    client = get_supabase_client()

    # =========================================================================
    # Step 1: Validate subject exists
    # =========================================================================
    subject_response = (
        client.table("subjects")
        .select("id, name")
        .eq("id", subject_id)
        .execute()
    )
    if not subject_response.data:
        raise ValueError(f"subject_id not found: {subject_id}")

    # =========================================================================
    # Step 2: Upload file to Supabase Storage
    # =========================================================================
    document_id = str(uuid.uuid4())
    storage_path = f"{subject_id}/{document_id}/{file_name}"

    try:
        client.storage.from_("notes").upload(
            path=storage_path,
            file=file_content,
            file_options={"content-type": _get_content_type(file_name)},
        )
    except Exception as e:
        raise RuntimeError(f"File upload to storage failed: {e}")

    # =========================================================================
    # Step 3: Insert document record
    # =========================================================================
    doc_record = {
        "id": document_id,
        "subject_id": subject_id,
        "file_name": file_name,
        "type": file_type,
        "storage_path": storage_path,
    }

    try:
        client.table("documents").insert(doc_record).execute()
    except Exception as e:
        raise RuntimeError(f"Document record insertion failed: {e}")

    # =========================================================================
    # Step 4: Extract text from file
    # =========================================================================
    extracted_text = _extract_text_from_bytes(file_name, file_content)

    if not extracted_text or not extracted_text.strip():
        # No text extracted — document stored but no chunks
        return {
            "document_id": document_id,
            "file_name": file_name,
            "type": file_type,
            "subject_id": subject_id,
            "chunk_count": 0,
        }

    # =========================================================================
    # Step 5: Chunk text (500–800 tokens)
    # =========================================================================
    chunks = chunk_text(extracted_text)

    # =========================================================================
    # Step 6: Embed and store each chunk
    # =========================================================================
    chunk_records = []
    for idx, chunk_content in enumerate(chunks):
        # Embed the chunk
        try:
            embedding = embed_text(chunk_content)
        except Exception as e:
            raise RuntimeError(
                f"Embedding failed for chunk {idx} of {file_name}: {e}"
            )

        chunk_id = str(uuid.uuid4())
        chunk_records.append(
            {
                "id": chunk_id,
                "subject_id": subject_id,
                "document_id": document_id,
                "content": chunk_content,
                "embedding": embedding,
                "chunk_index": idx,
            }
        )

    # Batch insert chunks into pgvector
    if chunk_records:
        try:
            client.table("chunks").insert(chunk_records).execute()
        except Exception as e:
            raise RuntimeError(f"Chunk insertion into pgvector failed: {e}")

    return {
        "document_id": document_id,
        "file_name": file_name,
        "type": file_type,
        "subject_id": subject_id,
        "chunk_count": len(chunk_records),
    }


def ingest_text_content(
    subject_id: str,
    document_name: str,
    text_content: str,
    doc_type: str = "text",
) -> dict:
    """
    Ingest raw text content (e.g. from YouTube transcript or OCR).
    Skips file upload — stores text directly.

    Args:
        subject_id: UUID of the subject.
        document_name: Display name for the document.
        text_content: Raw text to chunk and embed.
        doc_type: Type of source ('youtube', 'image', 'text').

    Returns:
        dict with document_id, file_name, type, subject_id, chunk_count.
    """
    client = get_supabase_client()

    # Validate subject exists
    subject_response = (
        client.table("subjects")
        .select("id, name")
        .eq("id", subject_id)
        .execute()
    )
    if not subject_response.data:
        raise ValueError(f"subject_id not found: {subject_id}")

    # Insert document record (no file in storage for text content)
    document_id = str(uuid.uuid4())
    storage_path = f"{subject_id}/{document_id}/{document_name}"

    doc_record = {
        "id": document_id,
        "subject_id": subject_id,
        "file_name": document_name,
        "type": doc_type,
        "storage_path": storage_path,
    }

    try:
        client.table("documents").insert(doc_record).execute()
    except Exception as e:
        raise RuntimeError(f"Document record insertion failed: {e}")

    # Sanitize text content (remove null bytes)
    text_content = _sanitize_text(text_content)

    # Chunk text
    if not text_content or not text_content.strip():
        return {
            "document_id": document_id,
            "file_name": document_name,
            "type": doc_type,
            "subject_id": subject_id,
            "chunk_count": 0,
        }

    chunks = chunk_text(text_content)

    # Embed and store each chunk
    chunk_records = []
    for idx, chunk_content in enumerate(chunks):
        try:
            embedding = embed_text(chunk_content)
        except Exception as e:
            raise RuntimeError(
                f"Embedding failed for chunk {idx} of {document_name}: {e}"
            )

        chunk_id = str(uuid.uuid4())
        chunk_records.append(
            {
                "id": chunk_id,
                "subject_id": subject_id,
                "document_id": document_id,
                "content": chunk_content,
                "embedding": embedding,
                "chunk_index": idx,
            }
        )

    if chunk_records:
        try:
            client.table("chunks").insert(chunk_records).execute()
        except Exception as e:
            raise RuntimeError(f"Chunk insertion into pgvector failed: {e}")

    return {
        "document_id": document_id,
        "file_name": document_name,
        "type": doc_type,
        "subject_id": subject_id,
        "chunk_count": len(chunk_records),
    }


def _sanitize_text(text: str) -> str:
    """Remove null bytes and other characters that PostgreSQL text columns reject."""
    return text.replace("\x00", "")


def _extract_text_from_bytes(file_name: str, file_content: bytes) -> str:
    """
    Extract text from file bytes based on file extension.

    Args:
        file_name: Original file name (used to detect type).
        file_content: Raw file bytes.

    Returns:
        Extracted text content (sanitized — no null bytes).
    """
    import tempfile
    import os

    suffix = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""

    if suffix == "pdf":
        # Write to temp file for PyPDF2
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file_content)
            tmp_path = tmp.name
        try:
            text = extract_text_from_pdf(tmp_path)
        finally:
            os.unlink(tmp_path)
        return _sanitize_text(text)

    elif suffix == "txt":
        return _sanitize_text(file_content.decode("utf-8", errors="replace"))

    else:
        # Try to decode as text
        try:
            return _sanitize_text(file_content.decode("utf-8", errors="replace"))
        except Exception:
            raise ValueError(f"Cannot extract text from file type: .{suffix}")


def _get_content_type(file_name: str) -> str:
    """Map file extension to MIME type."""
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    return {
        "pdf": "application/pdf",
        "txt": "text/plain",
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
    }.get(ext, "application/octet-stream")

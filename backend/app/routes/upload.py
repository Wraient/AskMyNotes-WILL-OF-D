"""
POST /upload — File upload and ingestion endpoint.
POST /ingest/youtube — YouTube transcript ingestion endpoint.

Phase 2: Full ingestion pipeline with chunking, embedding, and pgvector storage.
Strictly aligned with api.md, architecture.md, scope.rules.md.
"""

from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.ingestion.pipeline import ingest_document, ingest_text_content

router = APIRouter()

# Maximum file size: 10MB (per PRD)
MAX_FILE_SIZE = 10 * 1024 * 1024

# Allowed MIME types (per security.md)
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "text/plain",
}

# Allowed extensions
ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png", "txt"}


class UploadResponse(BaseModel):
    """Upload response schema — aligned with api.md."""
    document_id: str
    file_name: str
    type: str
    subject_id: str

    model_config = {"extra": "forbid"}


class YouTubeIngestRequest(BaseModel):
    """YouTube ingestion request — aligned with api.md."""
    subject_id: UUID
    url: str = Field(..., min_length=1)

    model_config = {"extra": "forbid"}


class YouTubeIngestResponse(BaseModel):
    """YouTube ingestion response — aligned with api.md."""
    document_id: str
    file_name: str
    type: str
    subject_id: str

    model_config = {"extra": "forbid"}


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_file(
    subject_id: str = Form(...),
    file: UploadFile = File(...),
) -> UploadResponse:
    """
    Upload PDF or image file and associate with subject.

    Full pipeline:
    1. Validate subject_id and file.
    2. Extract text (PDF/image).
    3. Chunk text (500–800 tokens).
    4. Embed each chunk via Azure OpenAI.
    5. Store chunks with embeddings in pgvector.

    Args:
        subject_id: UUID of the subject.
        file: Uploaded file (PDF or image).

    Returns:
        UploadResponse with document_id, file_name, type, subject_id.
    """
    # Validate subject_id format
    try:
        UUID(subject_id)
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid subject_id format")

    # Validate file extension
    file_ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename and "." in file.filename else ""
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: .{file_ext}. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Read file content
    file_content = await file.read()

    # Validate file size (≤ 10MB)
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds 10MB limit ({len(file_content)} bytes).",
        )

    # Determine file type
    file_type = "pdf" if file_ext == "pdf" else "image" if file_ext in ("jpg", "jpeg", "png") else "text"

    # Run ingestion pipeline
    try:
        result = ingest_document(
            subject_id=subject_id,
            file_name=file.filename or "unnamed_file",
            file_type=file_type,
            file_content=file_content,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return UploadResponse(
        document_id=result["document_id"],
        file_name=result["file_name"],
        type=result["type"],
        subject_id=result["subject_id"],
    )


@router.post("/ingest/youtube", response_model=YouTubeIngestResponse, status_code=201)
def ingest_youtube(request: YouTubeIngestRequest) -> YouTubeIngestResponse:
    """
    Ingest YouTube transcript into subject.

    Flow:
    1. Validate subject_id.
    2. Extract transcript from YouTube URL.
    3. Chunk transcript (500–800 tokens).
    4. Embed and store in pgvector.

    Args:
        request: YouTubeIngestRequest with subject_id and url.

    Returns:
        YouTubeIngestResponse with document_id, file_name, type, subject_id.
    """
    # Validate YouTube URL format
    url = request.url.strip()
    if not _is_youtube_url(url):
        raise HTTPException(status_code=400, detail="Invalid YouTube URL")

    # Extract transcript
    try:
        transcript_text = _extract_youtube_transcript(url)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"YouTube transcript extraction failed: {e}",
        )

    if not transcript_text or not transcript_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No transcript available for this YouTube video.",
        )

    # Extract video title for document name
    video_title = _extract_video_id(url) or "youtube_video"
    document_name = f"youtube_{video_title}.txt"

    # Ingest text content
    try:
        result = ingest_text_content(
            subject_id=str(request.subject_id),
            document_name=document_name,
            text_content=transcript_text,
            doc_type="youtube",
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return YouTubeIngestResponse(
        document_id=result["document_id"],
        file_name=result["file_name"],
        type=result["type"],
        subject_id=result["subject_id"],
    )


def _is_youtube_url(url: str) -> bool:
    """Check if URL is a valid YouTube link."""
    import re
    youtube_pattern = r'(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+'
    return bool(re.match(youtube_pattern, url))


def _extract_video_id(url: str) -> str | None:
    """Extract video ID from YouTube URL."""
    import re
    patterns = [
        r'(?:v=|/v/|youtu\.be/)([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def _extract_youtube_transcript(url: str) -> str:
    """
    Extract transcript from YouTube video.
    Uses youtube_transcript_api if available, otherwise raises error.
    """
    video_id = _extract_video_id(url)
    if not video_id:
        raise ValueError("Could not extract video ID from URL")

    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join([entry["text"] for entry in transcript_list])
    except ImportError:
        raise RuntimeError(
            "youtube_transcript_api not installed. "
            "Run: pip install youtube-transcript-api"
        )
    except Exception as e:
        raise RuntimeError(f"Failed to extract transcript: {e}")

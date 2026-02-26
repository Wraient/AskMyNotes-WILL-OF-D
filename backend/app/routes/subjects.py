"""
POST /subjects — Supabase-backed endpoint.
Phase 2: Database-backed subject management.
Max 3 subjects enforced at application layer.
"""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException

from app.constants import MAX_SUBJECTS
from app.database import get_supabase_client
from app.schemas.subjects import SubjectCreateRequest, SubjectResponse

router = APIRouter()


def get_all_subjects() -> list[SubjectResponse]:
    """Fetch all subjects from Supabase."""
    client = get_supabase_client()
    response = client.table("subjects").select("*").execute()
    subjects = []
    for row in response.data or []:
        subjects.append(
            SubjectResponse(
                subject_id=UUID(row["id"]),
                name=row["name"],
                created_at=row["created_at"],
            )
        )
    return subjects


def get_subject_by_id(subject_id: UUID) -> SubjectResponse | None:
    """Fetch a single subject by ID from Supabase."""
    client = get_supabase_client()
    response = (
        client.table("subjects")
        .select("*")
        .eq("id", str(subject_id))
        .execute()
    )
    if not response.data:
        return None
    row = response.data[0]
    return SubjectResponse(
        subject_id=UUID(row["id"]),
        name=row["name"],
        created_at=row["created_at"],
    )


@router.get("/subjects", response_model=list[SubjectResponse])
def list_subjects() -> list[SubjectResponse]:
    """List all subjects."""
    return get_all_subjects()


@router.post("/subjects", response_model=SubjectResponse, status_code=201)
def create_subject(request: SubjectCreateRequest) -> SubjectResponse:
    """
    Create a subject (max 3 total).
    Returns subject_id, name, created_at.
    """
    client = get_supabase_client()

    # Check current subject count
    existing = client.table("subjects").select("id").execute()
    if len(existing.data or []) >= MAX_SUBJECTS:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum of {MAX_SUBJECTS} subjects allowed.",
        )

    subject_id = str(uuid4())
    now = datetime.now(timezone.utc).isoformat()

    record = {
        "id": subject_id,
        "name": request.name,
        "created_at": now,
    }

    try:
        client.table("subjects").insert(record).execute()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create subject: {e}")

    return SubjectResponse(
        subject_id=UUID(subject_id),
        name=request.name,
        created_at=now,
    )

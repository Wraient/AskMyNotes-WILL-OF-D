"""
AskMyNotes+ — FastAPI Backend Entry Point.

Phase 1: Core Setup & System Lock.
- Stub endpoints only (no LLM calls).
- Supabase connected (tables + storage ready).
- Pydantic strict schemas enforced.
- Schema frozen.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

_ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(_ENV_PATH)

from app.routes import chat, study_mode, subjects, upload

app = FastAPI(
    title="AskMyNotes+",
    description=(
        "Strictly subject-scoped, multi-modal AI study assistant. "
        "Answers only from uploaded notes with citations and confidence scores."
    ),
    version="0.1.0",
)

# CORS — allow frontend (Next.js) during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(subjects.router, tags=["Subjects"])
app.include_router(upload.router, tags=["Upload & Ingestion"])
app.include_router(chat.router, tags=["Chat"])
app.include_router(study_mode.router, tags=["Study Mode"])


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/health/db")
def health_check_db():
    """
    Database health check.
    Verifies Supabase connection and table accessibility.
    """
    try:
        from app.database import get_supabase_client

        client = get_supabase_client()

        # Verify each table is accessible
        tables_ok = {}
        for table in ["subjects", "documents", "chunks"]:
            try:
                client.table(table).select("*").limit(0).execute()
                tables_ok[table] = True
            except Exception:
                tables_ok[table] = False

        all_ok = all(tables_ok.values())
        return {
            "status": "ok" if all_ok else "degraded",
            "database": "connected",
            "tables": tables_ok,
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "detail": str(e),
        }

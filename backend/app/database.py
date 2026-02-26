"""
Supabase database client module.
Provides a singleton Supabase client for the backend.
Aligned with architecture.md and database.md.

Phase 1: Connection setup only. No embedding calls.
"""

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from supabase import Client, create_client

_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(_ENV_PATH)


@lru_cache(maxsize=1)
def get_supabase_client() -> Client:
    """
    Return a singleton Supabase client.
    Reads SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY from environment.
    """
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")

    if not url or not key:
        raise RuntimeError(
            "Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY environment variables. "
            "Copy .env.example to .env and fill in your Supabase credentials."
        )

    return create_client(url, key)

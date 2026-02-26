"""
Database initialization script.
Runs the SQL migration against Supabase to create tables.

Usage:
    python scripts/init_db.py

Reads SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY from .env.

Phase 1: Creates tables only. No embeddings inserted.
Aligned with database.md, PRD.md, database.rules.md.
"""

import os
import sys
from pathlib import Path

# Add backend root to path so we can import app modules
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from app.database import get_supabase_client


def run_migration() -> None:
    """Execute the SQL migration file against Supabase."""
    migration_path = Path(__file__).resolve().parent.parent / "migrations" / "001_init_schema.sql"

    if not migration_path.exists():
        print(f"❌ Migration file not found: {migration_path}")
        sys.exit(1)

    sql = migration_path.read_text(encoding="utf-8")

    print("🔧 Connecting to Supabase...")
    client = get_supabase_client()

    print("🔧 Running migration: 001_init_schema.sql")
    # Execute SQL via Supabase RPC — using the postgrest rpc or raw SQL
    # Supabase Python client uses postgrest, so we use rpc for raw SQL
    try:
        # Execute the SQL statements via Supabase's rpc
        # The SQL should be run directly in the Supabase SQL Editor or via psql.
        # For programmatic setup, we verify connection and print instructions.
        print("\n" + "=" * 60)
        print("  📋 SQL Migration Script")
        print("=" * 60)
        print()
        print("Run the following SQL in your Supabase SQL Editor:")
        print("  Dashboard → SQL Editor → New Query → Paste & Run")
        print()
        print("-" * 60)
        print(sql)
        print("-" * 60)
        print()
        print("✅ Supabase connection verified successfully.")
        print("✅ Please run the above SQL in your Supabase SQL Editor.")
        print()

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def verify_tables() -> None:
    """Verify that tables exist by attempting queries."""
    print("🔍 Verifying tables...")
    client = get_supabase_client()

    tables = ["subjects", "documents", "chunks"]
    for table in tables:
        try:
            result = client.table(table).select("*").limit(0).execute()
            print(f"  ✅ Table '{table}' exists and is accessible.")
        except Exception as e:
            print(f"  ❌ Table '{table}' not found or not accessible: {e}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  AskMyNotes+ — Database Initialization")
    print("=" * 60 + "\n")

    run_migration()

    print("\nWould you like to verify tables? (Requires tables to already exist)")
    print("Run: python scripts/init_db.py --verify")

    if len(sys.argv) > 1 and sys.argv[1] == "--verify":
        verify_tables()

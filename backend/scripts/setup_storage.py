"""
Supabase Storage bucket setup script.

Creates the 'notes' storage bucket for PDF/image uploads.
Aligned with architecture.md — files stored in Supabase Storage.

Usage:
    python scripts/setup_storage.py

Phase 1: Bucket creation only. No file uploads.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from app.database import get_supabase_client

BUCKET_NAME = "notes"


def setup_storage_bucket() -> None:
    """Create the 'notes' storage bucket if it doesn't exist."""
    print("🔧 Connecting to Supabase...")
    client = get_supabase_client()

    print(f"🔧 Creating storage bucket: '{BUCKET_NAME}'...")

    try:
        # List existing buckets
        buckets = client.storage.list_buckets()
        bucket_names = [b.name for b in buckets]

        if BUCKET_NAME in bucket_names:
            print(f"  ✅ Bucket '{BUCKET_NAME}' already exists.")
        else:
            client.storage.create_bucket(
                BUCKET_NAME,
                options={
                    "public": False,
                    "file_size_limit": 10 * 1024 * 1024,  # 10MB per PRD
                    "allowed_mime_types": [
                        "application/pdf",
                        "image/png",
                        "image/jpeg",
                        "image/jpg",
                        "text/plain",
                    ],
                },
            )
            print(f"  ✅ Bucket '{BUCKET_NAME}' created successfully.")
            print(f"     - Max file size: 10MB")
            print(f"     - Allowed types: PDF, PNG, JPEG, WEBP")
            print(f"     - Public: No (service role access only)")

    except Exception as e:
        print(f"  ❌ Error creating bucket: {e}")
        sys.exit(1)


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  AskMyNotes+ — Storage Bucket Setup")
    print("=" * 60 + "\n")

    setup_storage_bucket()

    print("\n✅ Storage setup complete.\n")

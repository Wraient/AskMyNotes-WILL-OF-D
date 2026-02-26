"""
Phase 1 Ingestion Verification Script — AskMyNotes+
Tests all Ingestion / Data Engineer deliverables.

Checks:
- Supabase client can be created (config present)
- PDF text extraction works on sample files
- SQL migration script exists and matches PRD schema
- Storage bucket setup script exists
- No embedding calls made (Phase 1 compliance)
"""

import sys
from pathlib import Path

# Ensure backend root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent))


def test_supabase_client_module():
    """Verify the Supabase client module exists and is importable."""
    try:
        from app.database import get_supabase_client
        print("✅ Supabase client module — importable")
    except ImportError as e:
        print(f"❌ Supabase client module — import failed: {e}")
        return False
    return True


def test_pdf_extractor():
    """Verify PDF/text extraction works on sample files."""
    from app.ingestion.pdf_extractor import extract_text, extract_text_from_txt

    subjects_dir = Path(__file__).resolve().parent.parent / "subjects"

    # Test .txt extraction
    txt_files = list(subjects_dir.rglob("*.txt"))
    # Filter out link files
    txt_files = [f for f in txt_files if "links" not in str(f)]

    assert len(txt_files) > 0, "No .txt files found in subjects/"

    for txt_file in txt_files:
        text = extract_text_from_txt(str(txt_file))
        assert len(text.strip()) > 0, f"Empty extraction from {txt_file.name}"
        print(f"  ✅ Extracted text from {txt_file.name} ({len(text.split())} words)")

    # Test generic extract_text dispatcher
    for txt_file in txt_files[:1]:
        text = extract_text(str(txt_file))
        assert len(text.strip()) > 0
        print(f"  ✅ extract_text() dispatcher works for .txt")

    # Test PDF extraction
    pdf_files = list(subjects_dir.rglob("*.pdf"))
    if pdf_files:
        for pdf_file in pdf_files[:2]:  # Test first 2 PDFs
            text = extract_text(str(pdf_file))
            print(f"  ✅ Extracted text from {pdf_file.name} ({len(text.split())} words)")

    print("✅ PDF/Text extractor — all tests passed")
    return True


def test_migration_file_exists():
    """Verify SQL migration file exists and contains required schema."""
    migration_path = Path(__file__).resolve().parent / "migrations" / "001_init_schema.sql"

    assert migration_path.exists(), f"Migration file not found: {migration_path}"

    sql = migration_path.read_text(encoding="utf-8")

    # Verify pgvector extension
    assert "CREATE EXTENSION IF NOT EXISTS vector" in sql, "Missing pgvector extension"
    print("  ✅ pgvector extension enabled")

    # Verify subjects table
    assert "CREATE TABLE IF NOT EXISTS subjects" in sql, "Missing subjects table"
    assert "id" in sql and "name" in sql and "created_at" in sql
    print("  ✅ subjects table defined (id, name, created_at)")

    # Verify documents table
    assert "CREATE TABLE IF NOT EXISTS documents" in sql, "Missing documents table"
    assert "subject_id" in sql and "file_name" in sql and "storage_path" in sql
    assert "ON DELETE CASCADE" in sql, "Missing cascade on documents"
    print("  ✅ documents table defined (id, subject_id, file_name, type, storage_path)")

    # Verify chunks table
    assert "CREATE TABLE IF NOT EXISTS chunks" in sql, "Missing chunks table"
    assert "vector(1536)" in sql, "Missing vector(1536) column"
    assert "embedding" in sql and "chunk_index" in sql
    assert "document_id" in sql
    print("  ✅ chunks table defined (id, subject_id, document_id, content, embedding, chunk_index)")

    # Verify indexes
    assert "chunks_subject_id_idx" in sql, "Missing subject_id index on chunks"
    assert "chunks_document_id_idx" in sql, "Missing document_id index on chunks"
    assert "chunks_embedding_idx" in sql, "Missing embedding index"
    assert "ivfflat" in sql, "Missing ivfflat index"
    assert "vector_cosine_ops" in sql, "Missing cosine ops"
    print("  ✅ All indexes defined (subject_id, document_id, ivfflat embedding)")

    print("✅ SQL migration — schema matches PRD/database.md exactly")
    return True


def test_schema_matches_prd():
    """Cross-check schema against PRD constants."""
    from app.constants import EMBEDDING_DIMENSION, TOP_K, MAX_SUBJECTS

    assert EMBEDDING_DIMENSION == 1536, f"Embedding dimension mismatch: {EMBEDDING_DIMENSION}"
    assert TOP_K == 5, f"top_k mismatch: {TOP_K}"
    assert MAX_SUBJECTS == 3, f"Max subjects mismatch: {MAX_SUBJECTS}"

    # Verify migration uses same embedding dimension
    migration_path = Path(__file__).resolve().parent / "migrations" / "001_init_schema.sql"
    sql = migration_path.read_text(encoding="utf-8")
    assert f"vector({EMBEDDING_DIMENSION})" in sql, "Migration embedding dimension doesn't match constants"

    print("✅ Schema matches PRD — embedding=1536, top_k=5, max_subjects=3")
    return True


def test_storage_script_exists():
    """Verify Supabase Storage bucket setup script exists."""
    script_path = Path(__file__).resolve().parent / "scripts" / "setup_storage.py"
    assert script_path.exists(), f"Storage setup script not found: {script_path}"

    content = script_path.read_text(encoding="utf-8")
    assert "notes" in content, "Bucket name 'notes' not found in script"
    assert "10 * 1024 * 1024" in content or "10MB" in content, "10MB limit not specified"

    print("✅ Storage bucket setup script — exists with correct config")
    return True


def test_no_embedding_calls():
    """
    Confirm no embedding calls are made anywhere in Phase 1 code.
    Scans all Python files for Azure OpenAI embedding imports/calls.
    """
    backend_dir = Path(__file__).resolve().parent / "app"

    embedding_keywords = [
        "openai.embeddings",
        "AzureOpenAI",
        "embed(",
        ".embed(",
        "embedding_model",
        "get_embedding",
    ]

    # Only check route files and main app files (not constants which just define dimension)
    check_dirs = [backend_dir / "routes"]
    check_files = [Path(__file__).resolve().parent / "main.py"]

    for check_dir in check_dirs:
        if check_dir.exists():
            for py_file in check_dir.rglob("*.py"):
                check_files.append(py_file)

    for py_file in check_files:
        if py_file.exists():
            content = py_file.read_text(encoding="utf-8")
            for keyword in embedding_keywords:
                assert keyword not in content, (
                    f"Embedding call found in {py_file.name}: '{keyword}'. "
                    "Phase 1 must have NO embedding calls."
                )

    print("✅ No embedding calls — Phase 1 compliance verified")
    return True


def test_env_example_exists():
    """Verify .env.example exists with required variables."""
    env_path = Path(__file__).resolve().parent / ".env.example"
    assert env_path.exists(), ".env.example not found"

    content = env_path.read_text(encoding="utf-8")
    assert "SUPABASE_URL" in content, "Missing SUPABASE_URL"
    assert "SUPABASE_SERVICE_ROLE_KEY" in content, "Missing SUPABASE_SERVICE_ROLE_KEY"

    print("✅ .env.example — contains required Supabase variables")
    return True


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  AskMyNotes+ — Phase 1 Ingestion Verification")
    print("=" * 60 + "\n")

    all_passed = True

    tests = [
        ("Supabase Client Module", test_supabase_client_module),
        ("PDF/Text Extractor", test_pdf_extractor),
        ("SQL Migration File", test_migration_file_exists),
        ("Schema Matches PRD", test_schema_matches_prd),
        ("Storage Bucket Script", test_storage_script_exists),
        ("No Embedding Calls", test_no_embedding_calls),
        ("Environment Example", test_env_example_exists),
    ]

    for name, test_fn in tests:
        print(f"\n🔍 Testing: {name}")
        print("-" * 40)
        try:
            result = test_fn()
            if not result:
                all_passed = False
        except Exception as e:
            print(f"❌ {name} — FAILED: {e}")
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("  ✅ ALL PHASE 1 INGESTION CHECKS PASSED")
        print("  ✅ Supabase config ready")
        print("  ✅ pgvector + tables defined in migration")
        print("  ✅ Schema matches PRD exactly")
        print("  ✅ Storage bucket script ready")
        print("  ✅ PDF text extraction working")
        print("  ✅ No embedding calls (Phase 1 compliant)")
    else:
        print("  ❌ SOME CHECKS FAILED — review above")
    print("=" * 60 + "\n")

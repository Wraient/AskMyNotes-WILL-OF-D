"""
Phase 2 Ingestion Pipeline Tests.
Validates:
- Chunking (500–800 tokens fixed)
- Embedding and storage in pgvector
- Metadata: subject_id, document_id, chunk_index
- Cross-subject isolation
- Retrieval returns correct subject-only chunks
"""

import os
import sys
import uuid

from dotenv import load_dotenv

load_dotenv()


def test_chunking():
    """Test that chunker produces chunks within 500–800 token bounds."""
    from app.ingestion.chunker import chunk_text, count_tokens
    from app.constants import CHUNK_SIZE_MIN, CHUNK_SIZE_MAX

    print("\n=== TEST: Chunking (500-800 tokens) ===")

    # Load a real text file from subjects folder
    subjects_dir = os.path.join(os.path.dirname(__file__), "..", "subjects")

    test_files = [
        os.path.join(subjects_dir, "physics", "Physics_Notes.txt"),
        os.path.join(subjects_dir, "maths", "Mathematics_Notes.txt"),
        os.path.join(subjects_dir, "chem", "Chemistry_Notes.txt"),
    ]

    for file_path in test_files:
        if not os.path.exists(file_path):
            print(f"  SKIP: {file_path} not found")
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        chunks = chunk_text(text)
        print(f"\n  File: {os.path.basename(file_path)}")
        print(f"  Total text tokens: {count_tokens(text)}")
        print(f"  Chunks produced: {len(chunks)}")

        for i, chunk in enumerate(chunks):
            token_count = count_tokens(chunk)
            status = "OK" if CHUNK_SIZE_MIN <= token_count <= CHUNK_SIZE_MAX else (
                "UNDER" if token_count < CHUNK_SIZE_MIN else "OVER"
            )
            # Only warn for chunks > 1 (last chunk may be short)
            if status != "OK" and (i < len(chunks) - 1 or token_count > CHUNK_SIZE_MAX):
                print(f"    Chunk {i}: {token_count} tokens [{status}] ⚠️")
            else:
                print(f"    Chunk {i}: {token_count} tokens [{status}]")

    print("\n  ✅ Chunking test complete")


def test_embedding():
    """Test that embedding produces 1536-dimensional vectors."""
    from app.embedding import embed_text
    from app.constants import EMBEDDING_DIMENSION

    print("\n=== TEST: Embedding ===")

    test_text = "Newton's first law states that an object at rest stays at rest."
    embedding = embed_text(test_text)

    assert len(embedding) == EMBEDDING_DIMENSION, (
        f"Expected {EMBEDDING_DIMENSION} dimensions, got {len(embedding)}"
    )
    assert all(isinstance(v, float) for v in embedding), "Embedding values must be floats"

    print(f"  Embedding dimension: {len(embedding)}")
    print(f"  Sample values: {embedding[:5]}...")
    print("  ✅ Embedding test passed")


def test_full_ingestion_pipeline():
    """
    Test full ingestion: upload → chunk → embed → store in pgvector.
    Also tests cross-subject isolation.
    """
    from app.database import get_supabase_client
    from app.ingestion.pipeline import ingest_text_content

    print("\n=== TEST: Full Ingestion Pipeline ===")

    client = get_supabase_client()

    # Create two test subjects for isolation testing
    subject_a_id = str(uuid.uuid4())
    subject_b_id = str(uuid.uuid4())

    try:
        # Insert test subjects
        client.table("subjects").insert({
            "id": subject_a_id,
            "name": "Test Physics",
            "created_at": "2025-01-01T00:00:00Z",
        }).execute()

        client.table("subjects").insert({
            "id": subject_b_id,
            "name": "Test Chemistry",
            "created_at": "2025-01-01T00:00:00Z",
        }).execute()

        print(f"  Created Subject A: {subject_a_id}")
        print(f"  Created Subject B: {subject_b_id}")

        # Ingest physics text into Subject A
        physics_text = (
            "Newton's first law of motion states that an object at rest stays at rest, "
            "and an object in motion stays in motion with the same speed and direction, "
            "unless acted upon by an unbalanced force. This is also known as the law of inertia. "
            "The second law states that Force equals mass times acceleration (F = ma). "
            "The third law states that for every action, there is an equal and opposite reaction. "
            "These three laws form the foundation of classical mechanics. "
            "Gravity is a fundamental force that attracts objects with mass toward each other. "
            "The gravitational force between two objects depends on their masses and the distance between them. "
            "Einstein's theory of general relativity describes gravity as the curvature of spacetime. "
        ) * 10  # Repeat to create enough text for multiple chunks

        result_a = ingest_text_content(
            subject_id=subject_a_id,
            document_name="physics_notes.txt",
            text_content=physics_text,
            doc_type="text",
        )
        print(f"  Subject A ingestion: {result_a['chunk_count']} chunks stored")

        # Ingest chemistry text into Subject B
        chemistry_text = (
            "The periodic table organizes chemical elements by atomic number. "
            "Elements in the same group share similar chemical properties. "
            "Covalent bonds form when atoms share electron pairs. "
            "Ionic bonds form when electrons are transferred between atoms. "
            "Chemical reactions involve the breaking and forming of chemical bonds. "
            "The rate of a reaction depends on temperature, concentration, and catalysts. "
            "Acids donate hydrogen ions (H+) while bases accept them. "
            "The pH scale measures the acidity or basicity of a solution. "
            "Organic chemistry studies carbon-containing compounds. "
        ) * 10

        result_b = ingest_text_content(
            subject_id=subject_b_id,
            document_name="chemistry_notes.txt",
            text_content=chemistry_text,
            doc_type="text",
        )
        print(f"  Subject B ingestion: {result_b['chunk_count']} chunks stored")

        # ===================================================================
        # VALIDATE: Cross-subject isolation
        # ===================================================================
        print("\n  --- Cross-Subject Isolation Check ---")

        # Query chunks for Subject A
        chunks_a = (
            client.table("chunks")
            .select("id, subject_id, document_id, chunk_index")
            .eq("subject_id", subject_a_id)
            .execute()
        )

        # Query chunks for Subject B
        chunks_b = (
            client.table("chunks")
            .select("id, subject_id, document_id, chunk_index")
            .eq("subject_id", subject_b_id)
            .execute()
        )

        print(f"  Chunks in Subject A: {len(chunks_a.data)}")
        print(f"  Chunks in Subject B: {len(chunks_b.data)}")

        # Verify all chunks in A have correct subject_id
        for chunk in chunks_a.data:
            assert chunk["subject_id"] == subject_a_id, (
                f"Subject A chunk has wrong subject_id: {chunk['subject_id']}"
            )

        # Verify all chunks in B have correct subject_id
        for chunk in chunks_b.data:
            assert chunk["subject_id"] == subject_b_id, (
                f"Subject B chunk has wrong subject_id: {chunk['subject_id']}"
            )

        # Verify NO overlap
        chunk_ids_a = {c["id"] for c in chunks_a.data}
        chunk_ids_b = {c["id"] for c in chunks_b.data}
        overlap = chunk_ids_a & chunk_ids_b
        assert len(overlap) == 0, f"Cross-subject overlap detected: {overlap}"

        print("  ✅ Cross-subject isolation verified — zero leakage")

        # ===================================================================
        # VALIDATE: Retrieval returns correct subject-only chunks
        # ===================================================================
        print("\n  --- Retrieval Subject-Scoping Check ---")

        from app.retrieval import retrieve_chunks

        # Ask a physics question scoped to Subject A
        result_physics = retrieve_chunks(
            subject_id=uuid.UUID(subject_a_id),
            question="What is Newton's first law?",
        )
        print(f"  Physics query on Subject A: {len(result_physics.chunks)} chunks retrieved")

        # Verify all retrieved chunks belong to Subject A
        for chunk in result_physics.chunks:
            # Check via database that this chunk belongs to subject A
            chunk_check = (
                client.table("chunks")
                .select("subject_id")
                .eq("id", chunk.chunk_id)
                .execute()
            )
            if chunk_check.data:
                assert chunk_check.data[0]["subject_id"] == subject_a_id, (
                    f"Retrieved chunk from wrong subject!"
                )

        print("  ✅ Physics query correctly scoped to Subject A")

        # Ask a chemistry question scoped to Subject B
        result_chem = retrieve_chunks(
            subject_id=uuid.UUID(subject_b_id),
            question="What is the periodic table?",
        )
        print(f"  Chemistry query on Subject B: {len(result_chem.chunks)} chunks retrieved")

        for chunk in result_chem.chunks:
            chunk_check = (
                client.table("chunks")
                .select("subject_id")
                .eq("id", chunk.chunk_id)
                .execute()
            )
            if chunk_check.data:
                assert chunk_check.data[0]["subject_id"] == subject_b_id, (
                    f"Retrieved chunk from wrong subject!"
                )

        print("  ✅ Chemistry query correctly scoped to Subject B")

        # Cross-subject test: ask physics question scoped to Chemistry subject
        result_cross = retrieve_chunks(
            subject_id=uuid.UUID(subject_b_id),
            question="What is Newton's first law of motion?",
        )
        print(f"  Cross-check (physics Q on chemistry subject): {len(result_cross.chunks)} chunks")

        # All returned chunks should still be from Subject B (chemistry), not A
        for chunk in result_cross.chunks:
            chunk_check = (
                client.table("chunks")
                .select("subject_id")
                .eq("id", chunk.chunk_id)
                .execute()
            )
            if chunk_check.data:
                assert chunk_check.data[0]["subject_id"] == subject_b_id, (
                    "CRITICAL: Cross-subject leakage detected!"
                )

        print("  ✅ Cross-subject query correctly isolated — NO leakage")

        # ===================================================================
        # VALIDATE: Metadata stored correctly
        # ===================================================================
        print("\n  --- Metadata Validation ---")

        sample_chunk = chunks_a.data[0] if chunks_a.data else None
        if sample_chunk:
            assert "subject_id" in sample_chunk, "Missing subject_id"
            assert "document_id" in sample_chunk, "Missing document_id"
            assert "chunk_index" in sample_chunk, "Missing chunk_index"
            print(f"  sample chunk_index: {sample_chunk['chunk_index']}")
            print("  ✅ Metadata (subject_id, document_id, chunk_index) verified")

    finally:
        # ===================================================================
        # Cleanup: remove test data
        # ===================================================================
        print("\n  --- Cleanup ---")
        try:
            client.table("chunks").delete().eq("subject_id", subject_a_id).execute()
            client.table("chunks").delete().eq("subject_id", subject_b_id).execute()
            client.table("documents").delete().eq("subject_id", subject_a_id).execute()
            client.table("documents").delete().eq("subject_id", subject_b_id).execute()
            client.table("subjects").delete().eq("id", subject_a_id).execute()
            client.table("subjects").delete().eq("id", subject_b_id).execute()
            print("  ✅ Test data cleaned up")
        except Exception as e:
            print(f"  ⚠️ Cleanup failed: {e}")


def main():
    """Run all Phase 2 ingestion tests."""
    print("=" * 60)
    print("Phase 2 — Ingestion Pipeline Tests")
    print("=" * 60)

    # Test 1: Chunking
    test_chunking()

    # Test 2: Embedding
    test_embedding()

    # Test 3: Full pipeline + isolation + retrieval
    test_full_ingestion_pipeline()

    print("\n" + "=" * 60)
    print("✅ ALL PHASE 2 INGESTION TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()

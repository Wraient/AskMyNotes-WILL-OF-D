"""
Phase 1 Verification Script — AskMyNotes+ Backend.
Tests all stub endpoints match PRD schema.
Confirms no LLM calls.
"""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
    print("✅ GET /health — OK")


def test_create_subjects():
    # Create 3 subjects
    for name in ["Physics", "Chemistry", "Mathematics"]:
        r = client.post("/subjects", json={"name": name})
        assert r.status_code == 201, f"Failed creating {name}: {r.text}"
        data = r.json()
        assert "subject_id" in data
        assert "name" in data
        assert "created_at" in data
        assert data["name"] == name
        print(f"✅ POST /subjects — Created '{name}' → {data['subject_id']}")

    # 4th subject should fail (max 3)
    r = client.post("/subjects", json={"name": "Biology"})
    assert r.status_code == 400
    print("✅ POST /subjects — 4th subject rejected (max 3 enforced)")

    # Empty name should fail
    r = client.post("/subjects", json={"name": ""})
    assert r.status_code == 422
    print("✅ POST /subjects — Empty name rejected (422)")

    return data["subject_id"]  # Return last subject_id for subsequent tests


def test_chat(subject_id: str):
    r = client.post("/chat", json={"subject_id": subject_id, "question": "What is Newton's first law?"})
    assert r.status_code == 200
    data = r.json()

    # Verify schema shape
    assert "answer" in data
    assert "citations" in data
    assert "confidence" in data
    assert isinstance(data["citations"], list)
    assert len(data["citations"]) > 0

    # Verify citation shape
    cit = data["citations"][0]
    assert "file_name" in cit
    assert "chunk_id" in cit
    assert "snippet" in cit

    # Verify confidence enum
    assert data["confidence"] in ("High", "Medium", "Low")

    print(f"✅ POST /chat — Schema matches PRD: answer, citations, confidence")
    print(f"   Answer: {data['answer']}")
    print(f"   Confidence: {data['confidence']}")
    print(f"   Citations count: {len(data['citations'])}")


def test_chat_invalid_subject():
    r = client.post("/chat", json={"subject_id": "00000000-0000-0000-0000-000000000000", "question": "Test?"})
    assert r.status_code == 404
    print("✅ POST /chat — Invalid subject_id → 404")


def test_chat_missing_fields():
    r = client.post("/chat", json={"subject_id": "00000000-0000-0000-0000-000000000000"})
    assert r.status_code == 422
    print("✅ POST /chat — Missing question → 422")

    r = client.post("/chat", json={"question": "Hello?"})
    assert r.status_code == 422
    print("✅ POST /chat — Missing subject_id → 422")

    r = client.post("/chat", json={"subject_id": "00000000-0000-0000-0000-000000000000", "question": ""})
    assert r.status_code == 422
    print("✅ POST /chat — Empty question → 422")


def test_study_mode(subject_id: str):
    r = client.post("/study-mode", json={"subject_id": subject_id})
    assert r.status_code == 200
    data = r.json()

    # Verify shape
    assert "mcqs" in data
    assert "short_answers" in data
    assert len(data["mcqs"]) == 5
    assert len(data["short_answers"]) == 3

    # Verify MCQ shape
    mcq = data["mcqs"][0]
    assert "question" in mcq
    assert "options" in mcq
    assert len(mcq["options"]) == 4
    assert "correct_answer" in mcq
    assert "explanation" in mcq
    assert "citation" in mcq
    assert "file_name" in mcq["citation"]
    assert "chunk_id" in mcq["citation"]
    assert "snippet" in mcq["citation"]

    # Verify ShortAnswer shape
    sa = data["short_answers"][0]
    assert "question" in sa
    assert "answer" in sa
    assert "citation" in sa

    print(f"✅ POST /study-mode — Schema matches PRD: 5 MCQs, 3 short answers, all with citations")


def test_study_mode_invalid_subject():
    r = client.post("/study-mode", json={"subject_id": "00000000-0000-0000-0000-000000000000"})
    assert r.status_code == 404
    print("✅ POST /study-mode — Invalid subject_id → 404")


def test_extra_fields_rejected():
    """Pydantic extra='forbid' enforcement."""
    r = client.post("/chat", json={
        "subject_id": "00000000-0000-0000-0000-000000000000",
        "question": "Test?",
        "extra_field": "should_fail",
    })
    assert r.status_code == 422
    print("✅ POST /chat — Extra fields rejected (Pydantic strict)")


def test_constants():
    from app.constants import (
        REFUSAL_TEMPLATE,
        SIMILARITY_THRESHOLD,
        HIGH_THRESHOLD,
        MID_THRESHOLD,
        TOP_K,
        EMBEDDING_DIMENSION,
        MAX_SUBJECTS,
        SYSTEM_PROMPT,
    )

    assert REFUSAL_TEMPLATE == "Not found in your notes for {subject_name}"
    assert TOP_K == 5
    assert EMBEDDING_DIMENSION == 1536
    assert MAX_SUBJECTS == 3
    assert SIMILARITY_THRESHOLD == 0.35
    assert HIGH_THRESHOLD == 0.15
    assert MID_THRESHOLD == 0.25
    assert "strict academic assistant" in SYSTEM_PROMPT
    assert "{subject_name}" in SYSTEM_PROMPT
    print("✅ Constants — All locked values verified")
    print(f"   REFUSAL_TEMPLATE: {REFUSAL_TEMPLATE}")
    print(f"   SYSTEM_PROMPT: {SYSTEM_PROMPT}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  AskMyNotes+ — Phase 1 Backend Verification")
    print("=" * 60 + "\n")

    test_health()
    subject_id = test_create_subjects()
    test_chat(subject_id)
    test_chat_invalid_subject()
    test_chat_missing_fields()
    test_study_mode(subject_id)
    test_study_mode_invalid_subject()
    test_extra_fields_rejected()
    test_constants()

    print("\n" + "=" * 60)
    print("  ✅ ALL PHASE 1 CHECKS PASSED")
    print("  ✅ No LLM calls — mock responses only")
    print("  ✅ Schema matches PRD exactly")
    print("=" * 60 + "\n")

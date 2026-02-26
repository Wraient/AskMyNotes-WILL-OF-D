# Phase 2 Quick Start & Testing Guide

## 🚀 Quick Start (Local Development)

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Set Up Environment Variables
Create a `.env` file in the `backend/` directory:

```bash
# Azure OpenAI
AZURE_OPENAI_API_KEY=your_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4-turbo

# Supabase
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here

# Optional (defaults provided)
SIMILARITY_THRESHOLD=0.35
HIGH_THRESHOLD=0.15
MID_THRESHOLD=0.25
TOP_K=5
```

### 3. Run Supabase Migrations
Execute in Supabase SQL Editor:
```sql
-- Copy entire contents of: migrations/001_init_schema.sql
-- Execute in Supabase → SQL Editor → New Query
```

Verify pgvector:
```sql
SELECT * FROM pg_extension WHERE extname = 'vector';
-- Should return 1 row
```

### 4. Start Backend Server
```bash
cd backend
uvicorn main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### 5. Verify Health Check
```bash
curl http://localhost:8000/health
# Response: {"status": "ok"}

curl http://localhost:8000/health/db
# Response: {"status": "ok", "database": "connected", "tables": {...}}
```

---

## 🧪 Testing Phase 2 RAG Pipeline

### Run Full Test Suite
```bash
python test_phase2_rag.py
```

Expected output (all tests should pass ✅):

```
======================================================================
PHASE 2: RAG PIPELINE VERIFICATION
======================================================================

--- 1. Embedding Module ---
✅ Azure OpenAI embedding — works (dimension 1536)

--- 2. Confidence Scoring ---
✅ Confidence band: distance=0.10 → High (expected High)
✅ Confidence band: distance=0.20 → Medium (expected Medium)
✅ Confidence band: distance=0.30 → Low (expected Low)

--- 3. Refusal Format ---
✅ Refusal format — exact match: 'Not found in your notes for Physics'
✅ Refusal detection — correctly identifies refusal
✅ Refusal detection — correctly identifies non-refusal

--- 4. Subject Creation ---
✅ Created subject 'Physics' → 550e8400-e29b-41d4-a716-446655440000
✅ Created subject 'Chemistry' → 660f9511-f39c-52e5-b827-557766551111
✅ Created subject 'Mathematics' → 770g0622-g40d-63f6-c938-668877662222

--- 5. Retrieval Isolation ---
✅ Retrieval for Physics — 0 chunks (top_k≤5)
✅ Retrieval for Chemistry — 0 chunks (top_k≤5)
✅ top_k constraint enforced (count=0≤5)

--- 6. Chat Endpoint Schema ---
✅ /chat schema — has all required fields
✅ Confidence enum — valid value: Low

--- 7. Chat Validation ---
✅ /chat isolation — invalid subject_id → 404

--- 8. Refusal Format in Chat ---
✅ Refusal in /chat — exact format: 'Not found in your notes for RareSubject'

======================================================================
PHASE 2 VERIFICATION COMPLETE
======================================================================
```

---

## 🔍 Manual Testing with curl/Postman

### Create a Subject
```bash
curl -X POST http://localhost:8000/subjects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Physics"
  }'
```

Response:
```json
{
  "subject_id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Physics",
  "created_at": "2025-02-26T10:30:00.000Z"
}
```

### Ask a Question (No Data — Expect Refusal)
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "subject_id": "550e8400-e29b-41d4-a716-446655440000",
    "question": "What is Newtons first law?"
  }'
```

Response (refusal because no data uploaded):
```json
{
  "answer": "Not found in your notes for Physics",
  "citations": [],
  "confidence": "Low"
}
```

### Test Invalid Subject ID
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "subject_id": "00000000-0000-0000-0000-000000000000",
    "question": "Test?"
  }'
```

Expected response:
```
Status: 404 Not Found
{
  "detail": "subject_id not found"
}
```

### Test Missing Fields
```bash
# Missing question
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "subject_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

Expected response:
```
Status: 422 Unprocessable Entity
```

---

## 📊 Testing Scenarios

### Scenario 1: Refusal (No Data)
```
Setup: Create subject (no files uploaded)
Action: Ask any question
Expected: Refusal with exact format
Validate:
  ✅ answer == "Not found in your notes for {subject_name}"
  ✅ citations == []
  ✅ confidence == "Low"
```

### Scenario 2: Subject Isolation
```
Setup: Create 2 subjects (Physics, Chemistry)
Action: 
  1. Query Physics with "What is photosynthesis?" (biology-related)
  2. Query Chemistry with "What is gravity?" (physics-related)
Expected:
  ✅ Physics query returns refusal (gravity not in notes)
  ✅ Chemistry query returns refusal (photosynthesis not in notes)
  ✅ No cross-subject context leakage
```

### Scenario 3: Schema Validation
```
Setup: Create subject
Action: Send request with invalid UUID format
Expected:
  ✅ Status 422 (Pydantic validation error)
  ✅ Error details show field and reason
```

### Scenario 4: Max Subjects
```
Setup: Create 3 subjects successfully
Action: Try to create 4th subject
Expected:
  ✅ Status 400 (max 3 subjects enforced)
  ✅ Error message: "max subjects reached"
```

---

## 🐛 Debugging Tips

### Check Azure Connection
```python
from app.embedding import embed_text
embedding = embed_text("test")
print(len(embedding))  # Should be 1536
```

### Check Supabase Connection
```python
from app.database import get_supabase_client
client = get_supabase_client()
response = client.table("subjects").select("*").limit(1).execute()
print(response.data)
```

### Check Retrieval
```python
from uuid import UUID
from app.retrieval import retrieve_chunks

subject_id = UUID("550e8400-e29b-41d4-a716-446655440000")
result = retrieve_chunks(subject_id, "test question")
print(f"Chunks: {len(result.chunks)}")
print(f"Has context: {result.has_sufficient_context}")
```

### Check Confidence Scoring
```python
from app.retrieval import compute_confidence
from app.schemas.chat import Confidence

conf = compute_confidence(0.10)  # Should be HIGH
print(conf == Confidence.HIGH)  # True
```

---

## 📋 Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `AZURE_OPENAI_API_KEY not found` | Missing env var | Check .env file, ensure AZURE_OPENAI_API_KEY is set |
| `Supabase connection failed` | Missing URL/key | Check SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env |
| `Embedding dimension mismatch` | Wrong model | Verify AZURE_OPENAI_EMBEDDING_DEPLOYMENT = "text-embedding-3-small" |
| `pgvector extension not found` | Not enabled in Supabase | Run: `CREATE EXTENSION IF NOT EXISTS vector` in SQL Editor |
| `subject_id not found (404)` | Subject not created | Create subject first: POST /subjects |
| `Confidence enum invalid` | Wrong value format | Ensure response uses "High", "Medium", or "Low" (case-sensitive) |
| `RPC match_chunks not found` | Migration not run | Execute 001_init_schema.sql in Supabase SQL Editor |

---

## ✅ Validation Checklist

Before considering Phase 2 complete, verify:

- [ ] `python test_phase2_rag.py` passes all tests
- [ ] Health check responds: `/health` returns 200
- [ ] Database connected: `/health/db` shows all tables OK
- [ ] Subject creation works: Can create 3 subjects
- [ ] 4th subject rejected: Returns 400 error
- [ ] Chat refusal works: Empty data → refusal response
- [ ] Chat schema correct: Response has answer, citations, confidence
- [ ] Subject isolation: Different subjects don't share data
- [ ] Confidence enum: Only "High", "Medium", "Low" values
- [ ] Refusal format: Exact match to spec
- [ ] Invalid subject_id: Returns 404
- [ ] Missing fields: Returns 422
- [ ] Empty question: Returns 422

---

## 🎯 Success Indicators

Phase 2 is successfully implemented when:

1. ✅ All 10 Postman tests pass
2. ✅ test_phase2_rag.py shows all green checkmarks
3. ✅ Health checks pass
4. ✅ No database errors in logs
5. ✅ No Azure API errors
6. ✅ Refusal format exact as spec
7. ✅ Subject isolation enforced
8. ✅ Confidence scoring working
9. ✅ Citations generated correctly
10. ✅ Ready for frontend integration

---

## 📞 Support

For issues during Phase 2 testing:

1. Check logs: `uvicorn main:app --reload` shows detailed errors
2. Verify env vars: `echo $AZURE_OPENAI_API_KEY` (should not be empty)
3. Test Supabase: Query tables directly in SQL Editor
4. Test Azure: Use Azure SDK examples to verify credentials
5. Review docs: architecture.md, database.md, PHASE2_CHECKLIST.md

---

**Ready to test? Start with: `python test_phase2_rag.py`** 🚀

# architecture.md

Strictly aligned with:
- PRD.md :contentReference[oaicite:0]{index=0}
- plan.md :contentReference[oaicite:1]{index=1}
- api.rules.md :contentReference[oaicite:2]{index=2}
- database.rules.md :contentReference[oaicite:3]{index=3}
- prompt.rules.md :contentReference[oaicite:4]{index=4}
- scope.rules.md :contentReference[oaicite:5]{index=5}

No schema, contract, or feature deviations.

---

# 1. System Overview (High-Level Flow)

User → Frontend (Next.js) → FastAPI Backend →  
Supabase (Postgres + pgvector + Storage) →  
Azure OpenAI → Backend → Frontend → User

Core guarantees:
- Exactly 3 subjects enforced at application layer.
- subject_id mandatory in all ingestion and query paths.
- top_k = 5 strictly enforced.
- Similarity threshold enforced before answer generation.
- No cross-subject retrieval allowed.
- Exact refusal string format enforced.

---

# 2. End-to-End Request Lifecycle  
(Upload → Embed → Retrieve → Answer)

## 2.1 Upload

POST /upload or /ingest/youtube  
Required: subject_id

Flow:
1. Validate subject_id exists.
2. Store file in Supabase Storage.
3. Insert record in `documents`.
4. Extract text (PDF/OCR/Transcript).
5. Chunk content (500–800 tokens fixed).
6. Insert into `chunks` with:
   - subject_id
   - document_id
   - content
   - embedding (pgvector)
   - chunk_index (sequential)

No embeddings returned in response.

---

## 2.2 Chat Request

POST /chat  
Request:
{
  "subject_id": "uuid",
  "question": "string"
}

Flow:
1. Validate subject_id.
2. Embed question via Azure OpenAI.
3. Retrieve top_k = 5 from `chunks`:
   WHERE subject_id = :subject_id
   ORDER BY embedding <-> query_embedding
   LIMIT 5
4. Apply similarity threshold cutoff.
5. If no valid chunks → refusal.
6. Inject retrieved chunks into locked system prompt.
7. Generate answer.
8. Compute confidence from similarity bands.
9. Return strict ChatResponse schema.

---

# 3. RAG Pipeline Breakdown

## 3.1 Embedding Stage

- Azure OpenAI embedding model.
- Store embeddings in pgvector only.
- Fixed chunk size: 500–800 tokens.
- Embedding stored in `chunks.embedding`.

---

## 3.2 Retrieval Stage

Strict SQL structure:

SELECT *
FROM chunks
WHERE subject_id = :subject_id
ORDER BY embedding <-> :query_embedding
LIMIT 5;

Constraints:
- top_k = 5 (hardcoded).
- subject_id filter mandatory.
- Reject query if subject_id missing.
- Similarity threshold enforced before answer generation.

---

## 3.3 Generation Stage

System Prompt (LOCKED):

You are a strict academic assistant.  
Answer ONLY from provided context.  
If insufficient information, respond exactly:  
Not found in your notes for {subject_name}

Rules:
- No external knowledge.
- No speculative completion.
- No cross-subject content.
- Citations mandatory on success.
- Empty citations only on refusal.

---

# 4. Subject Isolation Mechanism

Isolation enforced at 3 layers:

## 4.1 Application Layer
- subject_id required in all endpoints.
- /chat and /study-mode reject missing subject_id.

## 4.2 Database Layer
- Foreign keys:
  Subject → Documents → Chunks
- Index on chunks(subject_id).
- Retrieval WHERE subject_id = :subject_id mandatory.
- No global similarity search allowed.

## 4.3 LLM Context Layer
- Only retrieved chunks injected.
- No external augmentation.
- No memory across subjects.

Result:
Zero cross-subject leakage.

---

# 5. Refusal Enforcement Logic

Refusal triggered if:

1. No chunks retrieved.
2. Top similarity score < threshold.
3. After threshold filtering, zero valid chunks.

Refusal string (exact):

Not found in your notes for {subject_name}

Rules:
- Exact casing.
- Exact punctuation.
- No quotes.
- citations = []
- confidence still required.

No partial answers allowed below threshold.

---

# 6. Confidence Scoring Logic

Confidence derived strictly from top similarity score.

Example band mapping (implementation constant):

- High   → similarity ≥ HIGH_THRESHOLD
- Medium → similarity between MID_THRESHOLD and HIGH_THRESHOLD
- Low    → similarity between THRESHOLD and MID_THRESHOLD

If similarity < THRESHOLD:
→ refusal (no answer generated).

Enum strictly:
High | Medium | Low

No additional labels allowed.

---

# 7. Study Mode Architecture

Endpoint: POST /study-mode  
Required: subject_id

Flow:
1. Perform identical retrieval pipeline as /chat.
2. top_k = 5.
3. Enforce similarity threshold.
4. If below threshold → refusal.
5. Inject context into generation prompt.
6. Generate:
   - Exactly 5 MCQs
   - Exactly 3 short answers

Each MCQ includes:
- question
- 4 options
- correct answer
- explanation
- citation (file_name, chunk_id, snippet)

Each short answer includes:
- question
- answer
- citation

No schema changes.
No wrapper objects.

---

# 8. Component Diagram (ASCII)

                ┌───────────────────────┐
                │        Frontend       │
                │  Next.js + shadcn/ui  │
                └────────────┬──────────┘
                             │
                             ▼
                ┌───────────────────────┐
                │        FastAPI       │
                │  Pydantic Schemas    │
                └────────────┬──────────┘
                             │
          ┌──────────────────┼──────────────────┐
          ▼                  ▼                  ▼
  ┌──────────────┐  ┌────────────────┐  ┌─────────────────┐
  │ Supabase DB  │  │ Supabase Store │  │ Azure OpenAI    │
  │ Postgres     │  │ Files          │  │ Embedding + LLM │
  │ pgvector     │  └────────────────┘  └─────────────────┘
  └──────────────┘

Retrieval strictly scoped by subject_id.

---

# 9. Technology Stack Summary

Frontend:
- Next.js 14
- TypeScript
- shadcn/ui
- TailwindCSS

Backend:
- FastAPI
- Pydantic
- Azure OpenAI SDK

Database:
- Supabase Postgres
- pgvector extension
- Supabase Storage

Deployment:
- Vercel (Frontend)
- Azure App Service (Backend)
- Supabase Hosted DB

No additional services introduced.

---

# 10. Failure Handling Strategy

## 10.1 Missing subject_id
→ 422 validation error (Pydantic).

## 10.2 No Chunks Found
→ Refusal string returned.

## 10.3 Similarity Below Threshold
→ Refusal string returned.

## 10.4 Azure Failure
→ Return 500 error.
No fallback to external knowledge.

## 10.5 Supabase Failure
→ Return 500 error.
No degraded mode.

## 10.6 Schema Drift
Blocked by:
- Pydantic strict models.
- Frozen API contract.
- Frozen DB schema.

---

# Non-Negotiable Constants

- Exactly 3 subjects.
- subject_id mandatory everywhere.
- top_k = 5.
- Similarity threshold enforced.
- No cross-subject retrieval.
- No external knowledge.
- Refusal string exact:
  Not found in your notes for {subject_name}
- Confidence enum fixed: High | Medium | Low.
- ChatResponse schema frozen.
- Study Mode output shape frozen.
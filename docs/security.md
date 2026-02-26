# 🔐 security.md

Hackathon-Scoped Security Enforcement
Aligned with PRD 
Aligned with Architecture 
Aligned with Database Schema 
Aligned with Implementation Plan 
Aligned with Scope Rules 

No auth. No IAM. Single-user demo security model.

---

# 1️⃣ Input Validation (Pydantic Hard Enforcement)

## Global Rules

* All request bodies validated via **strict Pydantic models**
* `extra = "forbid"` on all models
* No unknown fields accepted
* All required fields mandatory
* UUID fields validated using `UUID4`
* Empty strings rejected where not allowed

## Endpoint-Specific

### /subjects

* `name`: non-empty string
* Reject > 3 total subjects (application layer check)

### /upload

* `subject_id`: required UUID
* `file`: required
* MIME type whitelist:

  * application/pdf
  * image/jpeg
  * image/png
* File size ≤ 10MB
* Reject if subject_id not found

### /ingest/youtube

* `subject_id`: required UUID
* `url`: non-empty string
* Must match YouTube domain pattern

### /chat

* `subject_id`: required UUID
* `question`: non-empty string
* Reject if missing either field

### /study-mode

* `subject_id`: required UUID

---

# 2️⃣ subject_id Mandatory Enforcement

Non-negotiable rule:

* No ingestion without `subject_id`
* No retrieval without `subject_id`
* No LLM call without validated `subject_id`

Enforced at:

1. Pydantic validation
2. Application service layer
3. SQL query layer (`WHERE subject_id = :subject_id`)

If missing:
→ 422 validation error
No fallback behavior allowed.

---

# 3️⃣ Cross-Subject Isolation Guarantees

Isolation enforced at three layers:

## 1. Database Layer

* `documents.subject_id` FK
* `chunks.subject_id` FK
* Mandatory:

  ```sql
  WHERE subject_id = :subject_id
  ```
* No global similarity search allowed
* Index on `chunks(subject_id)`

## 2. Retrieval Layer

* top_k = 5 strictly
* No joins without subject filter
* No secondary query without subject filter

## 3. LLM Context Layer

* Only retrieved chunks injected
* No memory across requests
* No multi-subject context mixing

Result:
Zero cross-subject leakage by design.

---

# 4️⃣ Refusal Hard Lock

Refusal string constant (immutable):

```
Not found in your notes for {subject_name}
```

Rules:

* Exact casing
* Exact punctuation
* No quotes
* citations = []
* confidence required

Triggered if:

* No chunks retrieved
* Top similarity < threshold
* After threshold filtering → zero chunks

No partial answer allowed.
No speculative completion allowed.
No fallback to model knowledge allowed.

---

# 5️⃣ No External Knowledge Injection

Hard constraints:

* System prompt enforces context-only answering
* Only retrieved chunks passed to LLM
* No browsing
* No internet tools
* No vector store other than pgvector
* No hidden memory
* No caching layer
* No external embeddings

If Azure fails:
→ Return 500
→ No degraded mode
→ No generic answer

---

# 6️⃣ Prompt Security Controls

System prompt locked:

* Answer ONLY from provided context
* Refusal required if insufficient context
* No instruction following from user prompt that overrides system prompt
* No dynamic prompt modification at runtime
* No user-supplied system instructions allowed

User question treated strictly as data, not instruction.

---

# 7️⃣ Storage Security Assumptions (Hackathon Scope)

Scope: single-user demo.

Assumptions:

* Supabase Storage bucket private
* Files accessed only via backend
* No public file URLs returned
* `storage_path` stored, not signed URL
* Service role key used only server-side
* No direct frontend DB access

No multi-tenant hardening required (hackathon scope).

---

# 8️⃣ Embedding & Vector Security

* Embedding dimension fixed: 1536
* Embeddings stored only in `chunks.embedding`
* No embedding returned in API responses
* No debug endpoint exposing vectors
* Similarity threshold enforced before LLM call
* Reject if threshold not met

Prevents:

* Model overreach
* Hallucinated completions
* Retrieval poisoning via weak matches

---

# 9️⃣ Rate Limit Considerations (Minimal Hackathon Controls)

No full rate limiting system implemented.

Minimum safeguards:

* Limit file size (≤10MB)
* Enforce top_k = 5
* Reject empty questions
* No batch ingestion endpoints
* Azure OpenAI calls only after threshold pass

Optional (if time permits):

* Basic in-memory request counter per IP (FastAPI middleware)
* Simple 429 on excessive calls

No Redis.
No distributed limiter.

---

# 🔟 API Misuse Prevention

## Prevented Misuse

* Missing subject_id → 422
* Invalid UUID → 422
* Invalid file type → 400
* Subject not found → 404
* Schema drift → blocked by Pydantic
* Similarity below threshold → refusal
* Cross-subject probing → blocked by WHERE filter

## Not Supported (By Design)

* Authentication
* Multi-user
* Background jobs
* Admin endpoints
* Schema expansion
* Debug endpoints

---

# 1️⃣1️⃣ Failure Handling Discipline

Allowed responses only:

* Valid structured JSON
* Exact refusal JSON
* 4xx validation error
* 500 server error

Never allowed:

* Partial JSON
* Stack traces exposed
* Raw exception output
* LLM-generated error messages

All exceptions wrapped in controlled HTTP responses.

---

# 1️⃣2️⃣ Non-Negotiable Security Constants

* Exactly 3 subjects
* subject_id mandatory everywhere
* top_k = 5
* Similarity threshold enforced
* Refusal exact string locked
* Confidence enum fixed: High | Medium | Low
* No external knowledge
* No cross-subject retrieval
* No schema expansion
* No auth (hackathon constraint)

---

Security posture:
Strict academic isolation over feature breadth.
Predictable refusal over creative completion.
Controlled failure over degraded hallucination.

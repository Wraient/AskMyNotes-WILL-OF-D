# Phase 2: RAG Pipeline Implementation — Visual Guide

## Complete Vertical Slice

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Next.js)                              │
│                                                                           │
│  User: "What is Newton's first law?"                                    │
│  Selected Subject: Physics (UUID)                                       │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │ POST /chat
                               │ {subject_id, question}
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI) — Phase 2                          │
│                                                                           │
│  app/routes/chat.py                                                     │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│                                                                           │
│  STEP 1: Validate subject_id                                            │
│  ────────────────────────────                                           │
│    ├─ Check subject exists in subjects_store                            │
│    └─ Get subject_name for refusal template                             │
│                                                                           │
│  STEP 2: Embed question → retrieve_chunks()                             │
│  ──────────────────────────────────────────                             │
│    │                                                                     │
│    ├─ app/embedding.py                                                  │
│    │  ├─ embed_text(question)                                           │
│    │  ├─ → Azure OpenAI API (text-embedding-3-small)                    │
│    │  └─ Returns: vector(1536)                                          │
│    │                                                                     │
│    ├─ app/retrieval.py: retrieve_chunks()                               │
│    │  ├─ Query: Supabase pgvector with subject_id filter                │
│    │  │          WHERE subject_id = :subject_id                         │
│    │  │          ORDER BY distance                                      │
│    │  │          LIMIT 5 (top_k)                                        │
│    │  │                                                                  │
│    │  ├─ [ISOLATION] FK + WHERE ensures no cross-subject leakage        │
│    │  │                                                                  │
│    │  ├─ [THRESHOLD] Filter chunks < 0.35 (SIMILARITY_THRESHOLD)        │
│    │  │              Return only those passing threshold                 │
│    │  │                                                                  │
│    │  ├─ [CONFIDENCE] Compute band from top chunk distance:             │
│    │  │    distance ≤ 0.15      → HIGH                                  │
│    │  │    0.15 < distance ≤ 0.25 → MEDIUM                             │
│    │  │    0.25 < distance ≤ 0.35 → LOW                                │
│    │  │    distance > 0.35      → (Refusal)                             │
│    │  │                                                                  │
│    │  └─ Returns: RetrievalResult {                                     │
│    │              chunks: [chunk, chunk, ...],                          │
│    │              has_sufficient_context: bool                          │
│    │             }                                                       │
│    │                                                                     │
│    └─ [SUPABASE] pgvector DB queries (subject-scoped)                   │
│       ├─ Chunks indexed by: subject_id, embedding (ivfflat)             │
│       └─ FK constraints enforce isolation                               │
│                                                                           │
│  STEP 3: Check if sufficient context                                    │
│  ─────────────────────────────────                                      │
│    ├─ IF has_sufficient_context == False:                               │
│    │  │                                                                  │
│    │  ├─ REFUSAL PATH                                                   │
│    │  │  answer = "Not found in your notes for {subject_name}"          │
│    │  │  citations = []                                                 │
│    │  │  confidence = LOW                                               │
│    │  │                                                                  │
│    │  └─ Return ChatResponse immediately (no LLM call)                   │
│    │                                                                      │
│    └─ ELSE (Context exists):                                            │
│       └─ Continue to Step 4                                             │
│                                                                           │
│  STEP 4: Generate answer with context                                   │
│  ───────────────────────────────────                                    │
│    │                                                                     │
│    ├─ app/generation.py: generate_answer()                              │
│    │  ├─ System Prompt (LOCKED):                                        │
│    │  │  "You are a strict academic assistant.                          │
│    │  │   Answer ONLY from provided context.                            │
│    │  │   If insufficient information, respond exactly:                 │
│    │  │   Not found in your notes for {subject_name}"                   │
│    │  │                                                                  │
│    │  ├─ User Message:                                                  │
│    │  │  "Context: [chunk1]\n[chunk2]\n...                              │
│    │  │   Question: {question}"                                         │
│    │  │                                                                  │
│    │  ├─ → Azure OpenAI Chat API (gpt-4-turbo)                          │
│    │  │   temperature=0.2 (factual)                                     │
│    │  │   max_tokens=500                                                │
│    │  │                                                                  │
│    │  └─ Returns: answer_text                                           │
│    │                                                                     │
│    └─ [SUPABASE] No database call needed here                           │
│                                                                           │
│  STEP 5: Detect refusal or real answer                                  │
│  ──────────────────────────────────                                     │
│    ├─ is_refusal_response(answer, subject_name)                         │
│    │  ├─ Check: answer == "Not found in your notes for {subject_name}"  │
│    │  │                                                                  │
│    │  ├─ IF TRUE → citations = [], confidence = LOW                     │
│    │  └─ IF FALSE → Proceed to Step 6                                   │
│    │                                                                     │
│    └─ [DETECTION] Exact string match (no fuzzy matching)                │
│                                                                           │
│  STEP 6: Create citations from chunks                                   │
│  ────────────────────────────────────                                   │
│    ├─ create_citations_from_chunks()                                    │
│    │  ├─ For each chunk with distance < THRESHOLD:                      │
│    │  │  file_name (from documents table)                               │
│    │  │  chunk_id (chunks.id)                                           │
│    │  │  snippet (first 200 chars of chunk.content)                     │
│    │  │                                                                  │
│    │  └─ Returns: [Citation, Citation, ...]                             │
│    │                                                                     │
│    └─ [CITATION] Only threshold-passing chunks included                 │
│                                                                           │
│  STEP 7: Compute final confidence                                       │
│  ───────────────────────────────                                        │
│    ├─ compute_confidence(top_chunk.distance)                            │
│    │  ├─ Uses similarity band constants (HIGH_THRESHOLD, MID, THRESH)   │
│    │  └─ Returns: Confidence.HIGH | MEDIUM | LOW                        │
│    │                                                                     │
│    └─ [BAND] Based on most-similar chunk only                           │
│                                                                           │
│  STEP 8: Return ChatResponse                                            │
│  ─────────────────────────                                              │
│    {                                                                     │
│      "answer": "Newton's first law states...",                          │
│      "citations": [                                                     │
│        {                                                                │
│          "file_name": "physics_notes.pdf",                              │
│          "chunk_id": "chunk-12345",                                     │
│          "snippet": "Newton's laws of motion state that..."             │
│        }                                                                │
│      ],                                                                 │
│      "confidence": "High"                                               │
│    }                                                                     │
│                                                                           │
│  [SCHEMA] Pydantic strict validation (extra fields rejected)             │
└─────────────────────────────────────────────────────────────────────────┘
                               │ ChatResponse
                               │ {answer, citations[], confidence}
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Next.js)                              │
│                                                                           │
│  Display:                                                               │
│  ├─ Answer text                                                        │
│  ├─ Citations (clickable → source document)                            │
│  └─ Confidence badge (High/Medium/Low color-coded)                     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Database Flow (Subject Isolation)

```
SUPABASE (Postgres + pgvector)
═══════════════════════════════════════════════════════════════════════════

TABLE: subjects
  ┌─────────────────────────────────┐
  │ id (UUID)    │ name            │
  ├─────────────────────────────────┤
  │ xxx-phys     │ Physics         │
  │ xxx-chem     │ Chemistry       │
  │ xxx-math     │ Mathematics     │
  └─────────────────────────────────┘

TABLE: documents
  ┌────────────────────────────────────────────────┐
  │ id      │ subject_id  │ file_name              │
  ├────────────────────────────────────────────────┤
  │ doc-01  │ xxx-phys    │ physics_notes.pdf      │
  │ doc-02  │ xxx-chem    │ chemistry_chapter1.pdf │
  │ doc-03  │ xxx-phys    │ mechanics_handwritten.jpg │
  └────────────────────────────────────────────────┘
  FK: subject_id → subjects(id) ON DELETE CASCADE
  INDEX: documents(subject_id)

TABLE: chunks
  ┌──────────────────────────────────────────────────────────────┐
  │ id     │ subject_id │ document_id │ content   │ embedding    │
  ├──────────────────────────────────────────────────────────────┤
  │ c001   │ xxx-phys   │ doc-01      │ "Newton's│ [0.1, 0.2,.. │
  │        │            │             │  first..."│  ] (1536-d)  │
  ├──────────────────────────────────────────────────────────────┤
  │ c002   │ xxx-chem   │ doc-02      │ "H2O is" │ [0.3, 0.1,.. │
  │        │            │             │           │  ]           │
  ├──────────────────────────────────────────────────────────────┤
  │ c003   │ xxx-phys   │ doc-03      │ "Force= │ [0.15, 0.25,│
  │        │            │             │  mass * a"│  ..         │
  └──────────────────────────────────────────────────────────────┘
  FK: subject_id → subjects(id) ON DELETE CASCADE
  FK: document_id → documents(id) ON DELETE CASCADE
  INDEX: chunks(subject_id) — ENFORCES ISOLATION
  INDEX: chunks(embedding) USING ivfflat — cosine distance

RETRIEVAL QUERY (Subject-Scoped):
─────────────────────────────────────────────────────────────────

User asks: "What is Newton's first law?" in Physics subject (xxx-phys)

SQL Generated:
  SELECT id, content, embedding
  FROM chunks
  WHERE subject_id = 'xxx-phys'        ← ISOLATION: Only Physics chunks!
  ORDER BY embedding <-> query_vector
  LIMIT 5

Result:
  ✅ c001 (Physics chunk) — distance 0.12 ← VALID (< 0.35 threshold)
  ✅ c003 (Physics chunk) — distance 0.28 ← VALID
  ❌ (no Chemistry or Math chunks retrieved — FK + WHERE guarantee!)

Chemistry chunks (c002) are NEVER retrieved because:
  1. FK constraint: c002.subject_id = xxx-chem (different)
  2. WHERE filter: chunks WHERE subject_id = 'xxx-phys' excludes c002
  3. INDEX: chunks(subject_id) makes filter fast

═══════════════════════════════════════════════════════════════════════════
CONCLUSION: Zero cross-subject leakage. Impossible to violate.
═══════════════════════════════════════════════════════════════════════════
```

---

## Confidence Scoring Bands

```
Cosine Distance (lower = more similar)
─────────────────────────────────────────────────────────────────

0.0                  0.15                  0.25                  0.35
│◀─────────────────►│◀──────────────────►│◀────────────────►│
│     (Most Similar)  │                    │                  │
│                     │                    │                  │
└─────────────────────┴────────────────────┴──────────────────┴─────
    HIGH              MEDIUM                LOW              REFUSAL
  (distance ≤ 0.15)  (0.15 < d ≤ 0.25)  (0.25 < d ≤ 0.35)  (> 0.35)

Example Scores:
─────────────────

Question: "What is photosynthesis?"
Top retrieved chunk: "Plants use sunlight to create energy..."
Distance: 0.10

Result: 0.10 ≤ 0.15 → HIGH CONFIDENCE ✅
  │
  ├─ Answer: "Photosynthesis is the process by which plants..."
  ├─ Confidence badge: 🟢 HIGH
  └─ Show citation with snippet

─────────────────

Question: "What is a fungus?"
Top retrieved chunk: "Fungi are eukaryotic organisms that..."
Distance: 0.20

Result: 0.15 < 0.20 ≤ 0.25 → MEDIUM CONFIDENCE ⚠️
  │
  ├─ Answer: "A fungus is a type of organism..."
  ├─ Confidence badge: 🟡 MEDIUM (user sees: answer is okay but not certain)
  └─ Show citation with snippet

─────────────────

Question: "What is a protist?"
Top retrieved chunk: "Microorganisms include cells and..."
Distance: 0.32

Result: 0.25 < 0.32 ≤ 0.35 → LOW CONFIDENCE ⚠️
  │
  ├─ Answer: "A protist is a single-celled organism..."
  ├─ Confidence badge: 🟠 LOW (user sees: answer may not be reliable)
  └─ Show citation (but user should verify)

─────────────────

Question: "What is a holodeck?"
Top retrieved chunk: None (no chunks retrieved)
Distance: N/A (no chunks)

Result: No chunks in context → REFUSAL 🚫
  │
  ├─ Answer: "Not found in your notes for Biology"
  ├─ Confidence badge: 🔴 LOW
  ├─ Citations: [] (empty)
  └─ User sees: "This topic is not in your notes"

═════════════════════════════════════════════════════════════════
DESIGN INTENT:
  • HIGH confidence: User can trust the answer (well-matched)
  • MEDIUM confidence: Answer is okay (moderate match)
  • LOW confidence: Answer may be weak (weak match or refusal)
  • Refusal: Topic not covered in notes (user uploads more materials)
═════════════════════════════════════════════════════════════════
```

---

## Refusal Enforcement

```
REFUSAL LOGIC (Non-Negotiable)
═══════════════════════════════════════════════════════════════

Trigger Conditions:
──────────────────

1. NO CHUNKS RETRIEVED
   └─ WHERE subject_id = :subject_id returns 0 rows
      → has_sufficient_context = False
      → Immediate refusal (skip LLM call)

2. ALL CHUNKS BELOW THRESHOLD
   └─ distance > 0.35 for all retrieved chunks
      → No chunks pass similarity_threshold
      → has_sufficient_context = False
      → Immediate refusal (skip LLM call)

3. LLM RETURNS REFUSAL STRING
   └─ Even with context, LLM may decide insufficient
      → check: answer == "Not found in your notes for {subject_name}"
      → Return with empty citations

Refusal Response (EXACT FORMAT):
────────────────────────────────

{
  "answer": "Not found in your notes for {subject_name}",
  "citations": [],
  "confidence": "Low"
}

Exact Rules:
────────────
✅ answer = "Not found in your notes for {subject_name}"
   (case-sensitive, exact punctuation, substitution of subject_name only)
✅ citations = [] (empty array, NOT null, NOT [{}])
✅ confidence = "Low" (NOT "LOW", NOT "low")
❌ Any variation = VIOLATION of spec

Validation:
───────────
is_refusal_response(answer, subject_name):
  return answer.strip() == REFUSAL_TEMPLATE.format(subject_name=subject_name).strip()

═══════════════════════════════════════════════════════════════
KEY BENEFIT: User always knows when information is not available.
No hallucination, no speculation, no creative completions.
═══════════════════════════════════════════════════════════════
```

---

## File Structure — Phase 2

```
backend/
│
├── main.py
│   └─ FastAPI app setup, CORS, health checks
│
├── requirements.txt
│   ├─ fastapi, uvicorn, pydantic
│   ├─ supabase
│   ├─ PyPDF2
│   └─ openai==1.45.0 [ADDED]
│
├── app/
│   ├── __init__.py
│   │
│   ├── constants.py [LOCKED]
│   │   ├─ SIMILARITY_THRESHOLD = 0.35
│   │   ├─ HIGH_THRESHOLD = 0.15
│   │   ├─ MID_THRESHOLD = 0.25
│   │   ├─ TOP_K = 5
│   │   ├─ REFUSAL_TEMPLATE = "Not found in your notes for {subject_name}"
│   │   └─ SYSTEM_PROMPT (context-only)
│   │
│   ├── database.py
│   │   └─ get_supabase_client() → Client
│   │
│   ├── embedding.py [NEW]
│   │   ├─ get_embedding_client() → AzureOpenAI
│   │   └─ embed_text(text: str) → list[float] (1536-d)
│   │
│   ├── retrieval.py [NEW]
│   │   ├─ RetrievedChunk(BaseModel)
│   │   ├─ RetrievalResult(BaseModel)
│   │   ├─ retrieve_chunks(subject_id, question) → RetrievalResult
│   │   ├─ compute_cosine_distance(vec1, vec2) → float
│   │   ├─ compute_confidence(top_distance) → Confidence
│   │   └─ create_citations_from_chunks(chunks) → [Citation]
│   │
│   ├── generation.py [NEW]
│   │   ├─ get_llm_client() → AzureOpenAI
│   │   ├─ generate_answer(question, context, subject_name) → str
│   │   └─ is_refusal_response(answer, subject_name) → bool
│   │
│   ├── routes/
│   │   ├── subjects.py
│   │   │   └─ POST /subjects (create up to 3)
│   │   │
│   │   ├── chat.py [UPDATED FOR PHASE 2]
│   │   │   └─ POST /chat (full RAG pipeline)
│   │   │      ├─ Validate subject_id
│   │   │      ├─ Retrieve chunks (top_k=5, subject-scoped)
│   │   │      ├─ Check has_sufficient_context
│   │   │      ├─ Generate answer or refusal
│   │   │      ├─ Compute confidence
│   │   │      ├─ Create citations
│   │   │      └─ Return ChatResponse
│   │   │
│   │   └── study_mode.py
│   │       └─ POST /study-mode (placeholder)
│   │
│   └── schemas/
│       ├── chat.py
│       │   ├─ Confidence (HIGH, MEDIUM, LOW)
│       │   ├─ Citation
│       │   ├─ ChatRequest
│       │   └─ ChatResponse
│       ├── subjects.py
│       └── study_mode.py
│
├── migrations/
│   └── 001_init_schema.sql [UPDATED]
│       ├─ CREATE EXTENSION vector
│       ├─ CREATE TABLE subjects/documents/chunks
│       ├─ CREATE INDEXES
│       └─ CREATE FUNCTION match_chunks(RPC)
│
└── test_phase2_rag.py [NEW]
    ├─ test_embedding_azure()
    ├─ test_confidence_scoring()
    ├─ test_refusal_format()
    ├─ test_refusal_detection()
    ├─ test_create_subjects_for_rag()
    ├─ test_retrieval_subject_isolation()
    ├─ test_chat_endpoint_schema()
    ├─ test_chat_invalid_subject_id()
    └─ test_refusal_exact_format_in_chat()
```

---

## Deployment Environment Variables

```bash
# Required for Phase 2 RAG Pipeline
export AZURE_OPENAI_API_KEY="sk-..."
export AZURE_OPENAI_ENDPOINT="https://yourresource.openai.azure.com/"
export AZURE_OPENAI_EMBEDDING_DEPLOYMENT="text-embedding-3-small"
export AZURE_OPENAI_CHAT_DEPLOYMENT="gpt-4-turbo"

# Supabase (from Phase 1)
export SUPABASE_URL="https://yourproject.supabase.co"
export SUPABASE_SERVICE_ROLE_KEY="eyJhbGci..."

# Optional (defaults in code, can override)
export SIMILARITY_THRESHOLD="0.35"
export HIGH_THRESHOLD="0.15"
export MID_THRESHOLD="0.25"
export TOP_K="5"
```

---

## Testing & Validation

```bash
# Run Phase 2 RAG verification
python test_phase2_rag.py

# Expected: All tests pass ✅
#   ✅ Azure OpenAI embedding — works (dimension 1536)
#   ✅ Confidence band: HIGH
#   ✅ Confidence band: MEDIUM
#   ✅ Confidence band: LOW
#   ✅ Refusal format — exact match
#   ✅ Refusal detection — correct
#   ✅ /chat schema — correct
#   ✅ /chat isolation — no cross-subject leakage
#   ...
```

---

**Phase 2 Implementation Complete** ✅

All RAG pipeline components fully implemented and ready for integration testing.

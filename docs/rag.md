# rag.md

Strict RAG Enforcement Specification
Aligned with PRD 
Aligned with Architecture 
Aligned with Database Schema 
Aligned with API Contract 
Aligned with Prompt Rules 
Aligned with Implementation Plan 

Schema and behavior frozen. No deviations allowed.

---

# 1. Chunking Strategy

* Token size: **500–800 tokens**
* Hard lower bound: 500
* Hard upper bound: 800
* No overlap > 50 tokens
* Sequential `chunk_index` required
* Each chunk stored with:

  * `id`
  * `subject_id`
  * `document_id`
  * `content`
  * `embedding`
  * `chunk_index`
* No dynamic resizing
* No semantic chunk merging
* No cross-document chunks
* Chunking performed before embedding
* All chunks must belong to exactly one subject

Hard Constant:

* Chunk size: 500–800 tokens

---

# 2. Embedding Model

* Provider: Azure OpenAI
* Embedding dimension: **1536**
* Stored in: `chunks.embedding`
* Type: `vector(1536)`
* No alternative embedding models allowed
* Question embedding must use same model as chunk embedding
* No hybrid search
* No reranking model
* No sparse vectors

Hard Constant:

* Embedding dimension: 1536

---

# 3. Storage Strategy (pgvector)

Extension:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Table: `chunks`

```sql
embedding vector(1536) NOT NULL
```

Index:

```sql
CREATE INDEX chunks_embedding_idx
ON chunks
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

Distance operator:

```
<->   (cosine distance)
```

No additional vector columns allowed.
No global search allowed.

---

# 4. Retrieval Query Logic

Top_k = **5** (hardcoded)

Locked Query:

```sql
SELECT id,
       document_id,
       content,
       embedding <-> :query_embedding AS distance
FROM chunks
WHERE subject_id = :subject_id
ORDER BY embedding <-> :query_embedding
LIMIT 5;
```

Rules:

* subject_id filter mandatory
* Reject request if subject_id missing
* No joins across subjects
* No UNION
* No fallback retrieval
* No memory-based augmentation
* No cross-subject search

---

# 5. Similarity Threshold Logic

Distance metric: cosine distance

Application-layer enforcement:

```
IF no rows returned
    → refusal
IF top_result_distance > THRESHOLD
    → refusal
FILTER all chunks where distance <= THRESHOLD
IF filtered set empty
    → refusal
```

Hard constants (example implementation):

```
THRESHOLD = 0.35
MID_THRESHOLD = 0.25
HIGH_THRESHOLD = 0.15
```

No answer generation below threshold.
No partial answering.

---

# 6. Refusal Trigger Conditions

Refusal if ANY:

1. No chunks retrieved
2. Top similarity > THRESHOLD
3. All chunks filtered out after threshold
4. subject_id invalid
5. subject_id missing
6. Similarity computation failure

Exact refusal string:

```
Not found in your notes for {subject_name}
```

Rules:

* Exact casing
* No quotes
* No punctuation changes
* citations = []
* confidence = "Low"

No partial answers allowed.

---

# 7. Prompt Template (LOCKED – EXACT)

System Prompt:

```
You are a strict academic assistant.
Answer ONLY from provided context.
If insufficient information, respond exactly:
Not found in your notes for {subject_name}
```

Rules:

* Inject retrieved chunks as context
* No external knowledge
* No speculation
* No cross-subject data
* No prompt modification
* No creative tone
* No chain-of-thought exposure

---

# 8. Confidence Band Logic

Based on top_result_distance.

Mapping:

```
distance <= HIGH_THRESHOLD
    → High

HIGH_THRESHOLD < distance <= MID_THRESHOLD
    → Medium

MID_THRESHOLD < distance <= THRESHOLD
    → Low

distance > THRESHOLD
    → Refusal
```

Enum strictly:

```
High | Medium | Low
```

No additional labels.
Confidence always required.

---

# 9. No Cross-Subject Leakage Guarantee

Isolation enforced at:

### Application Layer

* subject_id required in all endpoints
* /chat and /study-mode reject missing subject_id

### Database Layer

* FK: documents.subject_id → subjects.id
* FK: chunks.subject_id → subjects.id
* Mandatory WHERE subject_id = :subject_id
* Index on chunks(subject_id)

### Retrieval Layer

* No global vector search
* No memory cache across subjects
* No conversation carryover across subjects

### LLM Context Layer

* Only filtered chunks injected
* No external context
* No hidden memory

Result:
Zero cross-subject retrieval.
Zero cross-subject injection.

---

# 10. Generation Pipeline (Strict Order)

1. Validate subject_id
2. Embed question
3. Retrieve top_k = 5
4. Apply similarity threshold
5. If fail → refusal
6. Inject context into locked prompt
7. Generate answer
8. Compute confidence
9. Attach citations
10. Return strict ChatResponse schema

No deviation allowed.

---

# 11. Hard Constants Summary

* Exactly 3 subjects
* subject_id mandatory everywhere
* Chunk size: 500–800 tokens
* Embedding dimension: 1536
* top_k = 5
* THRESHOLD enforced
* Refusal exact format:
  Not found in your notes for {subject_name}
* Confidence enum fixed: High | Medium | Low
* No external knowledge
* No cross-subject retrieval
* No schema expansion
* No partial answers below threshold

RAG enforcement frozen.

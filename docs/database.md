# database.md

Strict Schema Documentation
Aligned with PRD, plan, api contract, architecture, and database rules.
Frozen schema. No deviations.

---

## Source of Truth

* PRD → 
* Implementation Plan → 
* Architecture → 
* API Contract → 
* Database Rules → 

---

# 1. PostgreSQL Extensions

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

pgvector is mandatory.
Embeddings stored only in pgvector.

Embedding dimension (FIXED): **1536**

---

# 2. Table: subjects

## Columns

| Column     | Data Type   | Constraints |
| ---------- | ----------- | ----------- |
| id         | uuid        | PRIMARY KEY |
| name       | text        | NOT NULL    |
| created_at | timestamptz | NOT NULL    |

## Constraints

```sql
PRIMARY KEY (id)
```

## Indexes

```sql
CREATE UNIQUE INDEX subjects_pkey ON subjects(id);
```

## Foreign Keys

None.

## Cascade Behavior

None.

---

# 3. Table: documents

## Columns

| Column       | Data Type | Constraints |
| ------------ | --------- | ----------- |
| id           | uuid      | PRIMARY KEY |
| subject_id   | uuid      | NOT NULL    |
| file_name    | text      | NOT NULL    |
| type         | text      | NOT NULL    |
| storage_path | text      | NOT NULL    |

## Constraints

```sql
PRIMARY KEY (id)

FOREIGN KEY (subject_id)
REFERENCES subjects(id)
ON DELETE CASCADE
```

## Indexes

```sql
CREATE UNIQUE INDEX documents_pkey ON documents(id);
CREATE INDEX documents_subject_id_idx ON documents(subject_id);
```

## Foreign Keys

* subject_id → subjects(id)

## Cascade Behavior

* Deleting subject → deletes related documents.

---

# 4. Table: chunks

## Columns

| Column      | Data Type    | Constraints |
| ----------- | ------------ | ----------- |
| id          | uuid         | PRIMARY KEY |
| subject_id  | uuid         | NOT NULL    |
| document_id | uuid         | NOT NULL    |
| content     | text         | NOT NULL    |
| embedding   | vector(1536) | NOT NULL    |
| chunk_index | integer      | NOT NULL    |

## Constraints

```sql
PRIMARY KEY (id)

FOREIGN KEY (subject_id)
REFERENCES subjects(id)
ON DELETE CASCADE

FOREIGN KEY (document_id)
REFERENCES documents(id)
ON DELETE CASCADE
```

## Indexes

```sql
CREATE UNIQUE INDEX chunks_pkey ON chunks(id);

CREATE INDEX chunks_subject_id_idx 
ON chunks(subject_id);

CREATE INDEX chunks_document_id_idx 
ON chunks(document_id);

CREATE INDEX chunks_embedding_idx
ON chunks
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

## Foreign Keys

* subject_id → subjects(id)
* document_id → documents(id)

## Cascade Behavior

* Deleting subject → deletes chunks.
* Deleting document → deletes related chunks.

---

# 5. Relationship Diagram (ASCII)

```
subjects
   │
   │ 1 ────────────────∞
   ▼
documents
   │
   │ 1 ────────────────∞
   ▼
chunks
```

Strict hierarchy:

Subject → Documents → Chunks

No cross-subject joins allowed.

---

# 6. pgvector Usage

* Extension: vector
* Column: chunks.embedding
* Type: vector(1536)
* Distance operator: `<->`
* Similarity metric: cosine distance
* Index type: ivfflat
* Approximate nearest neighbor enabled

Embeddings stored only in chunks.embedding.

---

# 7. Retrieval Rules (Non-Negotiable)

* subject_id filter mandatory.
* top_k = 5.
* Similarity threshold enforced before answer generation.
* Reject query if subject_id missing.
* No global similarity search.

---

# 8. Top-K Retrieval Query (LOCKED)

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

---

# 9. Similarity Threshold Filtering

Application-layer enforcement:

```
IF top_result_distance > THRESHOLD
    → Refusal
ELSE
    → Proceed to generation
```

Only chunks within threshold are passed to LLM.

If zero chunks after threshold filtering → refusal.

---

# 10. Subject Isolation Enforcement

Isolation enforced at database level:

* documents.subject_id FK
* chunks.subject_id FK
* Mandatory WHERE subject_id = :subject_id
* Index on chunks(subject_id)
* No cross-subject retrieval allowed

---

# 11. Hard Constants

* Exactly 3 subjects (application layer enforced)
* Embedding dimension: 1536
* Chunk size: 500–800 tokens
* top_k: 5
* vector index: ivfflat
* No additional tables
* No additional columns
* No soft deletes
* No audit fields
* No versioning

---

Schema frozen.

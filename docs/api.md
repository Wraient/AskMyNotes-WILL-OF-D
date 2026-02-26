# api.md

Contract strictly aligned with:
- PRD.md
- plan.md
- api.rules.md
- architecture.md

Schema frozen. No deviations allowed.

---

# GLOBAL TYPES

## Citation (LOCKED)

```json
{
  "file_name": "string",
  "chunk_id": "string",
  "snippet": "string"
}
```

Rules:

- All fields required.
- Used in ChatResponse and Study Mode.
- No additional fields allowed.

---

## Confidence Enum (LOCKED)

Allowed values only:

```
High | Medium | Low
```

- Case-sensitive.
- No expansion allowed.

---

## Refusal Format (EXACT STRING)

```
Not found in your notes for {subject_name}
```

Rules:

- Exact casing.
- No quotes.
- No punctuation changes.
- citations must be `[]` on refusal.
- confidence still required.

---

# POST /subjects

## Purpose

Create a subject (max 3 total).

---

## Request JSON Schema

```json
{
  "name": "string"
}
```

Rules:

- name required.
- Non-empty string.

---

## Response JSON Schema

```json
{
  "subject_id": "uuid",
  "name": "string",
  "created_at": "datetime"
}
```

Rules:

- subject_id generated server-side.
- No additional fields.

---

## Validation Rules

- Maximum 3 subjects total.
- Unique subject_id (uuid).
- name cannot be empty.

---

## Error Cases

| Code | Reason |
|------|--------|
| 400  | More than 3 subjects attempted |
| 422  | Invalid or missing name |
| 500  | Server failure |

---

# POST /upload

## Purpose

Upload PDF or image and associate with subject.

---

## Request Schema (multipart/form-data)

Fields:

- `subject_id`: uuid (required)
- `file`: binary (PDF or image)

---

## Response JSON Schema

```json
{
  "document_id": "uuid",
  "file_name": "string",
  "type": "pdf | image",
  "subject_id": "uuid"
}
```

Rules:

- No embeddings returned.
- No transcript returned.
- No extra metadata.

---

## Validation Rules

- subject_id required.
- subject_id must exist.
- File must be PDF or image.
- File size ≤ 10MB.

---

## Error Cases

| Code | Reason |
|------|--------|
| 422  | Missing subject_id |
| 404  | subject_id not found |
| 400  | Invalid file type |
| 500  | Storage or processing failure |

---

# POST /ingest/youtube

## Purpose

Ingest YouTube transcript into subject.

---

## Request JSON Schema

```json
{
  "subject_id": "uuid",
  "url": "string"
}
```

Rules:

- url must be valid YouTube link.

---

## Response JSON Schema

```json
{
  "document_id": "uuid",
  "file_name": "string",
  "type": "youtube",
  "subject_id": "uuid"
}
```

Rules:

- Transcript not returned.
- No embeddings returned.
- No additional fields.

---

## Validation Rules

- subject_id required.
- subject_id must exist.
- url must be non-empty string.

---

## Error Cases

| Code | Reason |
|------|--------|
| 422  | Missing subject_id |
| 404  | subject_id not found |
| 400  | Invalid URL |
| 500  | Transcript extraction failure |

---

# POST /chat

## Purpose

Subject-scoped RAG question answering.

---

## ChatRequest (LOCKED)

```json
{
  "subject_id": "uuid",
  "question": "string"
}
```

Rules:

- Both fields required.
- question must be non-empty string.
- subject_id mandatory.

---

## ChatResponse (LOCKED)

```json
{
  "answer": "string",
  "citations": [
    {
      "file_name": "string",
      "chunk_id": "string",
      "snippet": "string"
    }
  ],
  "confidence": "High | Medium | Low"
}
```

Rules:

- citations required.
- citations empty array only on refusal.
- confidence always required.

---

## Validation Rules

- subject_id required.
- subject_id must exist.
- Retrieval strictly filtered by subject_id.
- top_k = 5 enforced.
- Similarity threshold enforced.
- No cross-subject retrieval.

---

## Error Cases

| Code | Reason |
|------|--------|
| 422  | Missing subject_id or question |
| 404  | subject_id not found |
| 500  | Embedding or LLM failure |

---

## Refusal Behavior

If no chunks found **OR** similarity below threshold:

```json
{
  "answer": "Not found in your notes for {subject_name}",
  "citations": [],
  "confidence": "Low"
}
```

> No partial answers allowed.

---

# POST /study-mode

## Purpose

Generate subject-scoped revision questions.

---

## Request JSON Schema

```json
{
  "subject_id": "uuid"
}
```

Rules:

- subject_id required.

---

## Response JSON Schema (LOCKED SHAPE)

```json
{
  "mcqs": [
    {
      "question": "string",
      "options": ["string", "string", "string", "string"],
      "correct_answer": "string",
      "explanation": "string",
      "citation": {
        "file_name": "string",
        "chunk_id": "string",
        "snippet": "string"
      }
    }
  ],
  "short_answers": [
    {
      "question": "string",
      "answer": "string",
      "citation": {
        "file_name": "string",
        "chunk_id": "string",
        "snippet": "string"
      }
    }
  ]
}
```

Rules:

- Exactly 5 mcqs.
- Exactly 3 short_answers.
- Each MCQ must include 4 options.
- Each item must include citation (same Citation schema).
- No wrapper objects.
- No additional fields.

---

## Validation Rules

- subject_id required.
- subject_id must exist.
- Retrieval identical to /chat.
- top_k = 5.
- Similarity threshold enforced.
- If below threshold → refusal string returned using ChatResponse schema instead of Study Mode schema.

---

## Error Cases

| Code | Reason |
|------|--------|
| 422  | Missing subject_id |
| 404  | subject_id not found |
| 500  | LLM or retrieval failure |

---

# NON-NEGOTIABLE CONTRACT RULES

- subject_id mandatory everywhere.
- No schema expansion.
- No envelope wrapping.
- No field renaming.
- No optional additions.
- Confidence enum fixed.
- Refusal string exact.
- ChatResponse schema frozen.
- Study Mode shape frozen.
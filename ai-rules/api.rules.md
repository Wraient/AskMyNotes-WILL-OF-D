# api.rules.md

Contract locked per PRD  and Implementation Plan 

---

## GLOBAL CONTRACT RULES

**DO**

* Enforce strict Pydantic schemas.
* Require `subject_id` in all subject-scoped endpoints.
* Return JSON only.
* Return `citations` array in all ChatResponse outputs.
* Allow empty `citations` only when refusal triggered.
* Use exact refusal string:
  `Not found in your notes for {subject_name}`
* Use confidence enum exactly: `High | Medium | Low`

**DO NOT**

* Add extra fields anywhere.
* Rename fields.
* Change casing.
* Wrap responses in `data`, `meta`, or envelopes.
* Expand confidence enum.
* Modify refusal string format.
* Return null instead of required fields.

---

## POST /subjects

**DO**

* Create subject with unique `subject_id` (uuid).
* Enforce max 3 subjects.

**DO NOT**

* Return additional metadata.
* Accept more than 3 subjects.

---

## POST /upload

**DO**

* Require `subject_id`.
* Accept PDF or image.
* Associate document with subject.

**DO NOT**

* Accept file without subject_id.
* Return embeddings in response.

---

## POST /ingest/youtube

**DO**

* Require `subject_id`.
* Accept YouTube URL string.
* Associate transcript with subject.

**DO NOT**

* Allow ingestion without subject_id.
* Return transcript text in response.

---

## POST /chat

### Request (STRICT)

```json
{
  "subject_id": "uuid",
  "question": "string"
}
```

### Response (STRICT)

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

**DO**

* Filter retrieval strictly by `subject_id`.
* Return refusal string in `answer` if no valid chunks.
* Return empty `citations` only on refusal.
* Always include `confidence`.

**DO NOT**

* Inject external knowledge.
* Omit `citations`.
* Modify schema shape.

---

## POST /study-mode

**DO**

* Require `subject_id`.
* Generate exactly 5 MCQs.
* Generate exactly 3 short answers.
* Each MCQ must include:

  * question
  * 4 options
  * correct answer
  * explanation
  * citation (same shape as ChatResponse citation)
* Each short answer must include:

  * question
  * answer
  * citation (same shape)

**DO NOT**

* Change ChatResponse schema.
* Introduce new top-level response wrapper.
* Omit citation in any generated question.

---

## ALLOWED INTERNAL CHANGES

* Refactor services.
* Improve validation.
* Add logging.
* Optimize retrieval.

Schema is frozen.

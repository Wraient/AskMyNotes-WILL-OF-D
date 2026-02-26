# 📘 AskMyNotes+

**Multi-Modal, Subject-Scoped Study Copilot**

> A disciplined academic assistant that answers strictly from your uploaded notes — not the internet.

---

## 1. Problem

Students increasingly rely on AI for studying. However, generic AI systems:

* Hallucinate information outside the syllabus
* Lack subject-level isolation
* Provide no citation transparency
* Ignore handwritten notes
* Cannot semantically query YouTube lectures
* Do not enforce strict refusal when context is missing

Academic reliability requires grounded, citation-backed answers — not creative guessing. 

---

## 2. Solution

AskMyNotes+ is a **strictly subject-scoped, multi-modal RAG system** that:

* Allows **exactly 3 subjects**
* Supports **PDFs, handwritten images (OCR), YouTube transcripts**
* Retrieves answers only from selected subject
* Shows **citation + snippet + confidence**
* Enforces exact refusal if unsupported 

It is designed for exam reliability, not conversational creativity.

---

## 3. Key Features

### ✅ Subject Discipline

* Exactly 3 subjects enforced
* `subject_id` mandatory in every endpoint

### 📂 Multi-Modal Ingestion

* PDF upload (< 10MB)
* Image OCR support
* YouTube transcript ingestion
* 500–800 token chunking
* Embeddings stored in pgvector (1536 dim)

### 🔎 Strict Subject-Scoped RAG

* Retrieval filtered by `subject_id`
* `top_k = 5` (hardcoded)
* Similarity threshold enforced
* No cross-subject leakage 

### 📊 Transparent Answers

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

Schema is frozen. No expansion allowed. 

### 📚 Study Mode

* 5 MCQs (with explanation + citation)
* 3 short answers (with citation)
* Same retrieval discipline as `/chat` 

---

## 4. Strict RAG Enforcement

This system is hallucination-resistant by design.

**System Prompt (Locked):** 

```
You are a strict academic assistant.
Answer ONLY from provided context.
If insufficient information, respond exactly:
Not found in your notes for {subject_name}
```

Enforcement Layers:

1. **Application Layer**

   * subject_id required everywhere
   * No request accepted without it

2. **Database Layer**

   * Mandatory `WHERE subject_id = :subject_id`
   * No global similarity search
   * pgvector ivfflat index 

3. **LLM Layer**

   * Only retrieved chunks injected
   * No external knowledge allowed
   * Empty citations on refusal

Hard Constants:

* top_k = 5
* Embedding dim = 1536
* Confidence enum: High | Medium | Low 

---

## 5. Architecture Overview

High-Level Flow:

```
User → Next.js Frontend → FastAPI Backend →
Supabase (Postgres + pgvector + Storage) →
Azure OpenAI → Backend → Frontend → User
```

Subject isolation enforced at all layers. 

### Retrieval Query (Locked)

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

## 6. Tech Stack

### Frontend

* Next.js 14 (App Router)
* TypeScript
* shadcn/ui
* TailwindCSS 

### Backend

* FastAPI
* Pydantic (strict schemas)
* Azure OpenAI SDK 

### Database

* Supabase Postgres
* pgvector extension
* Supabase Storage 

### Deployment

* Vercel (Frontend)
* Azure App Service (Backend)
* Supabase hosted DB 

---

## 7. Demo Flow

1. Create exactly 3 subjects
2. Upload PDF into Subject A
3. Ask subject-specific question
4. Show:

   * Answer
   * Citation card
   * Evidence snippet
   * Confidence badge
5. Ask out-of-scope question → Observe strict refusal
6. Switch to Study Mode → Generate MCQs + short answers

End-to-end latency target: < 6 seconds 

---

## 8. Refusal Example

When no valid chunks pass similarity threshold:

```json
{
  "answer": "Not found in your notes for Thermodynamics",
  "citations": [],
  "confidence": "Low"
}
```

Exact string required. No punctuation changes. 

---

## 9. How to Run Locally

### 1️⃣ Clone Repository

```
git clone <repo>
cd askmynotes-plus
```

### 2️⃣ Backend Setup

```
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### 3️⃣ Frontend Setup

```
cd frontend
npm install
npm run dev
```

### 4️⃣ Required Environment Variables

```
AZURE_OPENAI_API_KEY
AZURE_OPENAI_ENDPOINT
SUPABASE_URL
SUPABASE_SERVICE_ROLE_KEY
```

Defined in PRD deployment section. 

---

## 10. Deployment

Frontend:

* Deploy via Vercel (auto CI from GitHub)

Backend:

* Deploy to Azure App Service (Linux)

Database:

* Supabase hosted Postgres with pgvector enabled 

No additional services required.

---

## 11. Hackathon Constraints

* 8-hour build window
* Team of 5
* Feature freeze at Hour 6
* Exactly 3 subjects enforced
* Schema frozen
* No overengineering 

Definition of Done includes:

* Subject isolation verified
* Refusal exact format enforced
* Citation + snippet visible
* Study Mode working 

---

## 12. Future Scope

* Supabase Auth (multi-user)
* Subscription tiers
* Flashcard generation
* Weak-topic detection
* Institutional deployment
* Mobile app
* Analytics dashboard 

---

# 🏁 Summary

AskMyNotes+ is not a general chatbot.

It is a **strict academic assistant** that:

* Answers only from uploaded notes
* Enforces subject isolation
* Shows traceable citations
* Refuses unsupported queries
* Provides confidence scoring

Built for reliability.
Built for exams.
Built to prevent hallucination.

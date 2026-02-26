# Product Requirements Document (PRD)

# AskMyNotes+ – Multi-Modal, Subject-Scoped Study Copilot

---

## 1. Product Overview

AskMyNotes+ is a strictly subject-scoped, multi-modal AI study assistant that answers student questions only from their uploaded notes (PDFs, handwritten images, YouTube transcripts), provides citations and confidence scores, and refuses unsupported queries.

**One-line pitch:**

Students use AskMyNotes+ to get syllabus-bound, citation-backed answers from their own notes — not the internet.

**30-second elevator pitch:**

Students don’t need another creative chatbot — they need a disciplined academic assistant. AskMyNotes+ lets users upload PDFs, handwritten notes, and YouTube lectures into exactly three subjects. It answers questions strictly from selected subject notes, shows citations and evidence snippets, assigns a confidence score, and refuses when information is missing. It’s transparency-first AI built for exam reliability, not hallucination.

---

## 2. Problem Statement

Students increasingly rely on AI tools for studying, but generic AI systems provide broad internet-based answers that are often hallucinated, ungrounded, or misaligned with the student’s syllabus 
01._problem_statment_and_propos….

### Core Problems

- AI tools hallucinate or pull information outside syllabus
- No strict subject-level isolation
- No transparency in answer formation
- Handwritten notes are ignored
- YouTube lectures cannot be semantically queried
- No enforced refusal discipline
- Revision question generation lacks grounding

### Why This Matters

Without a grounded, citation-driven, refusal-enforced AI, academic reliability is compromised. Students lose trust, perform poorly in exams, and struggle to consolidate mixed-format learning materials 
01._problem_statment_and_propos….

**Problem Summary:**

Students need a disciplined AI study assistant that behaves like a subject-bound academic tutor — not a creative chatbot.

---

## 3. Proposed Solution

AskMyNotes+ is a strictly subject-scoped, multi-modal RAG system that:

- Allows exactly **3 subjects**
- Supports PDF, handwritten images (OCR), and YouTube links
- Retrieves answers only from selected subject index
- Provides citation + evidence snippet + confidence
- Enforces strict refusal if information not found 01._problem_statment_and_propos…

### Core System Behavior

1. User creates exactly 3 subjects.
2. Uploads notes (PDF / handwritten / YouTube link).
3. Backend:
    - OCR (images)
    - Transcript extraction (YouTube)
    - Chunking
    - Embedding via Azure OpenAI
    - Stored in Supabase pgvector with subject_id
4. User selects ONE subject.
5. Question → Subject-filtered retrieval.
6. Output includes:
    - Answer (context-bound)
    - File name + chunk reference
    - Evidence snippet
    - Confidence score
    - Strict refusal if insufficient context

### Study Mode

- Generate 5 MCQs (with answer + explanation + citation)
- Generate 3 short-answer questions (with citation)

### Twist (Phase 2)

Voice-based teacher mode:

- Speech-to-text input
- Same RAG enforcement
- Text-to-speech output
- Multi-turn context (subject-scoped)

---

## 4. Target Users

### Primary Users

- College students
- University students
- Competitive exam aspirants

### Secondary Users

- Learners using mixed study materials
- Students preparing for revision tests

### User Personas

**1. Engineering Student (Riya)**

Has PDF notes + handwritten class notes. Wants syllabus-only answers with citations.

**2. UPSC Aspirant (Arjun)**

Studies from YouTube lectures. Wants revision MCQs grounded in his content.

---

## 5. Goals & Success Metrics

### Hackathon Goals

- P0: Strict subject-scoped RAG working end-to-end
- P0: Citation + evidence + confidence visible
- P0: Refusal logic enforced
- P1: Study Mode working
- P1: Clean mobile-responsive UI
- P1: Voice demo if twist activated

### User Success Metrics

- Time to first answer < 30 seconds
- Refusal correctly triggered when no evidence
- MCQs generated with valid citations

### Technical Success Metrics

- Retrieval latency < 3s
- Azure OpenAI response < 5s
- Zero cross-subject leakage
- All answers traceable to stored chunks

---

## 6. Core Features (MVP Scope)

---

### Feature 1: Subject Creation (Exactly 3)

**Description:** User must create exactly 3 subjects.

**Why it matters:** Enforces academic discipline and hackathon constraint.

**Acceptance Criteria:**

- User cannot create more than 3 subjects.
- User cannot delete below 1 subject.
- Each subject has unique `subject_id`.
- All queries require selected subject_id.

---

### Feature 2: Multi-Modal Ingestion

**Description:** Upload PDF, handwritten images, YouTube links.

**Why it matters:** Students use mixed formats.

**Acceptance Criteria:**

- PDF < 10MB uploads to Supabase Storage.
- Image files processed via OCR.
- YouTube link extracts transcript.
- Text chunked (500–800 tokens).
- Embeddings stored with subject_id metadata.

---

### Feature 3: Subject-Scoped RAG Q&A

**Description:** Question answered only from selected subject context.

**Why it matters:** Prevents hallucination.

**Acceptance Criteria:**

- Retrieval filtered by subject_id.
- Top-k = 5 chunks retrieved.
- If similarity < threshold → refusal.
- System prompt enforces strict context-only answering.
- Output includes citation + snippet.

---

### Feature 4: Transparent Answer Output

**Description:** Structured AI response.

**Why it matters:** Builds trust.

**Acceptance Criteria:**

Response schema (Pydantic):

```
{
  "answer":"string",
  "citations": [
    {
      "file_name":"string",
      "chunk_id":"string",
      "snippet":"string"
    }
  ],
  "confidence":"High | Medium | Low"
}
```

- Confidence based on similarity score.
- Refusal message exact format:
    
    `Not found in your notes for [Subject]`
    

---

### Feature 5: Study Mode

**Description:** Generate MCQs + short answers.

**Acceptance Criteria:**

- 5 MCQs generated.
- Each MCQ includes:
    - Question
    - 4 options
    - Correct answer
    - Explanation
    - Citation
- 3 short answers with citation.

---

## 7. User Flow

1. User lands on homepage.
2. Creates exactly 3 subjects.
3. Uploads materials into subject.
4. Selects ONE subject.
5. Asks question.
6. Backend retrieves subject-filtered chunks.
7. Answer shown with:
    - Citation
    - Snippet
    - Confidence
8. Optional: Switch to Study Mode.
9. (Twist) Voice question → spoken response.

---

## 8. Technical Architecture

---

### 8.1 Frontend

- Framework: Next.js 14 (App Router)
- Language: TypeScript
- UI: shadcn/ui + TailwindCSS
- State: React Context + Server Actions
- API calls via fetch with typed interfaces

**Folder Structure**

```
app/
  dashboard/
  subject/[id]/
  study-mode/
components/
  chat/
  upload/
  study/
lib/
  api.ts
  types.ts
```

---

### 8.2 Backend

- FastAPI (Uvicorn)
- Pydantic strict schemas
- Azure OpenAI SDK
- Supabase (Postgres + pgvector + Storage)

### RAG Enforcement

- subject_id mandatory in query
- Similarity threshold cutoff
- If no chunks → refusal
- Prompt template:

```
You are a strict academic assistant.
Answer ONLY from provided context.
If insufficient information, respond exactly:
"Not found in your notes for {subject_name}"
```

---

### 8.3 Deployment

Frontend: Vercel

Backend: Azure App Service (Linux)

Database: Supabase hosted

Environment Variables:

- AZURE_OPENAI_API_KEY
- AZURE_OPENAI_ENDPOINT
- SUPABASE_URL
- SUPABASE_SERVICE_ROLE_KEY

CI/CD:

- GitHub → Vercel auto deploy
- Azure manual deploy (zip or container)

---

## 9. Database Schema (High-Level)

### subjects

- id (uuid)
- name (text)
- created_at

### documents

- id
- subject_id (fk)
- file_name
- type (pdf | image | youtube)
- storage_path

### chunks

- id
- subject_id (fk)
- document_id (fk)
- content (text)
- embedding (vector)
- chunk_index

Relationship:

- Subject → Documents → Chunks

---

## 10. API Design (High-Level)

### POST /subjects

Create subject

### POST /upload

Upload file

### POST /ingest/youtube

Extract transcript

### POST /chat

Input:

```
{
  "subject_id":"uuid",
  "question":"string"
}
```

### POST /study-mode

Generate MCQs + short answers

---

## 11. Non-Functional Requirements

### Performance

- Retrieval < 3s
- Total response < 6s

### Security

- No external knowledge injection
- Strict subject filter
- Input validation via Pydantic

### Scalability

- Single-user demo scope
- Ready for multi-tenant extension

### Mobile Responsiveness

- Fully responsive Tailwind layout
- Chat optimized for small screens

---

## 12. Constraints (Hackathon Reality)

- 8-hour build window
- Team of 5
- Must prioritize PDF ingestion first
- Freeze feature additions at Hour 6
- Avoid overengineering
- Focus on demo path

---

## 13. Future Scope (Post-Hackathon)

- Multi-user auth (Supabase Auth)
- 3 subjects (subscription tier)
- Flashcard generation
- Weak-topic detection
- Institutional deployment
- Mobile app
- Analytics dashboard

---

## 14. Risks & Mitigation

| Risk | Mitigation |
| --- | --- |
| Azure rate limits | Cache embeddings, reduce top-k |
| OCR inaccuracies | Allow PDF priority |
| YouTube transcript failure | Manual fallback |
| Hallucination leakage | Strict refusal + threshold |
| Time overrun | Freeze at Hour 6 |
# 🚀 AskMyNotes+ Implementation Plan
Milestone-Based | Role-Separated | AI-Controlled Execution

---

# 🧩 Phase 1: Core Setup & System Lock (Hour 0 – 2)

## 🧠 1️⃣ Backend / RAG Lead
- [x] Initialize FastAPI project
- [x] Define `ChatRequest` Pydantic schema
- [x] Define `ChatResponse` Pydantic schema
- [x] Define `Citation` Pydantic schema
- [x] Create stub endpoint: `POST /subjects`
- [x] Create stub endpoint: `POST /chat` (mock response)
- [x] Create stub endpoint: `POST /study-mode` (mock)
- [x] Implement refusal format constant: `Not found in your notes for {subject_name}`
- [x] Define similarity threshold constant (hardcoded)
- [x] Define prompt template (locked, not experimental)
- [x] Verify `/chat` returns mocked structured response matching PRD schema
- [x] Confirm no LLM calls yet

## 📂 2️⃣ Ingestion / Data Engineer
- [x] Setup Supabase project
- [x] Enable pgvector extension
- [x] Create `subjects` table
- [x] Create `documents` table
- [x] Create `chunks` table
- [x] Confirm schema matches PRD
- [x] Setup Supabase Storage bucket
- [x] Implement local PDF text extraction script
- [x] Verify Supabase connected to backend
- [x] Confirm no embedding yet

## 🎨 3️⃣ Frontend / UI Lead
- [ ] Setup Next.js 14 project
- [ ] Install shadcn/ui + Tailwind
- [ ] Create Dashboard page
- [ ] Create Subject creation UI (max 3 enforced client-side)
- [ ] Create Chat UI (static)
- [ ] Implement API client file (`lib/api.ts`)
- [ ] Integrate mock response
- [ ] Ensure mobile responsive base layout

## 🔗 4️⃣ Integration Engineer
- [ ] Define shared TypeScript types matching Pydantic schemas
- [ ] Connect frontend → backend `/chat`
- [ ] Handle loading state
- [ ] Handle refusal display state
- [ ] Wire environment variables
- [ ] Verify no console errors
- [ ] Confirm mock answer displayed

## 🎤 5️⃣ QA + Presentation Lead
- [ ] Write demo flow outline
- [ ] Define test case: Valid subject
- [ ] Define test case: No chunks case
- [ ] Define test case: Refusal case
- [ ] Define test case: Invalid subject_id
- [ ] Define test case: Empty question
- [ ] Draft 30-sec pitch
- [ ] Verify refusal format against PRD
- [ ] Create architecture slide skeleton

### 🔴 HARD CHECKPOINT – Hour 2
- [ ] Backend running
- [ ] Frontend connected
- [ ] Schema frozen
- [ ] API contract frozen

---

# 🧩 Phase 2: Vertical Slice Completion (Hour 2 – 4)

## 🧠 1️⃣ Backend / RAG Lead
- [ ] Implement embedding call (Azure OpenAI)
- [ ] Implement retrieval query with subject_id filter
- [ ] Set top_k = 5
- [ ] Implement similarity threshold cutoff
- [ ] Implement strict refusal logic (exact format)
- [ ] Compute confidence based on similarity bands
- [ ] Inject context into strict prompt
- [ ] Verify refusal working in exact format
- [ ] Verify no cross-subject leakage
- [ ] Confirm via Postman test

## 📂 2️⃣ Ingestion / Data Engineer
- [ ] Implement chunking (500–800 tokens fixed)
- [ ] Embed chunks
- [ ] Store embeddings in pgvector
- [ ] Store metadata: `subject_id`, `document_id`, `chunk_index`
- [ ] Validate cross-subject isolation manually
- [ ] Verify retrieval returns correct subject-only chunks

## 🎨 3️⃣ Frontend / UI Lead
- [ ] Display citations as expandable cards
- [ ] Display snippet in citation cards
- [ ] Display confidence badge
- [ ] Improve chat bubbles
- [ ] Add subject selector dropdown
- [ ] Verify real RAG answer visible

## 🔗 4️⃣ Integration Engineer
- [ ] Connect real `/chat` endpoint
- [ ] Handle refusal display UI
- [ ] Add retry button
- [ ] Validate subject_id is always sent
- [ ] Confirm no console errors
- [ ] Verify refusal UI is clean

## 🎤 5️⃣ QA + Presentation Lead
- [ ] Test missing context scenario
- [ ] Test cross-subject question scenario
- [ ] Test edge similarity cases
- [ ] Confirm latency < 6 seconds
- [ ] Update pitch to mention pgvector
- [ ] Update pitch to mention Azure OpenAI
- [ ] Update pitch to mention strict refusal
- [ ] Upload 3 clean demo PDFs
- [ ] Test refusal live
- [ ] Confirm demo path stable

### 🔴 HARD CHECKPOINT – Hour 4
- [ ] Upload → Ask → Citation → Confidence → Refusal flow complete

---

# 🧩 Phase 3: Feature Expansion – Study Mode (Hour 4 – 6)

## 🧠 Backend / RAG Lead
- [ ] Implement `/study-mode` endpoint
- [ ] Reuse retrieval pipeline for Study Mode
- [ ] Generate 5 MCQs with citations
- [ ] Generate 3 short answers with citations
- [ ] Confirm no new schema introduced
- [ ] Verify structured Study Mode response

## 📂 Ingestion Engineer
- [ ] Improve embedding batching
- [ ] Ensure ingestion performance is stable

## 🎨 Frontend / UI Lead
- [ ] Create Study Mode page
- [ ] Display MCQs cleanly
- [ ] Highlight correct answer
- [ ] Show citation per question

## 🔗 Integration Engineer
- [ ] Wire `/study-mode` endpoint
- [ ] Add loading state for Study Mode
- [ ] Add error state for Study Mode
- [ ] Confirm no API shape drift

## 🎤 QA + Presentation Lead
- [ ] Test citation presence in every MCQ
- [ ] Prepare comparison slide: Generic AI vs AskMyNotes+

### 🛑 FEATURE FREEZE – Hour 6
- [ ] Confirm no new features after this point

---

# 🧩 Phase 4: Twist Buffer (Hour 6 – 7)

- [ ] Identify minimal viable twist (e.g. Voice Mode)
- [ ] Confirm no schema changes required
- [ ] Confirm no architectural refactor required
- [ ] Confirm no new dependencies required
- [ ] Implement twist as extension layer only (e.g. wrap existing `/chat`)

---

# 🧩 Phase 5: Freeze & Polish (Hour 7 – 8)

## Backend
- [ ] Add basic logging
- [ ] Validate environment variables
- [ ] Final latency check

## Frontend
- [ ] Remove unused components
- [ ] Improve spacing
- [ ] Ensure mobile works

## Integration
- [ ] Test production endpoints
- [ ] Remove all console logs

## QA + Presentation
- [ ] Complete 3 full demo rehearsals
- [ ] Prepare backup recording
- [ ] Q&A prep: How refusal works
- [ ] Q&A prep: How subject isolation works
- [ ] Q&A prep: Why pgvector was chosen

---

# 🏁 Final Definition of Done

- [ ] Exactly 3 subjects enforced
- [ ] PDF ingestion working
- [ ] Embeddings stored in pgvector
- [ ] Subject-scoped retrieval verified
- [ ] Refusal exact format enforced
- [ ] Citation + snippet visible
- [ ] Confidence badge visible
- [ ] Study Mode working
- [ ] No cross-subject leakage
- [ ] Latency < 6 seconds
- [ ] Mobile responsive
- [ ] Demo rehearsed
- [ ] Backup recording ready
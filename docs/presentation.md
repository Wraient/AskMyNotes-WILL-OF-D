# 🚀 AskMyNotes+

## QA + Presentation Lead Deliverable

Milestone-Based \| Demo-Ready \| Judge-Optimized

------------------------------------------------------------------------

# 🧩 Demo Structure (3--4 Minutes)

## 🎬 1️⃣ Problem Framing (0:00 -- 0:30)

-   [ ] Open dashboard
-   [ ] Show exactly 3 subjects created
-   [ ] State core rule: System only answers from uploaded notes
-   [ ] Mention strict refusal enforcement

Talking Point: \> "This system eliminates hallucination using similarity
thresholds and subject-scoped retrieval."

------------------------------------------------------------------------

## 📂 2️⃣ Upload Context (0:30 -- 0:50)

-   [ ] Show uploaded PDF under Subject A
-   [ ] Mention chunk size (500--800 tokens)
-   [ ] Mention embeddings stored in pgvector
-   [ ] Mention subject_id filtering in database

------------------------------------------------------------------------

## 💬 3️⃣ Valid Retrieval Demo (0:50 -- 1:50)

-   [ ] Ask question present in document
-   [ ] Display structured answer
-   [ ] Show citation cards
-   [ ] Expand snippet preview
-   [ ] Show confidence badge

Explain: - Retrieval top_k = 5 - Threshold applied before generation -
Confidence derived from similarity band

------------------------------------------------------------------------

## 🚫 4️⃣ Refusal Demonstration (1:50 -- 2:30)

-   [ ] Ask unrelated question
-   [ ] Confirm exact refusal format:

Not found in your notes for {subject_name}

Rules: - No extra punctuation - No apology text - No additional
explanation

------------------------------------------------------------------------

## 🔄 5️⃣ Cross-Subject Isolation (2:30 -- 3:00)

-   [ ] Select Subject B
-   [ ] Ask Subject A question
-   [ ] Confirm refusal

Explain: \> "Retrieval query is filtered strictly by subject_id --- zero
cross-subject leakage."

------------------------------------------------------------------------

## 🎓 6️⃣ Study Mode Demo (3:00 -- 3:40)

-   [ ] Open Study Mode
-   [ ] Show 5 MCQs
-   [ ] Show 3 short answers
-   [ ] Show citation per question
-   [ ] Highlight correct answers

------------------------------------------------------------------------

# 🧪 Test Cases Checklist

## ✅ Valid Retrieval

-   [ ] Valid subject_id
-   [ ] Relevant question
-   [ ] Citations shown
-   [ ] Confidence badge visible

## 🚫 No Chunks Case

-   [ ] Subject exists
-   [ ] No PDFs uploaded
-   [ ] System returns refusal

## 🚫 Low Similarity Case

-   [ ] Question unrelated
-   [ ] Exact refusal format returned

## ⚠ Invalid subject_id

-   [ ] Returns 400 or 404
-   [ ] No LLM call triggered

## ⚠ Empty Question

-   [ ] Backend validation error (422)

------------------------------------------------------------------------

# 🏗 Architecture Slides Skeleton

## Slide 1 --- System Overview

Frontend (Next.js 14)\
↓\
FastAPI Backend\
↓\
Azure OpenAI (Embeddings + LLM)\
↓\
Supabase + pgvector\
↓\
Subject-filtered Retrieval

------------------------------------------------------------------------

## Slide 2 --- Retrieval Pipeline

1.  Question + subject_id received\
2.  Embedding generated\
3.  Similarity search (top_k = 5)\
4.  Threshold enforcement\
5.  If below threshold → Refusal\
6.  Else → Context injection → Structured Answer

------------------------------------------------------------------------

## Slide 3 --- Anti-Hallucination Controls

-   Hard similarity cutoff
-   Strict subject_id filtering
-   Locked prompt template
-   Deterministic refusal response

------------------------------------------------------------------------

## Slide 4 --- Why pgvector?

-   Open-source
-   SQL-level filtering
-   Cost-efficient
-   No external vector database dependency
-   Seamless Supabase integration

------------------------------------------------------------------------

## Slide 5 --- Confidence Logic

  Similarity Score   Confidence
  ------------------ ------------
  \> 0.85            High
  0.75--0.85         Medium
  \< 0.75            Low

------------------------------------------------------------------------

# 🎤 30-Second Pitch

AskMyNotes+ is a subject-isolated RAG system designed for academic
reliability.\
It strictly answers only from uploaded notes using pgvector retrieval
and Azure OpenAI generation.\
If similarity falls below threshold, the system refuses in a guaranteed
format.\
Every response includes citations, snippets, and a confidence score.\
This ensures auditability, subject isolation, and hallucination
resistance.

------------------------------------------------------------------------

# 🎯 Demo Stability Checklist

-   [ ] Backend running
-   [ ] Frontend connected
-   [ ] Real RAG answers verified
-   [ ] Refusal tested live
-   [ ] Study Mode tested
-   [ ] Latency \< 6 seconds
-   [ ] Internet stable
-   [ ] Backup recording ready

------------------------------------------------------------------------

# 🏁 Definition of Presentation Done

-   [ ] Upload → Ask → Citation → Confidence → Refusal flow stable
-   [ ] Cross-subject isolation verified
-   [ ] Study Mode working
-   [ ] All test cases validated
-   [ ] Rehearsed at least 3 times

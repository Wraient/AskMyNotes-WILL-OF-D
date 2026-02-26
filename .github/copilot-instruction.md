# Global Copilot Instructions

This repository is governed by:
- PRD.md → defines product behavior :contentReference[oaicite:0]{index=0}
- plan.md → defines execution plan & freeze checkpoints :contentReference[oaicite:1]{index=1}
- /ai-rules/ → defines locked contracts:
  - api.rules.md :contentReference[oaicite:2]{index=2}
  - database.rules.md :contentReference[oaicite:3]{index=3}
  - prompt.rules.md :contentReference[oaicite:4]{index=4}
  - scope.rules.md :contentReference[oaicite:5]{index=5}

If code conflicts with these files → FOLLOW THEM. Do not improvise.

---

## 1. Source of Truth

- PRD defines WHAT the system must do.
- plan defines HOW the hackathon execution is structured.
- /ai-rules/ defines NON-NEGOTIABLE contracts.
- If unclear → ask. Do not guess.

---

## 2. Scope Rules

- Implement ONLY features defined in PRD.
- Exactly 3 subjects allowed. Never more.
- No authentication.
- No multi-user system.
- No caching layer.
- No background jobs.
- Freeze new features after Hour 6.
- Do not expand requirements silently.

---

## 3. Database Rules (Supabase + pgvector)

- Tables allowed: subjects, documents, chunks only.
- Do not add columns.
- Do not rename fields.
- Do not change types.
- Do not create new tables.
- Always enforce subject_id foreign key relationships.
- Retrieval must always filter by subject_id.
- top_k = 5 strictly.
- Do not increase top_k.
- Do not allow cross-subject queries.

Schema is frozen.

---

## 4. API Rules (FastAPI + Pydantic)

- Follow exact request/response schemas.
- Do not add extra fields.
- Do not wrap responses in envelopes.
- Always return JSON only.
- Always include `citations` array.
- Confidence enum must be exactly: High | Medium | Low.
- Refusal string must be EXACT:
  Not found in your notes for {subject_name}
- Do not change casing or punctuation.

API contract is frozen.

---

## 5. RAG & Prompt Enforcement

- Always require subject_id.
- Always filter retrieval by subject_id.
- Refuse if no chunks retrieved.
- Refuse if similarity < threshold.
- Do not use external knowledge.
- Do not fabricate citations.
- Do not modify locked system prompt.
- Suppress chain-of-thought.

Ground answers strictly in retrieved chunks.

---

## 6. Frontend Guidelines (Next.js 14 + TS)

- Maintain TypeScript strict mode.
- Keep shared types aligned with backend schemas.
- Do not invent fields in client types.
- UI styling is flexible.
- Keep components simple and modular.
- Prioritize mobile responsiveness.
- No heavy abstractions.
- No unnecessary libraries.

---

## 7. Hackathon Optimization

- Prioritize working end-to-end flow:
  Upload → Ingest → Ask → Citation → Confidence → Refusal.
- Prefer simple implementations over “clean architecture”.
- Avoid premature refactoring.
- Do not overengineer.
- Stability > elegance.

---

## 8. Hallucination Guard

- If unsure → do not guess.
- If schema unclear → check /ai-rules/.
- If change affects schema or API → require confirmation.
- If request violates scope → refuse to implement.

Be strict. Be minimal. Protect contracts.
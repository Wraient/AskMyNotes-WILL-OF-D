/* ------------------------------------------------------------------ */
/*  AskMyNotes+ — Shared TypeScript Types                              */
/*  Aligned with frozen API contract (api.md / api.rules.md)           */
/* ------------------------------------------------------------------ */

// ---- API Schema Types (LOCKED) ----

/** Citation returned alongside every successful answer */
export interface Citation {
    file_name: string;
    chunk_id: string;
    snippet: string;
}

/** Confidence enum — fixed, no expansion allowed */
export type Confidence = "High" | "Medium" | "Low";

/** POST /chat — request body */
export interface ChatRequest {
    subject_id: string;
    question: string;
}

/** POST /chat — response body (LOCKED) */
export interface ChatResponse {
    answer: string;
    citations: Citation[];
    confidence: Confidence;
}

/** POST /subjects — request body */
export interface CreateSubjectRequest {
    name: string;
}

/** POST /subjects — response body */
export interface CreateSubjectResponse {
    subject_id: string;
    name: string;
    created_at: string;
}

/** POST /upload — response body */
export interface UploadResponse {
    document_id: string;
    file_name: string;
    type: "pdf" | "image";
    subject_id: string;
}

/** POST /ingest/youtube — request body */
export interface IngestYoutubeRequest {
    subject_id: string;
    url: string;
}

/** POST /ingest/youtube — response body */
export interface IngestYoutubeResponse {
    document_id: string;
    file_name: string;
    type: "youtube";
    subject_id: string;
}

/** MCQ item in study mode response */
export interface MCQ {
    question: string;
    options: [string, string, string, string];
    correct_answer: string;
    explanation: string;
    citation: Citation;
}

/** Short-answer item in study mode response */
export interface ShortAnswer {
    question: string;
    answer: string;
    citation: Citation;
}

/** POST /study-mode — response body (LOCKED SHAPE) */
export interface StudyModeResponse {
    mcqs: MCQ[];
    short_answers: ShortAnswer[];
}

// ---- Frontend-Only Types ----

/** A subject on the client side */
export interface Subject {
    id: string;
    name: string;
    files: File[];
}

/** A single chat message (user or assistant) */
export interface ChatMessage {
    id: string;
    role: "user" | "assistant";
    text: string;
    citations?: Citation[];
    confidence?: Confidence;
}

/** A chat session tied to one subject */
export interface ChatSession {
    id: string;
    subjectId: string;
    subjectName: string;
    title: string;
    messages: ChatMessage[];
}

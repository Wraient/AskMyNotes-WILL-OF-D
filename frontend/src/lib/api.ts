/* ------------------------------------------------------------------ */
/*  AskMyNotes+ — API Client                                           */
/*  Connected to real FastAPI backend.                                  */
/* ------------------------------------------------------------------ */

import type {
    ChatResponse,
    CreateSubjectResponse,
    UploadResponse,
    IngestYoutubeResponse,
    StudyModeResponse,
} from "./types";

/* ------------------------------------------------------------------ */
/*  Base URL                                                           */
/* ------------------------------------------------------------------ */

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

/* ------------------------------------------------------------------ */
/*  Helpers                                                            */
/* ------------------------------------------------------------------ */

async function apiFetch<T>(
    path: string,
    options: RequestInit = {}
): Promise<T> {
    const res = await fetch(`${API_BASE}${path}`, {
        ...options,
        headers: {
            ...(options.headers || {}),
        },
    });

    if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        const message = body?.detail || `API error: ${res.status}`;
        throw new Error(message);
    }

    return res.json() as Promise<T>;
}

/* ------------------------------------------------------------------ */
/*  GET /subjects                                                      */
/* ------------------------------------------------------------------ */

export async function fetchSubjects(): Promise<CreateSubjectResponse[]> {
    return apiFetch<CreateSubjectResponse[]>("/subjects");
}

/* ------------------------------------------------------------------ */
/*  POST /subjects                                                     */
/* ------------------------------------------------------------------ */

export async function createSubject(name: string): Promise<CreateSubjectResponse> {
    return apiFetch<CreateSubjectResponse>("/subjects", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name }),
    });
}

/* ------------------------------------------------------------------ */
/*  POST /upload                                                       */
/* ------------------------------------------------------------------ */

export async function uploadFile(
    subjectId: string,
    file: File
): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append("subject_id", subjectId);
    formData.append("file", file);

    return apiFetch<UploadResponse>("/upload", {
        method: "POST",
        body: formData,
    });
}

/* ------------------------------------------------------------------ */
/*  POST /ingest/youtube                                               */
/* ------------------------------------------------------------------ */

export async function ingestYoutube(
    subjectId: string,
    url: string
): Promise<IngestYoutubeResponse> {
    return apiFetch<IngestYoutubeResponse>("/ingest/youtube", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject_id: subjectId, url }),
    });
}

/* ------------------------------------------------------------------ */
/*  POST /chat                                                         */
/* ------------------------------------------------------------------ */

export async function sendChatMessage(
    subjectId: string,
    question: string
): Promise<ChatResponse> {
    return apiFetch<ChatResponse>("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject_id: subjectId, question }),
    });
}

/* ------------------------------------------------------------------ */
/*  POST /study-mode                                                   */
/* ------------------------------------------------------------------ */

export async function generateStudyMode(
    subjectId: string
): Promise<StudyModeResponse> {
    return apiFetch<StudyModeResponse>("/study-mode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject_id: subjectId }),
    });
}

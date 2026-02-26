"use client";

import React, { useState, useCallback, useRef, useEffect } from "react";
import { Sidebar, SidebarBody } from "@/components/ui/sidebar";
import { PlaceholdersAndVanishInput } from "@/components/ui/placeholders-and-vanish-input";
import { FileUpload } from "@/components/ui/file-upload";
import {
  IconPlus,
  IconMessageCircle,
  IconBook,
  IconX,
  IconMicrophone,
  IconChevronDown,
  IconChevronUp,
  IconMenu2,
  IconFileText,
  IconLoader2,
  IconCheck,
  IconAlertCircle,
} from "@tabler/icons-react";
import { motion, AnimatePresence } from "motion/react";
import { cn } from "@/lib/utils";
import {
  sendChatMessage,
  fetchSubjects,
  createSubject as apiCreateSubject,
  uploadFile as apiUploadFile,
} from "@/lib/api";
import type {
  Subject,
  ChatMessage,
  ChatSession,
  Citation,
  Confidence,
} from "@/lib/types";

/* ------------------------------------------------------------------ */
/*  Constants                                                          */
/* ------------------------------------------------------------------ */

const MAX_SUBJECTS = 3;

const PLACEHOLDERS = [
  "Ask anything from your notes…",
  "Explain the key concepts in chapter 3…",
  "Summarize the uploaded lecture…",
  "What are the main formulas?",
  "Generate practice questions…",
];

/* ------------------------------------------------------------------ */
/*  Confidence Badge Component                                         */
/* ------------------------------------------------------------------ */

function ConfidenceBadge({ confidence }: { confidence: Confidence }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide border",
        confidence === "High" && "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-500/10 dark:text-emerald-400 dark:border-emerald-500/20",
        confidence === "Medium" && "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-500/10 dark:text-amber-400 dark:border-amber-500/20",
        confidence === "Low" && "bg-red-50 text-red-700 border-red-200 dark:bg-red-500/10 dark:text-red-400 dark:border-red-500/20"
      )}
    >
      <span
        className={cn(
          "h-1.5 w-1.5 rounded-full",
          confidence === "High" && "bg-emerald-500 shadow-[0_0_4px_rgba(16,185,129,0.5)]",
          confidence === "Medium" && "bg-amber-500 shadow-[0_0_4px_rgba(245,158,11,0.5)]",
          confidence === "Low" && "bg-red-500 shadow-[0_0_4px_rgba(239,68,68,0.5)]"
        )}
      />
      {confidence} Match
    </span>
  );
}

/* ------------------------------------------------------------------ */
/*  Citation Card Component                                            */
/* ------------------------------------------------------------------ */

function CitationCard({ citation }: { citation: Citation }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <button
      onClick={() => setExpanded(!expanded)}
      className="w-full text-left rounded-xl border border-neutral-200 dark:border-neutral-800 bg-white dark:bg-neutral-900 px-3.5 py-2.5 transition-all hover:bg-neutral-50 dark:hover:bg-neutral-800/80 shadow-sm hover:shadow-md"
    >
      <div className="flex items-center gap-2.5">
        <div className="h-6 w-6 rounded-md bg-violet-100 dark:bg-violet-500/15 flex items-center justify-center shrink-0">
          <IconFileText className="h-3.5 w-3.5 text-violet-600 dark:text-violet-400" />
        </div>
        <span className="text-[13px] font-medium text-neutral-800 dark:text-neutral-200 truncate">
          {citation.file_name}
        </span>
        <span className="ml-auto flex items-center gap-1.5 text-[10px] font-medium text-neutral-400 bg-neutral-100 dark:bg-neutral-800 px-1.5 py-0.5 rounded-md">
          {citation.chunk_id}
          {expanded ? (
            <IconChevronUp className="h-3 w-3" />
          ) : (
            <IconChevronDown className="h-3 w-3" />
          )}
        </span>
      </div>
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2, ease: "easeInOut" }}
            className="overflow-hidden"
          >
            <div className="mt-3 relative">
              <div className="absolute left-0 top-0 bottom-0 w-[2px] bg-violet-200 dark:bg-violet-500/30 rounded-full" />
              <p className="text-[12px] leading-relaxed text-neutral-600 dark:text-neutral-400 pl-3">
                &ldquo;{citation.snippet}&rdquo;
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </button>
  );
}

/* ------------------------------------------------------------------ */
/*  Page                                                               */
/* ------------------------------------------------------------------ */

export default function Home() {
  // ---- subjects ----
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [activeSubjectId, setActiveSubjectId] = useState<string | null>(null);
  const [showAddSubjectInput, setShowAddSubjectInput] = useState(false);
  const [newSubjectName, setNewSubjectName] = useState("");

  // ---- chats ----
  const [chatSessions, setChatSessions] = useState<ChatSession[]>([]);
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // ---- file list expand ----
  const [filesExpanded, setFilesExpanded] = useState(true);

  // ---- sidebar ----
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);

  // ---- upload status ----
  const [uploadingFiles, setUploadingFiles] = useState<Set<string>>(new Set());
  const [uploadedFiles, setUploadedFiles] = useState<Set<string>>(new Set());
  const [uploadErrors, setUploadErrors] = useState<Map<string, string>>(new Map());

  // ---- ref for chat scroll ----
  const chatEndRef = useRef<HTMLDivElement>(null);

  // ---- derived ----
  const activeSubject = subjects.find((s) => s.id === activeSubjectId) ?? null;
  const activeChat =
    chatSessions.find((c) => c.id === activeChatId) ?? null;

  /* ---- Load subjects from backend on mount ---- */
  useEffect(() => {
    fetchSubjects()
      .then((data) => {
        const loaded: Subject[] = data.map((s) => ({
          id: s.subject_id,
          name: s.name,
          files: [],
        }));
        setSubjects(loaded);
        if (loaded.length > 0 && !activeSubjectId) {
          setActiveSubjectId(loaded[0].id);
        }
      })
      .catch((err) => console.error("Failed to load subjects:", err));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /* ---- handlers ---- */

  const handleAddSubject = useCallback(async () => {
    const name = newSubjectName.trim();
    if (!name || subjects.length >= MAX_SUBJECTS) return;
    try {
      const res = await apiCreateSubject(name);
      const newSubject: Subject = { id: res.subject_id, name: res.name, files: [] };
      setSubjects((prev) => [...prev, newSubject]);
      setActiveSubjectId(res.subject_id);
      setNewSubjectName("");
      setShowAddSubjectInput(false);
      setMobileSidebarOpen(false);
    } catch (err) {
      console.error("Failed to create subject:", err);
      alert(err instanceof Error ? err.message : "Failed to create subject");
    }
  }, [newSubjectName, subjects.length]);

  const handleSelectSubject = useCallback((id: string) => {
    setActiveSubjectId(id);
    setActiveChatId(null);
    setMobileSidebarOpen(false);
  }, []);

  const handleFileUpload = useCallback(
    async (newFiles: File[]) => {
      if (!activeSubjectId) return;

      // Add files to UI immediately
      setSubjects((prev) =>
        prev.map((s) =>
          s.id === activeSubjectId
            ? { ...s, files: [...s.files, ...newFiles] }
            : s
        )
      );

      // Upload each file to backend
      for (const file of newFiles) {
        const fileKey = `${activeSubjectId}-${file.name}-${file.size}`;
        setUploadingFiles((prev) => new Set(prev).add(fileKey));
        try {
          await apiUploadFile(activeSubjectId, file);
          setUploadedFiles((prev) => new Set(prev).add(fileKey));
        } catch (err) {
          const msg = err instanceof Error ? err.message : "Upload failed";
          setUploadErrors((prev) => new Map(prev).set(fileKey, msg));
          console.error(`Upload failed for ${file.name}:`, err);
        } finally {
          setUploadingFiles((prev) => {
            const next = new Set(prev);
            next.delete(fileKey);
            return next;
          });
        }
      }
    },
    [activeSubjectId]
  );

  const handleFileDelete = useCallback(
    (fileToDelete: File) => {
      if (!activeSubjectId) return;
      setSubjects((prev) =>
        prev.map((s) =>
          s.id === activeSubjectId
            ? { ...s, files: s.files.filter((f) => f !== fileToDelete) }
            : s
        )
      );
    },
    [activeSubjectId]
  );

  const handleNewChat = useCallback(() => {
    if (!activeSubject) return;
    const id = crypto.randomUUID();
    const session: ChatSession = {
      id,
      subjectId: activeSubject.id,
      subjectName: activeSubject.name,
      title: `${activeSubject.name} — New Chat`,
      messages: [],
    };
    setChatSessions((prev) => [session, ...prev]);
    setActiveChatId(id);
    setMobileSidebarOpen(false);
  }, [activeSubject]);

  const handleSendMessage = useCallback(
    async (e: React.FormEvent<HTMLFormElement>) => {
      e.preventDefault();
      if (!activeSubject || isLoading) return;

      // Extract input value from the form
      const form = e.currentTarget;
      const input = form.querySelector("input") as HTMLInputElement | null;
      const question = input?.value?.trim();
      if (!question) return;

      // If no active chat, create one
      let chatId = activeChatId;
      if (!chatId) {
        const id = crypto.randomUUID();
        const session: ChatSession = {
          id,
          subjectId: activeSubject.id,
          subjectName: activeSubject.name,
          title: `${activeSubject.name} — ${question.slice(0, 30)}${question.length > 30 ? "…" : ""}`,
          messages: [],
        };
        setChatSessions((prev) => [session, ...prev]);
        setActiveChatId(id);
        chatId = id;
      }

      // Add user message
      const userMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: "user",
        text: question,
      };

      setChatSessions((prev) =>
        prev.map((s) =>
          s.id === chatId
            ? { ...s, messages: [...s.messages, userMsg] }
            : s
        )
      );

      // Call mock API
      setIsLoading(true);
      try {
        const response = await sendChatMessage(activeSubject.id, question);

        const assistantMsg: ChatMessage = {
          id: crypto.randomUUID(),
          role: "assistant",
          text: response.answer,
          citations: response.citations,
          confidence: response.confidence,
        };

        setChatSessions((prev) =>
          prev.map((s) =>
            s.id === chatId
              ? { ...s, messages: [...s.messages, assistantMsg] }
              : s
          )
        );

        // Scroll to bottom
        setTimeout(() => {
          chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
        }, 100);
      } catch {
        const errorMsg: ChatMessage = {
          id: crypto.randomUUID(),
          role: "assistant",
          text: "Something went wrong. Please try again.",
        };
        setChatSessions((prev) =>
          prev.map((s) =>
            s.id === chatId
              ? { ...s, messages: [...s.messages, errorMsg] }
              : s
          )
        );
      } finally {
        setIsLoading(false);
      }
    },
    [activeSubject, activeChatId, isLoading]
  );

  /* ---- sidebar content (shared between desktop & mobile) ---- */

  const sidebarContent = (
    <div className="flex flex-col flex-1 overflow-y-auto overflow-x-hidden">
      {/* ---- Logo ---- */}
      <div className="flex items-center gap-2 px-2 mb-4">
        <div className="h-6 w-6 rounded-md bg-gradient-to-br from-violet-500 to-indigo-600 flex items-center justify-center">
          <IconBook className="h-3.5 w-3.5 text-white" />
        </div>
        <span className="text-base font-semibold text-neutral-900 dark:text-white tracking-tight">
          AskMyNotes+
        </span>
      </div>

      {/* ---- Add Subject ---- */}
      {!showAddSubjectInput ? (
        <button
          disabled={subjects.length >= MAX_SUBJECTS}
          onClick={() => setShowAddSubjectInput(true)}
          className={cn(
            "flex items-center gap-2 w-full rounded-lg px-3 py-2 text-sm font-medium",
            "text-neutral-600 dark:text-neutral-400",
            "hover:bg-neutral-100 dark:hover:bg-neutral-800",
            "disabled:opacity-40 disabled:cursor-not-allowed",
            "transition-colors duration-150"
          )}
        >
          <IconPlus className="h-4 w-4 shrink-0" />
          <span>
            Add Subject{" "}
            <span className="text-xs text-neutral-400">
              ({subjects.length}/{MAX_SUBJECTS})
            </span>
          </span>
        </button>
      ) : (
        <div className="flex items-center gap-1 px-2">
          <input
            autoFocus
            value={newSubjectName}
            onChange={(e) => setNewSubjectName(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") handleAddSubject();
              if (e.key === "Escape") setShowAddSubjectInput(false);
            }}
            placeholder="e.g. Physics"
            className="flex-1 rounded-md border border-neutral-300 dark:border-neutral-700 bg-white dark:bg-neutral-800 px-2.5 py-1.5 text-sm text-neutral-900 dark:text-white placeholder:text-neutral-400 focus:outline-none focus:ring-1 focus:ring-violet-500"
          />
          <button
            onClick={handleAddSubject}
            className="rounded-md bg-violet-600 px-2 py-1.5 text-xs font-medium text-white hover:bg-violet-700 transition-colors"
          >
            Add
          </button>
          <button
            onClick={() => {
              setShowAddSubjectInput(false);
              setNewSubjectName("");
            }}
            className="rounded-md p-1.5 text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 transition-colors"
          >
            <IconX className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {/* ---- Divider ---- */}
      <div className="my-3 mx-2 h-px bg-neutral-200 dark:bg-neutral-800" />

      {/* ---- Subjects Section ---- */}
      <p className="px-3 mb-1 text-[11px] font-semibold text-neutral-400 dark:text-neutral-500 uppercase tracking-wider">
        Subjects
      </p>
      <div className="flex flex-col gap-0.5">
        {subjects.map((subject) => (
          <button
            key={subject.id}
            onClick={() => handleSelectSubject(subject.id)}
            className={cn(
              "flex items-center gap-2 w-full rounded-lg px-3 py-2 text-sm transition-colors duration-100",
              activeSubjectId === subject.id
                ? "bg-violet-100 dark:bg-violet-500/15 text-violet-700 dark:text-violet-300 font-medium"
                : "text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800"
            )}
          >
            <IconBook className="h-4 w-4 shrink-0" />
            <span className="truncate">{subject.name}</span>
            <span className="ml-auto text-[10px] text-neutral-400 dark:text-neutral-500">
              {subject.files.length} files
            </span>
          </button>
        ))}
        {subjects.length === 0 && (
          <p className="px-3 py-2 text-xs text-neutral-400 dark:text-neutral-600 italic">
            No subjects yet
          </p>
        )}
      </div>

      {/* ---- Divider ---- */}
      <div className="my-3 mx-2 h-px bg-neutral-200 dark:bg-neutral-800" />

      {/* ---- New Chat ---- */}
      <button
        onClick={handleNewChat}
        disabled={!activeSubject}
        className={cn(
          "flex items-center gap-2 w-full rounded-lg px-3 py-2 text-sm font-medium",
          "text-neutral-600 dark:text-neutral-400",
          "hover:bg-neutral-100 dark:hover:bg-neutral-800",
          "disabled:opacity-40 disabled:cursor-not-allowed",
          "transition-colors duration-150"
        )}
      >
        <IconMessageCircle className="h-4 w-4 shrink-0" />
        <span>New Chat</span>
      </button>

      {/* ---- Chat History ---- */}
      <p className="px-3 mt-3 mb-1 text-[11px] font-semibold text-neutral-400 dark:text-neutral-500 uppercase tracking-wider">
        Chat History
      </p>
      <div className="flex flex-col gap-0.5">
        {chatSessions.map((session) => (
          <button
            key={session.id}
            onClick={() => {
              setActiveChatId(session.id);
              setActiveSubjectId(session.subjectId);
              setMobileSidebarOpen(false);
            }}
            className={cn(
              "flex items-center gap-2 w-full rounded-lg px-3 py-1.5 text-sm transition-colors duration-100 text-left",
              activeChatId === session.id
                ? "bg-neutral-200 dark:bg-neutral-800 text-neutral-900 dark:text-white font-medium"
                : "text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800"
            )}
          >
            <IconMessageCircle className="h-3.5 w-3.5 shrink-0" />
            <span className="truncate text-xs">{session.title}</span>
          </button>
        ))}
        {chatSessions.length === 0 && (
          <p className="px-3 py-2 text-xs text-neutral-400 dark:text-neutral-600 italic">
            No chats yet
          </p>
        )}
      </div>
    </div>
  );

  /* ---------------------------------------------------------------- */
  /*  Render                                                           */
  /* ---------------------------------------------------------------- */

  return (
    <div
      className={cn(
        "flex h-screen w-full overflow-hidden",
        "bg-white dark:bg-neutral-950"
      )}
    >
      {/* ============================================================ */}
      {/*  DESKTOP SIDEBAR                                              */}
      {/* ============================================================ */}
      <div className="hidden md:block">
        <Sidebar open={sidebarOpen} setOpen={setSidebarOpen} animate={false}>
          <SidebarBody
            className={cn(
              "flex flex-col h-full justify-between gap-0",
              "border-r border-neutral-200 dark:border-neutral-800",
              "bg-neutral-50 dark:bg-neutral-900 w-[260px] px-3 py-4"
            )}
          >
            {sidebarContent}
          </SidebarBody>
        </Sidebar>
      </div>

      {/* ============================================================ */}
      {/*  MOBILE SIDEBAR OVERLAY                                       */}
      {/* ============================================================ */}
      <AnimatePresence>
        {mobileSidebarOpen && (
          <>
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.2 }}
              className="fixed inset-0 z-40 bg-black/50 md:hidden"
              onClick={() => setMobileSidebarOpen(false)}
            />
            {/* Sidebar panel */}
            <motion.div
              initial={{ x: -280 }}
              animate={{ x: 0 }}
              exit={{ x: -280 }}
              transition={{ type: "spring", damping: 25, stiffness: 300 }}
              className="fixed inset-y-0 left-0 z-50 w-[260px] md:hidden"
            >
              <div
                className={cn(
                  "flex flex-col h-full",
                  "border-r border-neutral-200 dark:border-neutral-800",
                  "bg-neutral-50 dark:bg-neutral-900 px-3 py-4"
                )}
              >
                {/* Close button */}
                <div className="flex justify-end mb-2">
                  <button
                    onClick={() => setMobileSidebarOpen(false)}
                    className="rounded-md p-1.5 text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 transition-colors"
                  >
                    <IconX className="h-5 w-5" />
                  </button>
                </div>
                {sidebarContent}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* ============================================================ */}
      {/*  MAIN WORKSPACE                                               */}
      {/* ============================================================ */}
      <main className="flex-1 flex flex-col min-w-0 relative">
        {/* ---- Header / Subject Selector ---- */}
        <div className="sticky top-0 z-10 flex items-center justify-between px-4 py-3 border-b border-neutral-200 dark:border-neutral-800 bg-white/80 dark:bg-neutral-950/80 backdrop-blur-md">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileSidebarOpen(true)}
              className="md:hidden rounded-md p-1.5 text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors"
              aria-label="Open menu"
            >
              <IconMenu2 className="h-5 w-5" />
            </button>
            <div className="flex items-center gap-2">
              <div className="hidden md:flex h-6 w-6 rounded-md bg-gradient-to-br from-violet-500 to-indigo-600 items-center justify-center shadow-sm">
                <IconBook className="h-3.5 w-3.5 text-white" />
              </div>
              <span className="hidden md:block text-[15px] font-semibold text-neutral-900 dark:text-white tracking-tight">
                AskMyNotes+
              </span>
            </div>
          </div>

          {/* Subject Dropdown */}
          <div className="flex-1 flex justify-end items-center gap-3">
            {activeSubject && (
              <div className="hidden sm:flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-violet-100 dark:bg-violet-500/10 border border-violet-200 dark:border-violet-500/20">
                <div className="h-1.5 w-1.5 rounded-full bg-violet-500 animate-pulse" />
                <span className="text-[11px] font-medium text-violet-700 dark:text-violet-400">
                  {activeSubject.files.length} files indexed
                </span>
              </div>
            )}
            <div className="relative inline-flex items-center">
              <select
                className="appearance-none bg-neutral-100 dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-800 text-neutral-800 dark:text-neutral-200 text-sm font-medium rounded-lg px-3 py-1.5 pl-3 pr-8 focus:outline-none focus:ring-2 focus:ring-violet-500/50 cursor-pointer shadow-sm hover:bg-neutral-200/50 dark:hover:bg-neutral-800/80 transition-colors"
                value={activeSubjectId || ""}
                onChange={(e) => handleSelectSubject(e.target.value)}
              >
                <option value="" disabled>
                  Select a Subject
                </option>
                {subjects.map((sub) => (
                  <option key={sub.id} value={sub.id}>
                    📚 {sub.name}
                  </option>
                ))}
              </select>
              <IconChevronDown className="absolute right-2.5 h-3.5 w-3.5 text-neutral-500 pointer-events-none" />
            </div>
          </div>
        </div>

        {/* ---- Content area ---- */}
        <div className="flex-1 overflow-y-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="mx-auto max-w-3xl">
            {/* ---------- No subject selected ---------- */}
            {!activeSubject && (
              <div className="flex flex-col items-center justify-center h-full min-h-[60vh] text-center">
                <div className="rounded-2xl bg-neutral-100 dark:bg-neutral-900 p-6 mb-4">
                  <IconBook className="h-10 w-10 text-neutral-400 dark:text-neutral-500" />
                </div>
                <h2 className="text-xl font-semibold text-neutral-800 dark:text-neutral-200 mb-2">
                  Welcome to AskMyNotes+
                </h2>
                <p className="text-sm text-neutral-500 dark:text-neutral-400 max-w-sm">
                  Add a subject from the sidebar to get started. Upload your
                  notes and start asking questions.
                </p>
              </div>
            )}

            {/* ---------- Subject selected — show file upload area ---------- */}
            {activeSubject && !activeChat && (
              <div className="flex flex-col gap-6">
                {/* Subject header */}
                <div>
                  <h2 className="text-xl font-semibold text-neutral-900 dark:text-white">
                    {activeSubject.name}
                  </h2>
                  <p className="text-sm text-neutral-500 dark:text-neutral-400 mt-1">
                    Upload notes for this subject, then ask questions below.
                  </p>
                </div>

                {/* Uploaded files list */}
                {activeSubject.files.length > 0 && (
                  <div>
                    <button
                      onClick={() => setFilesExpanded(!filesExpanded)}
                      className="flex items-center gap-1.5 text-sm font-medium text-neutral-600 dark:text-neutral-300 mb-2 hover:text-neutral-900 dark:hover:text-white transition-colors"
                    >
                      {filesExpanded ? (
                        <IconChevronUp className="h-4 w-4" />
                      ) : (
                        <IconChevronDown className="h-4 w-4" />
                      )}
                      Uploaded Files ({activeSubject.files.length})
                    </button>
                    <AnimatePresence>
                      {filesExpanded && (
                        <motion.div
                          initial={{ height: 0, opacity: 0 }}
                          animate={{ height: "auto", opacity: 1 }}
                          exit={{ height: 0, opacity: 0 }}
                          transition={{ duration: 0.2 }}
                          className="overflow-hidden"
                        >
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                            {activeSubject.files.map((file, idx) => {
                              const fileKey = `${activeSubjectId}-${file.name}-${file.size}`;
                              const isUploading = uploadingFiles.has(fileKey);
                              const isUploaded = uploadedFiles.has(fileKey);
                              const uploadError = uploadErrors.get(fileKey);
                              return (
                                <div
                                  key={idx}
                                  className={cn(
                                    "flex items-center gap-3 rounded-lg border px-3 py-2.5 transition-colors",
                                    uploadError
                                      ? "border-red-300 dark:border-red-800 bg-red-50 dark:bg-red-900/20"
                                      : isUploaded
                                        ? "border-emerald-200 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-900/20"
                                        : "border-neutral-200 dark:border-neutral-800 bg-neutral-50 dark:bg-neutral-900"
                                  )}
                                >
                                  <div className="h-8 w-8 rounded-md bg-violet-100 dark:bg-violet-500/15 flex items-center justify-center shrink-0">
                                    <span className="text-[10px] font-bold text-violet-600 dark:text-violet-400 uppercase">
                                      {file.name.split(".").pop()}
                                    </span>
                                  </div>
                                  <div className="min-w-0 flex-1">
                                    <p className="text-sm text-neutral-800 dark:text-neutral-200 truncate">
                                      {file.name}
                                    </p>
                                    <p className="text-[11px] text-neutral-400">
                                      {(file.size / (1024 * 1024)).toFixed(2)} MB
                                    </p>
                                  </div>
                                  {/* Upload status icon */}
                                  <div className="shrink-0">
                                    {isUploading && (
                                      <IconLoader2 className="h-4 w-4 text-violet-500 animate-spin" />
                                    )}
                                    {isUploaded && !uploadError && (
                                      <IconCheck className="h-4 w-4 text-emerald-500" />
                                    )}
                                    {uploadError && (
                                      <div className="flex items-center gap-1" title={uploadError}>
                                        <IconAlertCircle className="h-4 w-4 text-red-500" />
                                      </div>
                                    )}
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                )}

                {/* Drag & drop upload area */}
                <div className="w-full max-w-3xl mx-auto border border-dashed border-neutral-300 dark:border-neutral-700 bg-white dark:bg-neutral-900/50 rounded-xl">
                  {/* We force FileUpload to re-mount/reset its internal state when subject changes by using a key */}
                  <FileUpload
                    key={activeSubject.id}
                    onChange={handleFileUpload}
                    onDelete={handleFileDelete}
                  />
                </div>
              </div>
            )}

            {/* ---------- Active chat ---------- */}
            {activeChat && (
              <div className="flex flex-col gap-4">
                {/* Chat header */}
                <div className="flex items-center justify-between">
                  <h2 className="text-lg font-semibold text-neutral-900 dark:text-white truncate">
                    {activeChat.title}
                  </h2>
                  <button
                    onClick={() => setActiveChatId(null)}
                    className="text-xs text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 transition-colors shrink-0 ml-2"
                  >
                    Back to files
                  </button>
                </div>

                {/* Chat messages */}
                <div className="flex flex-col gap-3">
                  {activeChat.messages.length === 0 && (
                    <div className="text-center py-16">
                      <p className="text-sm text-neutral-400 dark:text-neutral-500">
                        Ask a question about your {activeChat.subjectName} notes
                      </p>
                    </div>
                  )}
                  {activeChat.messages.map((msg) => (
                    <div key={msg.id} className={cn(
                      "flex flex-col mb-4",
                      msg.role === "user" ? "items-end" : "items-start"
                    )}>
                      {/* Role label */}
                      <div className={cn(
                        "text-[10px] font-semibold uppercase tracking-wider mb-1.5 px-1",
                        msg.role === "user"
                          ? "text-violet-400 dark:text-violet-500"
                          : "text-neutral-400 dark:text-neutral-500"
                      )}>
                        {msg.role === "user" ? "You" : "AskMyNotes+"}
                      </div>

                      <div
                        className={cn(
                          "px-4 py-3 text-[14px] leading-relaxed",
                          msg.role === "user"
                            ? "bg-gradient-to-br from-violet-600 to-indigo-600 text-white max-w-[85%] rounded-2xl rounded-tr-md shadow-lg shadow-violet-500/10"
                            : "bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-800 text-neutral-800 dark:text-neutral-200 max-w-[90%] rounded-2xl rounded-tl-md shadow-sm"
                        )}
                      >
                        <p className="whitespace-pre-wrap">
                          {msg.text}
                        </p>

                        {/* Confidence badge for assistant messages */}
                        {msg.role === "assistant" && msg.confidence && (
                          <div className="mt-3 pt-2.5 border-t border-neutral-100 dark:border-neutral-800 flex items-center gap-2">
                            <ConfidenceBadge confidence={msg.confidence} />
                          </div>
                        )}
                      </div>

                      {/* Citations for assistant messages */}
                      {msg.role === "assistant" &&
                        msg.citations &&
                        msg.citations.length > 0 && (
                          <div className="mt-2.5 max-w-[90%] w-full sm:w-[500px] space-y-2">
                            <div className="flex items-center gap-2 px-1">
                              <div className="h-px w-4 bg-neutral-200 dark:bg-neutral-800" />
                              <p className="text-[10px] font-bold text-neutral-400 dark:text-neutral-500 uppercase tracking-widest shrink-0">
                                📎 Sources ({msg.citations.length})
                              </p>
                              <div className="h-px flex-1 bg-neutral-200 dark:bg-neutral-800" />
                            </div>
                            <div className="flex flex-col gap-1.5">
                              {msg.citations.map((citation, idx) => (
                                <CitationCard key={idx} citation={citation} />
                              ))}
                            </div>
                          </div>
                        )}
                    </div>
                  ))}

                  {/* Loading indicator */}
                  {isLoading && (
                    <div className="mr-auto flex items-center gap-2 px-4 py-3 rounded-xl bg-neutral-100 dark:bg-neutral-800">
                      <IconLoader2 className="h-4 w-4 text-violet-500 animate-spin" />
                      <span className="text-sm text-neutral-500 dark:text-neutral-400">
                        Searching your notes…
                      </span>
                    </div>
                  )}

                  <div ref={chatEndRef} />
                </div>
              </div>
            )}
          </div>
        </div>

        {/* ---- Chat input (always visible when subject selected) ---- */}
        {activeSubject && (
          <div className="shrink-0 border-t border-neutral-200 dark:border-neutral-800 bg-white/80 dark:bg-neutral-950/80 backdrop-blur-md px-4 sm:px-6 lg:px-8 py-4">
            <div className="mx-auto max-w-3xl">
              <div className="flex items-center gap-2">
                <div className="flex-1">
                  <PlaceholdersAndVanishInput
                    placeholders={PLACEHOLDERS}
                    onChange={() => { }}
                    onSubmit={handleSendMessage}
                  />
                </div>
                <button
                  type="button"
                  className="shrink-0 rounded-full p-2.5 text-neutral-400 hover:text-violet-500 hover:bg-violet-50 dark:hover:bg-violet-500/10 transition-colors"
                  aria-label="Voice input"
                >
                  <IconMicrophone className="h-5 w-5" />
                </button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

"""
Constants — LOCKED.
Aligned with PRD, rag.md, architecture.md, prompt.rules.md, scope.rules.md.
No modifications allowed after freeze.
"""

# ---------------------------------------------------------------------------
# Refusal format constant (EXACT — do not modify wording, casing, punctuation)
# ---------------------------------------------------------------------------
REFUSAL_TEMPLATE = "Not found in your notes for {subject_name}"


# ---------------------------------------------------------------------------
# Similarity threshold constants (cosine distance — lower = more similar)
# Calibrated for text-embedding-3-small model distances.
# ---------------------------------------------------------------------------
SIMILARITY_THRESHOLD = 0.85   # Above this distance → refusal
MID_THRESHOLD = 0.75          # Between HIGH and this → Medium confidence
HIGH_THRESHOLD = 0.65         # At or below → High confidence

# Confidence mapping:
#   distance <= HIGH_THRESHOLD          → High
#   HIGH_THRESHOLD < distance <= MID    → Medium
#   MID_THRESHOLD < distance <= THRESH  → Low
#   distance > THRESHOLD                → Refusal (no answer)


# ---------------------------------------------------------------------------
# Retrieval constants
# ---------------------------------------------------------------------------
TOP_K = 5                     # Hardcoded — do not change
EMBEDDING_DIMENSION = 1536    # Azure OpenAI embedding dimension
CHUNK_SIZE_MIN = 500          # tokens — lower bound
CHUNK_SIZE_MAX = 800          # tokens — upper bound


# ---------------------------------------------------------------------------
# Subject constraints
# ---------------------------------------------------------------------------
MAX_SUBJECTS = 3              # Exactly 3 subjects allowed


# ---------------------------------------------------------------------------
# System prompt template (LOCKED — DO NOT MODIFY)
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a strict academic assistant.\n"
    "Answer ONLY from provided context.\n"
    "If insufficient information, respond exactly:\n"
    "Not found in your notes for {subject_name}"
)

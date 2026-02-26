"""
Text chunking module — splits extracted text into 500–800 token chunks.
Strictly aligned with rag.md, database.md, constants.py.

Phase 2: Chunking implementation.
- Hard bounds: 500–800 tokens per chunk.
- No overlap > 50 tokens.
- Sequential chunk_index required.
- No dynamic resizing.
- No semantic chunk merging.
- No cross-document chunks.
"""

import re

import tiktoken

from app.constants import CHUNK_SIZE_MAX, CHUNK_SIZE_MIN

# Use cl100k_base tokenizer (same family as Azure OpenAI models)
_ENCODING = tiktoken.get_encoding("cl100k_base")

# Overlap in tokens (≤ 50 per spec)
_OVERLAP_TOKENS = 50


def count_tokens(text: str) -> int:
    """Count the number of tokens in a text string."""
    return len(_ENCODING.encode(text))


def _split_into_sentences(text: str) -> list[str]:
    """
    Split text into sentences using regex.
    Preserves sentence boundaries for cleaner chunks.
    """
    # Split on sentence-ending punctuation followed by whitespace
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]


def chunk_text(text: str) -> list[str]:
    """
    Split text into chunks of 500–800 tokens.

    Strategy:
    1. Split text into sentences.
    2. Accumulate sentences until chunk reaches target range (500–800 tokens).
    3. If a single sentence exceeds 800 tokens, force-split at token boundary.
    4. Overlap of up to 50 tokens between consecutive chunks.

    Args:
        text: Raw extracted text to chunk.

    Returns:
        List of text chunks, each 500–800 tokens (best effort).
        Short documents may produce chunks < 500 tokens.

    Raises:
        ValueError: If text is empty.
    """
    if not text or not text.strip():
        raise ValueError("Cannot chunk empty text")

    sentences = _split_into_sentences(text)

    # If entire text is within range, return as single chunk
    total_tokens = count_tokens(text)
    if total_tokens <= CHUNK_SIZE_MAX:
        return [text.strip()]

    chunks: list[str] = []
    current_sentences: list[str] = []
    current_token_count = 0

    for sentence in sentences:
        sentence_tokens = count_tokens(sentence)

        # Handle oversized single sentence (> CHUNK_SIZE_MAX)
        if sentence_tokens > CHUNK_SIZE_MAX:
            # Flush current buffer first
            if current_sentences:
                chunks.append(" ".join(current_sentences))
                current_sentences = []
                current_token_count = 0

            # Force-split the long sentence at token boundaries
            force_chunks = _force_split_long_text(sentence)
            chunks.extend(force_chunks)
            continue

        # Check if adding this sentence would exceed max
        if current_token_count + sentence_tokens > CHUNK_SIZE_MAX:
            # We have enough — flush current chunk
            if current_sentences:
                chunk_text_str = " ".join(current_sentences)
                chunks.append(chunk_text_str)

                # Compute overlap: take last sentences that fit within overlap budget
                overlap_sentences: list[str] = []
                overlap_tokens = 0
                for s in reversed(current_sentences):
                    s_tokens = count_tokens(s)
                    if overlap_tokens + s_tokens <= _OVERLAP_TOKENS:
                        overlap_sentences.insert(0, s)
                        overlap_tokens += s_tokens
                    else:
                        break

                current_sentences = overlap_sentences.copy()
                current_token_count = overlap_tokens

        current_sentences.append(sentence)
        current_token_count += sentence_tokens

    # Flush remaining sentences
    if current_sentences:
        remaining_text = " ".join(current_sentences)
        remaining_tokens = count_tokens(remaining_text)

        # If remaining is too small and we have a previous chunk, merge with last
        if remaining_tokens < CHUNK_SIZE_MIN and chunks:
            last_chunk = chunks[-1]
            merged = last_chunk + " " + remaining_text
            merged_tokens = count_tokens(merged)

            if merged_tokens <= CHUNK_SIZE_MAX:
                chunks[-1] = merged
            else:
                # Can't merge, keep as separate small chunk
                chunks.append(remaining_text)
        else:
            chunks.append(remaining_text)

    return chunks


def _force_split_long_text(text: str) -> list[str]:
    """
    Force-split text that exceeds CHUNK_SIZE_MAX at token boundaries.

    Args:
        text: Oversized text to split.

    Returns:
        List of chunks, each ≤ CHUNK_SIZE_MAX tokens.
    """
    tokens = _ENCODING.encode(text)
    chunks = []
    start = 0

    while start < len(tokens):
        end = min(start + CHUNK_SIZE_MAX, len(tokens))
        chunk_tokens = tokens[start:end]
        chunk_text = _ENCODING.decode(chunk_tokens)
        chunks.append(chunk_text.strip())
        start = end

    return chunks

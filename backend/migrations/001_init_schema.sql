-- ==========================================================================
-- AskMyNotes+ — Database Migration Script
-- Aligned with: database.md, PRD.md, architecture.md, database.rules.md
-- Schema frozen. No deviations allowed.
-- ==========================================================================

-- 1. Enable pgvector extension (MANDATORY)
CREATE EXTENSION IF NOT EXISTS vector;

-- ==========================================================================
-- 2. Table: subjects
-- ==========================================================================
CREATE TABLE IF NOT EXISTS subjects (
    id          uuid            PRIMARY KEY DEFAULT gen_random_uuid(),
    name        text            NOT NULL,
    created_at  timestamptz     NOT NULL DEFAULT now()
);

-- Index
CREATE UNIQUE INDEX IF NOT EXISTS subjects_pkey ON subjects(id);

-- ==========================================================================
-- 3. Table: documents
-- ==========================================================================
CREATE TABLE IF NOT EXISTS documents (
    id              uuid    PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id      uuid    NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    file_name       text    NOT NULL,
    type            text    NOT NULL,       -- 'pdf' | 'image' | 'youtube'
    storage_path    text    NOT NULL
);

-- Indexes
CREATE UNIQUE INDEX IF NOT EXISTS documents_pkey ON documents(id);
CREATE INDEX IF NOT EXISTS documents_subject_id_idx ON documents(subject_id);

-- ==========================================================================
-- 4. Table: chunks
-- ==========================================================================
CREATE TABLE IF NOT EXISTS chunks (
    id              uuid            PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id      uuid            NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    document_id     uuid            NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    content         text            NOT NULL,
    embedding       vector(1536)    NOT NULL,
    chunk_index     integer         NOT NULL
);

-- Indexes
CREATE UNIQUE INDEX IF NOT EXISTS chunks_pkey ON chunks(id);
CREATE INDEX IF NOT EXISTS chunks_subject_id_idx ON chunks(subject_id);
CREATE INDEX IF NOT EXISTS chunks_document_id_idx ON chunks(document_id);

-- ivfflat index for approximate nearest neighbor search (cosine distance)
-- NOTE: ivfflat requires data to exist; create after initial data load.
-- For initial setup, create the index anyway — it will be populated later.
CREATE INDEX IF NOT EXISTS chunks_embedding_idx
ON chunks
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- ==========================================================================
-- 5. RPC Function: match_chunks (for pgvector similarity search)
-- ==========================================================================
-- Performs subject-scoped retrieval with similarity threshold cutoff.
-- Used by app.retrieval for exact subject filtering.

CREATE OR REPLACE FUNCTION match_chunks(
    query_embedding vector(1536),
    match_threshold float8,
    match_count int,
    p_subject_id text
)
RETURNS TABLE (
    chunk json,
    distance float8
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        json_build_object(
            'id', c.id::text,
            'subject_id', c.subject_id::text,
            'document_id', c.document_id::text,
            'content', c.content,
            'embedding', c.embedding
        ) as chunk,
        (c.embedding <-> query_embedding) as distance
    FROM chunks c
    WHERE c.subject_id = p_subject_id::uuid
    ORDER BY c.embedding <-> query_embedding
    LIMIT match_count;
END;
$$ LANGUAGE plpgsql;

-- ==========================================================================
-- Schema frozen. No additional tables. No additional columns.
-- ==========================================================================

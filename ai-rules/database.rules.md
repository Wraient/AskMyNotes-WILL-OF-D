# database.rules.md

## DO

* DO create table `subjects (id uuid PRIMARY KEY, name text NOT NULL, created_at timestamptz NOT NULL)`
* DO create table `documents (id uuid PRIMARY KEY, subject_id uuid NOT NULL REFERENCES subjects(id), file_name text NOT NULL, type text NOT NULL, storage_path text NOT NULL)`
* DO create table `chunks (id uuid PRIMARY KEY, subject_id uuid NOT NULL REFERENCES subjects(id), document_id uuid NOT NULL REFERENCES documents(id), content text NOT NULL, embedding vector NOT NULL, chunk_index integer NOT NULL)`
* DO enforce `subject_id` foreign key in `documents`
* DO enforce `subject_id` and `document_id` foreign keys in `chunks`
* DO enforce subject-scoped relationship: Subject → Documents → Chunks
* DO store embeddings using pgvector only
* DO create index on `chunks(subject_id)`
* DO create index on `chunks(document_id)`
* DO create ivfflat or hnsw index on `chunks.embedding`
* DO enforce fixed chunk size between 500–800 tokens during ingestion
* DO store `chunk_index` sequential per document
* DO enforce top_k retrieval = 5 in all similarity queries
* DO enforce mandatory `subject_id` filter in every retrieval query
* DO reject retrieval query without `subject_id`
* DO ensure similarity threshold cutoff before answer generation
* DO allow performance indexing optimizations
* DO allow use of migration tool for schema creation
* DO ensure single-tenant demo scope only
* DO enforce exactly three subjects at application layer
* DO ensure no cross-subject retrieval at query level

## DO NOT

* DO NOT create additional tables
* DO NOT add additional columns to `subjects`
* DO NOT add additional columns to `documents`
* DO NOT add additional columns to `chunks`
* DO NOT implement soft deletes
* DO NOT add `deleted_at`, `updated_at`, or audit columns
* DO NOT store embeddings outside pgvector
* DO NOT create global search index
* DO NOT allow cross-subject joins in retrieval
* DO NOT allow retrieval without subject filter
* DO NOT modify schema after freeze
* DO NOT introduce polymorphic or dynamic metadata columns
* DO NOT store raw files in database (use storage_path only)
* DO NOT change chunk size range
* DO NOT increase top_k beyond 5
* DO NOT implement global similarity search across subjects

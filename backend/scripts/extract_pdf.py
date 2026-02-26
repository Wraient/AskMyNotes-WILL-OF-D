"""
Local PDF text extraction script.

Extracts raw text from PDF files. No embedding — Phase 1 only.
Aligned with PRD, rag.md:
  - Chunk size: 500–800 tokens (prepared but not chunked here)
  - Text extraction only, embedding deferred to Phase 2.

Usage:
    python scripts/extract_pdf.py <path_to_pdf>
    python scripts/extract_pdf.py              # processes subjects/ folder

Phase 1: Text extraction only. No embeddings. No Supabase writes.
"""

import sys
from pathlib import Path

# Add backend root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.ingestion.pdf_extractor import extract_text_from_pdf, extract_text_from_txt


def process_file(file_path: Path) -> None:
    """Extract and display text from a single file."""
    print(f"\n📄 Processing: {file_path.name}")
    print("-" * 50)

    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        text = extract_text_from_pdf(str(file_path))
    elif suffix == ".txt":
        text = extract_text_from_txt(str(file_path))
    else:
        print(f"  ⚠️  Unsupported file type: {suffix}")
        return

    if not text.strip():
        print("  ⚠️  No text extracted.")
        return

    # Show stats
    word_count = len(text.split())
    char_count = len(text)
    print(f"  ✅ Extracted {word_count} words ({char_count} characters)")
    print(f"  📝 Preview (first 300 chars):")
    print(f"     {text[:300]}...")


def process_subjects_folder() -> None:
    """Process all files in the subjects/ directory."""
    subjects_dir = Path(__file__).resolve().parent.parent.parent / "subjects"

    if not subjects_dir.exists():
        print(f"❌ Subjects directory not found: {subjects_dir}")
        return

    print(f"📂 Scanning: {subjects_dir}")

    for subject_dir in sorted(subjects_dir.iterdir()):
        if not subject_dir.is_dir():
            continue
        if subject_dir.name == "links":
            continue  # Skip links folder

        print(f"\n{'=' * 60}")
        print(f"  📚 Subject: {subject_dir.name}")
        print(f"{'=' * 60}")

        for file_path in sorted(subject_dir.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in (".pdf", ".txt"):
                process_file(file_path)


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  AskMyNotes+ — PDF Text Extraction (Phase 1)")
    print("  No embeddings — extraction only")
    print("=" * 60)

    if len(sys.argv) > 1:
        # Process specific file
        file_path = Path(sys.argv[1])
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            sys.exit(1)
        process_file(file_path)
    else:
        # Process all subjects
        process_subjects_folder()

    print(f"\n{'=' * 60}")
    print("  ✅ Text extraction complete — no embeddings generated (Phase 1)")
    print(f"{'=' * 60}\n")

"""
PDF and text file extraction module.

Extracts raw text from PDF files using PyPDF2 and from plain text files.
Aligned with PRD: PDF < 10MB, text extraction for chunking pipeline.

Phase 1: Extraction only. No chunking. No embedding.
Chunking and embedding deferred to Phase 2.
"""

from pathlib import Path

from PyPDF2 import PdfReader


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all text from a PDF file.

    Args:
        file_path: Absolute or relative path to the PDF file.

    Returns:
        Concatenated text from all pages, separated by newlines.

    Raises:
        FileNotFoundError: If file does not exist.
        ValueError: If file is not a PDF.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {path.suffix}")

    reader = PdfReader(str(path))
    pages_text: list[str] = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages_text.append(text.strip())

    return "\n\n".join(pages_text)


def extract_text_from_txt(file_path: str) -> str:
    """
    Read all text from a plain text file.

    Args:
        file_path: Absolute or relative path to the text file.

    Returns:
        Full file content as a string.

    Raises:
        FileNotFoundError: If file does not exist.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Text file not found: {file_path}")

    return path.read_text(encoding="utf-8")


def extract_text(file_path: str) -> str:
    """
    Extract text from a file based on its extension.
    Supports: .pdf, .txt

    Args:
        file_path: Path to the file.

    Returns:
        Extracted text content.

    Raises:
        ValueError: If file type is unsupported.
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return extract_text_from_pdf(file_path)
    elif suffix == ".txt":
        return extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}. Supported: .pdf, .txt")

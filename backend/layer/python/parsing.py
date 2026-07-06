"""Resume text extraction — PDF and plain text, Lambda-friendly."""

import io
import re


def extract_text_from_pdf(data: bytes) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return "\n".join(pages)
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {e}") from e


def extract_text_from_docx(data: bytes) -> str:
    try:
        from docx import Document
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except Exception as e:
        raise ValueError(f"Failed to parse DOCX: {e}") from e


def extract_text(data: bytes, content_type: str, filename: str = "") -> str:
    """Extract plain text from resume bytes based on content type or filename."""
    ct = (content_type or "").lower()
    name = (filename or "").lower()

    if "pdf" in ct or name.endswith(".pdf"):
        return extract_text_from_pdf(data)
    if "word" in ct or "docx" in ct or name.endswith(".docx"):
        return extract_text_from_docx(data)
    if "text" in ct or name.endswith(".txt"):
        return data.decode("utf-8", errors="replace")

    # Fallback: try PDF, then plain text
    try:
        return extract_text_from_pdf(data)
    except ValueError:
        text = data.decode("utf-8", errors="replace")
        if len(text.strip()) < 10:
            raise ValueError("Unsupported file format. Use PDF, DOCX, or TXT.")
        return text

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import re

import docx2txt
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def extract_text_from_file(file_storage) -> str:
    filename = file_storage.filename or ""
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{extension or 'unknown'}'. "
            "Use .txt, .pdf, or .docx."
        )

    file_bytes = file_storage.read()
    file_storage.stream.seek(0)

    if extension == ".txt":
        return _normalize_extracted_text(file_bytes.decode("utf-8", errors="ignore").strip())

    if extension == ".pdf":
        return _normalize_extracted_text(_extract_pdf_text(file_bytes))

    if extension == ".docx":
        return _normalize_extracted_text(_extract_docx_text(file_bytes))

    return ""


def _extract_pdf_text(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def _extract_docx_text(file_bytes: bytes) -> str:
    temp_path = Path(__file__).resolve().parent / "_upload_tmp.docx"
    try:
        temp_path.write_bytes(file_bytes)
        return docx2txt.process(str(temp_path)).strip()
    finally:
        if temp_path.exists():
            temp_path.unlink()


def _normalize_extracted_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Collapse OCR/PDF output like "L i n k e d I n" into "LinkedIn".
    text = re.sub(r"(?<=\b\w)(?:\s+(?=\w\b))+", "", text)

    # Fix spaced email/domain patterns like "name @ g m a i l . c o m".
    text = re.sub(r"\s*@\s*", "@", text)
    text = re.sub(r"\s*\.\s*", ".", text)

    # Normalize long runs of spaces while preserving line structure.
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

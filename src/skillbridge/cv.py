
"""CV PDF to plain text, in memory only (nothing is written to disk)."""
import io
import re

from pypdf import PdfReader
from pypdf.errors import PdfReadError

MAX_PAGES = 10
MAX_CHARS = 20_000


def clean_text(text: str) -> str:
    """Squeeze spaces and blank lines; refuse empty text; cap the length."""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    if not text:
        raise ValueError("no text found in the PDF (scanned image CVs are not supported)")
    return text[:MAX_CHARS]


def pdf_to_text(data: bytes) -> str:
    """Extract and tidy the text of a PDF given as bytes."""
    try:
        reader = PdfReader(io.BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages[:MAX_PAGES]]
    except PdfReadError:
        raise ValueError("file is not a readable PDF") from None
    return clean_text("\n".join(pages))
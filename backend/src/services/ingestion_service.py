"""Extract -> clean -> chunk. Returns list of (page_number, text) page records and chunk dicts."""
import re

from ..utils.settings import settings
from .ocr_service import ocr_image_file, ocr_image_bytes

SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[^\S\n]+", " ", text)      # collapse spaces/tabs
    text = re.sub(r"\n\s*\n+", "\n\n", text)   # collapse blank lines
    return text.strip()


def split_text(text: str, size: int, overlap: int, seps=SEPARATORS) -> list[str]:
    """Recursive character splitter."""
    if len(text) <= size:
        return [text] if text.strip() else []
    sep = next((s for s in seps if s == "" or s in text), "")
    parts = text.split(sep) if sep else list(text)
    chunks, cur = [], ""
    for p in parts:
        piece = p if not sep else p + sep
        if len(piece) > size and sep:
            if cur.strip():
                chunks.append(cur)
                cur = ""
            chunks.extend(split_text(piece, size, overlap, seps[seps.index(sep) + 1:]))
            continue
        if len(cur) + len(piece) > size and cur:
            chunks.append(cur)
            cur = cur[-overlap:] + piece if overlap else piece
        else:
            cur += piece
    if cur.strip():
        chunks.append(cur)
    return [c.strip() for c in chunks if c.strip()]


def extract_pages(path: str, file_type: str) -> list[tuple[int, str]]:
    ft = file_type.lower()
    if ft == "pdf":
        import fitz

        pages = []
        with fitz.open(path) as doc:
            for i, page in enumerate(doc, start=1):
                text = page.get_text()
                if len(text.strip()) < 20:  # scanned page -> OCR fallback
                    pix = page.get_pixmap(dpi=200)
                    text = ocr_image_bytes(pix.tobytes("png"))
                pages.append((i, text))
        return pages
    if ft in ("png", "jpg", "jpeg", "webp"):
        return [(1, ocr_image_file(path))]
    if ft == "docx":
        import docx

        d = docx.Document(path)
        text = "\n".join(p.text for p in d.paragraphs)
        for t in d.tables:
            for row in t.rows:
                text += "\n" + " | ".join(c.text for c in row.cells)
        return [(1, text)]
    if ft == "txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return [(1, f.read())]
    raise ValueError(f"Unsupported file type: {file_type}")


def build_chunks(pages: list[tuple[int, str]]) -> list[dict]:
    out = []
    for page_no, raw in pages:
        text = clean_text(raw)
        for c in split_text(text, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP):
            out.append({"page": page_no, "text": c})
    return out

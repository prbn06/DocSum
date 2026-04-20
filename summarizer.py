import os
import re
import warnings
warnings.filterwarnings("ignore")

import PyPDF2
import docx
from transformers import pipeline

# ── Model singleton ──────────────────────────────────────────
_summarizer = None

def load_model():
    global _summarizer
    if _summarizer is None:
        _summarizer = pipeline(
            "summarization",
            model="facebook/bart-large-cnn",
            device=-1  # -1 = CPU; set to 0 for GPU
        )
    return _summarizer


# ── Text extraction ──────────────────────────────────────────

def extract_text(file_path: str) -> str:
    """Extract raw text from .txt, .pdf, or .docx files."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".txt":
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    elif ext == ".pdf":
        text = ""
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text

    elif ext in (".docx", ".doc"):
        doc = docx.Document(file_path)
        return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

    else:
        raise ValueError(
            f"Unsupported format: '{ext}'. Please upload a .txt, .pdf, or .docx file."
        )


# ── Text utilities ───────────────────────────────────────────

def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    return text.strip()


def chunk_text(text: str, max_tokens: int = 900) -> list:
    max_chars = max_tokens * 4
    words = text.split()
    chunks, current, current_len = [], [], 0

    for word in words:
        current_len += len(word) + 1
        current.append(word)
        if current_len >= max_chars:
            chunks.append(" ".join(current))
            current, current_len = [], 0

    if current:
        chunks.append(" ".join(current))

    return chunks


# ── Summarization ────────────────────────────────────────────

def summarize_text(text: str, mode: str = "short", progress_callback=None) -> str:
    """
    Summarize text using BART.
    progress_callback(current, total, message) — optional for UI updates.
    """
    summarizer = load_model()
    text = clean_text(text)

    if len(text.split()) < 30:
        return "Document is too short to summarize meaningfully."

    if mode == "short":
        chunk_params = dict(max_length=80,  min_length=30,  do_sample=False)
        final_params = dict(max_length=120, min_length=40,  do_sample=False)
    else:
        chunk_params = dict(max_length=200, min_length=80,  do_sample=False)
        final_params = dict(max_length=400, min_length=150, do_sample=False)

    chunks = chunk_text(text)
    total  = len(chunks)

    chunk_summaries = []
    for i, chunk in enumerate(chunks):
        if len(chunk.split()) < 20:
            continue
        if progress_callback:
            progress_callback(i + 1, total, f"Summarizing chunk {i + 1} of {total}…")
        result = summarizer(chunk, **chunk_params, truncation=True)
        chunk_summaries.append(result[0]["summary_text"])

    if not chunk_summaries:
        return "Could not extract enough content to summarize."

    if len(chunk_summaries) > 1:
        if progress_callback:
            progress_callback(total, total, "Merging chunk summaries…")
        merged = " ".join(chunk_summaries)
        if len(merged.split()) > 40:
            result = summarizer(merged, **final_params, truncation=True)
            return result[0]["summary_text"]

    return chunk_summaries[0]

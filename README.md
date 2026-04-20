# DocSum — Document Summarizer

A local document summarizer powered by `facebook/bart-large-cnn`,
with a clean Streamlit UI. Runs fully offline after the first model download.

## Project Structure

```
doc_summarizer/
├── app.py            ← Streamlit UI
├── summarizer.py     ← Core NLP logic (extract, chunk, summarize)
├── requirements.txt  ← Dependencies
└── README.md
```

## Setup

### 1. Clone / open in VSCode
Open the `doc_summarizer/` folder in VSCode.

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# Activate:
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```
> First run will download the BART model (~1.6 GB). Subsequent runs load from cache.

### 4. Run the app
```bash
streamlit run app.py
```
The app opens automatically at **http://localhost:8501**

---

## Usage

1. Upload a `.txt`, `.pdf`, or `.docx` file
2. Choose **Short** (2–4 sentences) or **Detailed** (full key-point coverage)
3. Click **Generate Summary**
4. Copy the result from the text area below the card

---

## GPU Acceleration (optional)

If you have an NVIDIA GPU, edit `summarizer.py` line:
```python
device=-1   # change to device=0
```
This gives ~5–10× faster summarization on large documents.

---

## Supported File Types

| Format | Library used     |
|--------|-----------------|
| .txt   | built-in `open` |
| .pdf   | PyPDF2          |
| .docx  | python-docx     |

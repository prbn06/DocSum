import os
import tempfile
import streamlit as st
from summarizer import extract_text, summarize_text, load_model

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="DocSum — Document Summarizer",
    page_icon="📄",
    layout="centered",
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,300;0,600;1,300&family=DM+Sans:wght@400;500&display=swap');

  html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
  }

  /* Background */
  .stApp {
    background: #0f0f11;
    color: #e8e6e1;
  }

  /* Hide default header */
  header[data-testid="stHeader"] { background: transparent; }

  /* Hero title */
  .hero {
    text-align: center;
    padding: 3rem 0 1.5rem;
  }
  .hero h1 {
    font-family: 'Fraunces', serif;
    font-size: 3.2rem;
    font-weight: 300;
    color: #f5f0e8;
    letter-spacing: -1px;
    line-height: 1.1;
    margin: 0;
  }
  .hero h1 em {
    font-style: italic;
    color: #c8b89a;
  }
  .hero p {
    font-size: 1rem;
    color: #8a8680;
    margin-top: 0.6rem;
    letter-spacing: 0.02em;
  }

  /* Upload zone */
  [data-testid="stFileUploader"] {
    border: 1.5px dashed #3a3830 !important;
    border-radius: 14px !important;
    background: #16151a !important;
    padding: 1.2rem !important;
    transition: border-color 0.2s;
  }
  [data-testid="stFileUploader"]:hover {
    border-color: #c8b89a !important;
  }
  [data-testid="stFileUploader"] label {
    color: #8a8680 !important;
  }

  /* Radio buttons — mode selector */
  div[data-testid="stRadio"] > label {
    color: #8a8680;
    font-size: 0.82rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }
  div[data-testid="stRadio"] div[role="radiogroup"] {
    gap: 0.6rem;
  }

  /* Primary button */
  div[data-testid="stButton"] > button {
    background: #c8b89a;
    color: #0f0f11;
    border: none;
    border-radius: 8px;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.95rem;
    font-weight: 500;
    padding: 0.65rem 2rem;
    cursor: pointer;
    transition: background 0.2s, transform 0.1s;
    width: 100%;
    margin-top: 0.5rem;
  }
  div[data-testid="stButton"] > button:hover {
    background: #ddd0ba;
    transform: translateY(-1px);
  }
  div[data-testid="stButton"] > button:active {
    transform: translateY(0);
  }

  /* Summary card */
  .summary-card {
    background: #16151a;
    border: 1px solid #2e2c28;
    border-left: 3px solid #c8b89a;
    border-radius: 12px;
    padding: 1.8rem 2rem;
    margin-top: 1.5rem;
    animation: fadeUp 0.4s ease;
  }
  .summary-card.detailed {
    border-left-color: #7ab8a0;
  }
  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
  }
  .summary-label {
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #c8b89a;
    margin-bottom: 0.8rem;
  }
  .summary-label.detailed { color: #7ab8a0; }
  .summary-text {
    font-family: 'Fraunces', serif;
    font-size: 1.12rem;
    font-weight: 300;
    line-height: 1.85;
    color: #e8e6e1;
  }

  /* Meta pill */
  .meta-row {
    display: flex;
    gap: 0.6rem;
    flex-wrap: wrap;
    margin-bottom: 1rem;
  }
  .meta-pill {
    background: #1e1d22;
    border: 1px solid #2e2c28;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.78rem;
    color: #6a6860;
  }

  /* Divider */
  hr { border-color: #2e2c28; }

  /* Progress */
  div[data-testid="stProgress"] > div {
    background: #c8b89a !important;
  }

  /* Expander */
  details summary {
    color: #6a6860 !important;
    font-size: 0.85rem !important;
  }
  details > div {
    background: #16151a;
    border-radius: 8px;
    padding: 1rem;
    font-size: 0.88rem;
    color: #8a8680;
    line-height: 1.7;
    max-height: 260px;
    overflow-y: auto;
  }
</style>
""", unsafe_allow_html=True)


# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>Doc<em>Sum</em></h1>
  <p>Upload a document. Get an intelligent summary.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")


# ── Warm up model in background ──────────────────────────────
@st.cache_resource(show_spinner=False)
def get_model():
    return load_model()

with st.spinner("Loading model on first run…"):
    get_model()


# ── File upload ───────────────────────────────────────────────
uploaded_file = st.file_uploader(
    "Drop your file here",
    type=["txt", "pdf", "docx", "doc"],
    help="Supported: .txt · .pdf · .docx"
)

# ── Mode selector ─────────────────────────────────────────────
mode = st.radio(
    "Summary type",
    options=["Short — 2 to 4 sentences", "Detailed — full key-point coverage"],
    horizontal=True,
)
mode_key = "short" if mode.startswith("Short") else "detailed"

# ── Summarize button ──────────────────────────────────────────
summarize_btn = st.button("✦ Generate Summary")

# ── Main logic ────────────────────────────────────────────────
if summarize_btn:
    if uploaded_file is None:
        st.warning("Please upload a file first.")
    else:
        # Save upload to temp file
        suffix = os.path.splitext(uploaded_file.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name

        try:
            # Extract text
            with st.spinner("Reading document…"):
                raw_text = extract_text(tmp_path)
                word_count = len(raw_text.split())
                char_count = len(raw_text)

            if word_count < 20:
                st.error("Document appears empty or too short to summarize.")
            else:
                # Progress bar
                progress_bar  = st.progress(0)
                status_text   = st.empty()

                def update_progress(current, total, message):
                    progress_bar.progress(int((current / total) * 100))
                    status_text.caption(f"⚙ {message}")

                summary = summarize_text(
                    raw_text,
                    mode=mode_key,
                    progress_callback=update_progress
                )

                progress_bar.empty()
                status_text.empty()

                # ── Render summary card
                card_class   = "summary-card detailed" if mode_key == "detailed" else "summary-card"
                label_class  = "summary-label detailed" if mode_key == "detailed" else "summary-label"
                label_text   = "Detailed Summary" if mode_key == "detailed" else "Short Summary"

                st.markdown(f"""
                <div class="{card_class}">
                  <div class="{label_class}">{label_text}</div>
                  <div class="meta-row">
                    <span class="meta-pill">📄 {uploaded_file.name}</span>
                    <span class="meta-pill">{word_count:,} words</span>
                    <span class="meta-pill">{char_count:,} chars</span>
                  </div>
                  <div class="summary-text">{summary}</div>
                </div>
                """, unsafe_allow_html=True)

                # ── Plain text copy area
                st.markdown("<br>", unsafe_allow_html=True)
                st.text_area("Copy summary", value=summary, height=120)

                # ── Preview original text
                with st.expander("Preview extracted text"):
                    st.write(raw_text[:3000] + ("…" if len(raw_text) > 3000 else ""))

        except ValueError as e:
            st.error(str(e))
        finally:
            os.unlink(tmp_path)

# ── Footer ────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#3a3830; font-size:0.78rem;'>"
    "Powered by BART · facebook/bart-large-cnn · runs fully offline"
    "</p>",
    unsafe_allow_html=True
)

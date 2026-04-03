import streamlit as st
from datetime import datetime
import json
import re

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="Peer Feedback Survey", layout="centered")

# ── Global CSS — cross-device compatible ────────────────────────────────────
st.markdown("""
<style>
  /* Force light-blue background on every browser / device */
  html, body,
  [data-testid="stAppViewContainer"],
  [data-testid="stAppViewContainer"] > .main,
  .stApp {
      background-color: #daeef8 !important;
  }

  /* Remove default white block container backgrounds */
  [data-testid="block-container"] {
      background-color: transparent !important;
  }

  /* Card style used for the two mode-select boxes */
  .mode-card {
      background-color: #ffffff;
      border: 2px solid #a8d4e8;
      border-radius: 14px;
      padding: 32px 24px;
      text-align: center;
      height: 100%;
      box-sizing: border-box;
  }

  .mode-card h3 {
      color: #1a6fa3;
      margin-bottom: 10px;
      font-size: 1.15rem;
  }

  .mode-card p {
      color: #444;
      font-size: 0.9rem;
      margin-bottom: 20px;
  }

  /* Make Streamlit buttons fill card width */
  div[data-testid="stButton"] > button {
      width: 100%;
      background-color: #1a6fa3;
      color: white;
      border: none;
      border-radius: 8px;
      padding: 10px;
      font-size: 1rem;
      cursor: pointer;
  }

  div[data-testid="stButton"] > button:hover {
      background-color: #155d8a;
  }

  /* File-uploader inside card */
  [data-testid="stFileUploader"] {
      background-color: transparent !important;
  }

  /* Labels & text */
  label, .stRadio label, .stTextInput label, .stDateInput label {
      color: #1a1a1a !important;
  }
</style>
""", unsafe_allow_html=True)

# ── Load questions from external JSON file ───────────────────────────────────
@st.cache_data
def load_questions():
    with open("questions_peer_feedback.json", "r", encoding="utf-8") as f:
        return json.load(f)

try:
    questions = load_questions()
except FileNotFoundError:
    st.error(
        "questions_peer_feedback.json not found. "
        "Make sure it is in the same folder as this script."
    )
    st.stop()

# ── Helpers ──────────────────────────────────────────────────────────────────
def get_result(score):
    if score <= 25:
        return "Critical", "Peer feedback feels largely negative or irrelevant to you right now."
    elif score <= 35:
        return "Poor", "You tend to avoid or dismiss peer feedback, which may be limiting your growth without you realising it."
    elif score <= 45:
        return "Low", "Peer feedback doesn't yet play a strong role in your learning."
    elif score <= 55:
        return "Moderate", "You have a functional relationship with peer feedback, but there's clear room to grow."
    elif score <= 65:
        return "Good", "You engage with peer feedback in a healthy and productive way."
    else:
        return "Excellent", "You have a truly outstanding relationship with peer feedback."

def is_valid_name(name: str) -> bool:
    """Letters, spaces, hyphens, apostrophes only. No digits or other symbols."""
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z'\- ]*", name.strip()))

# ── Session-state defaults ───────────────────────────────────────────────────
for key, default in {
    "stage": "choose_mode",
    "name": "",
    "student_id": "",
    "date": "",
    "loaded_data": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ════════════════════════════════════════════════════════════════════════════
# STAGE 0 — Choose mode  (symmetrical two-card layout)
# ════════════════════════════════════════════════════════════════════════════
if st.session_state.stage == "choose_mode":
    st.markdown("<h1 style='text-align:center; color:#1a3a4f;'>Peer Feedback Survey</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#444; font-size:1.1rem; margin-bottom:30px;'>What would you like to do?</p>", unsafe_allow_html=True)

    col1, spacer, col2 = st.columns([1, 0.08, 1])

    # ── Left card — New survey ──
    with col1:
        st.markdown("""
        <div class="mode-card">
            <h3>🆕 Start a New Survey</h3>
            <p>Fill in your details and answer all 15 questions to get your result.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start New Survey", key="btn_new"):
            st.session_state.stage = "info"
            st.rerun()

    # ── Right card — Load previous ──
    with col2:
        st.markdown("""
        <div class="mode-card">
            <h3>📂 Load Previous Result</h3>
            <p>Upload a saved JSON result file to view your previous answers and score.</p>
        </div>
        """, unsafe_allow_html=True)
        uploaded = st.file_uploader(
            "Upload JSON",
            type=["json"],
            label_visibility="collapsed",
            key="uploader_home",
        )
        if uploaded is not None:
            try:
                data = json.load(uploaded)
                st.session_state.loaded_data = data
                st.session_state.stage = "result"
                st.rerun()
            except Exception:
                st.error("Could not read the file. Please upload a valid JSON result file.")

# ════════════════════════════════════════════════════════════════════════════
# STAGE 1 — Personal details
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.stage == "info":
    st.markdown("<h1 style='color:#1a3a4f;'>Peer Feedback Survey</h1>", unsafe_allow_html=True)
    st.subheader("Before we begin, please fill in your details")
    st.markdown("---")

    name = st.text_input("Full Name", placeholder="e.g. Mary Ann O'Connor")
    st.caption("Letters, spaces, hyphens (-), and apostrophes (') only — no digits or symbols.")

    student_id = st.text_input("Student ID", placeholder="e.g. 012345")
    st.caption("Digits only.")

    date = st.date_input("Date")

    col_a, col_b = st.columns([1, 3])
    with col_a:
        if st.button("Start Survey"):
            error = False

            if not name.strip():
                st.warning("Please enter your name.")
                error = True
            elif not is_valid_name(name):
                st.error("Name may only contain letters, spaces, hyphens (-), and apostrophes ('). No digits or other symbols.")
                error = True

            if not student_id.strip():
                st.warning("Please enter your Student ID.")
                error = True
            elif not student_id.strip().isdigit():
                st.error("Student ID must contain digits only.")
                error = True

            if not error:
                st.session_state.name = name.strip()
                st.session_state.student_id = student_id.strip()
                st.session_state.date = date.strftime("%d/%m/%Y")
                st.session_state.stage = "survey"
                st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# STAGE 2 — Survey questions
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.stage == "survey":
    st.markdown("<h1 style='color:#1a3a4f;'>Peer Feedback Survey</h1>", unsafe_allow_html=True)
    st.markdown(
        f"**Name:** {st.session_state.name} &nbsp;|&nbsp; "
        f"**ID:** {st.session_state.student_id} &nbsp;|&nbsp; "
        f"**Date:** {st.session_state.date}",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    answers = []
    answer_log = []

    for q in questions:
        choice = st.radio(
            q["text"],
            [opt[0] for opt in q["options"]],
            key=f"q_{q['id']}",
            index=None,
        )
        if choice is not None:
            for opt in q["options"]:
                if opt[0] == choice:
                    answers.append(opt[1])
                    answer_log.append({
                        "question": q["text"],
                        "answer": opt[0],
                        "score": opt[1],
                    })

    st.markdown("---")
    if st.button("Submit"):
        if len(answers) < len(questions):
            st.warning(
                f"Please answer all questions before submitting. "
                f"({len(answers)}/{len(questions)} answered)"
            )
        else:
            score = sum(answers)
            result, comment = get_result(score)
            data = {
                "name": st.session_state.name,
                "id": st.session_state.student_id,
                "date": st.session_state.date,
                "completed_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                "total_score": score,
                "max_score": len(questions) * 5,
                "result": result,
                "comment": comment,
                "answers": answer_log,
            }
            st.session_state.loaded_data = data
            st.session_state.stage = "result"
            st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# STAGE 3 — Result display
# ════════════════════════════════════════════════════════════════════════════
elif st.session_state.stage == "result":
    data = st.session_state.loaded_data

    st.markdown("<h1 style='color:#1a3a4f;'>Survey Result</h1>", unsafe_allow_html=True)
    st.markdown("---")

    st.write(f"**Name:** {data['name']}")
    st.write(f"**ID:** {data['id']}")
    st.write(f"**Date:** {data['date']}")
    if "completed_at" in data:
        st.write(f"**Completed at:** {data['completed_at']}")
    st.write(f"**Score:** {data['total_score']} / {data['max_score']}")
    st.write(f"**Result:** {data['result']}")
    st.info(data["comment"])

    json_data = json.dumps(data, indent=2, ensure_ascii=False)
    st.download_button(
        label="💾  Download result as JSON",
        data=json_data,
        file_name=f"result_{data['name'].replace(' ', '_')}.json",
        mime="application/json",
    )

    st.markdown("---")
    if st.button("🔄  Start over"):
        for key in ["stage", "name", "student_id", "date", "loaded_data"]:
            del st.session_state[key]
        st.rerun()

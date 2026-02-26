import streamlit as st
from google import genai
import os
from dotenv import load_dotenv
import PyPDF2
import docx

# ---------------- CONFIG ----------------

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

st.set_page_config(page_title="AI Resume Expert", page_icon="🧠")

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("Settings")

    if api_key:
        st.success("API Key loaded from .env ✅")
    else:
        api_key = st.text_input("Enter Gemini API Key", type="password")

# ---------------- TEXT EXTRACTION ----------------

def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


def extract_text_from_docx(file):
    document = docx.Document(file)
    text = ""

    for para in document.paragraphs:
        text += para.text + "\n"

    return text

# ---------------- MAIN UI ----------------

st.title("🧠 AI Resume Expert (ATS Analyzer)")
st.markdown("---")

resume_text = st.text_area("Paste Resume Text Here", height=250)

uploaded_file = st.file_uploader(
    "Upload Resume (PDF or DOCX)",
    type=["pdf", "docx"]
)

job_desc = st.text_area("Job Description (Optional)", height=120)

# ---------------- FILE HANDLING ----------------

if uploaded_file is not None:
    try:
        if uploaded_file.type == "application/pdf":
            resume_text = extract_text_from_pdf(uploaded_file)
            st.success("PDF Uploaded ✅")

        elif uploaded_file.type.endswith("wordprocessingml.document"):
            resume_text = extract_text_from_docx(uploaded_file)
            st.success("DOCX Uploaded ✅")

    except Exception as e:
        st.error(f"File reading error: {e}")

# ---------------- ANALYSIS ----------------

if st.button("Analyze Resume"):

    if not api_key:
        st.error("Please provide Gemini API Key")

    elif not resume_text.strip():
        st.warning("Resume text cannot be empty")

    else:
        try:
            client = genai.Client(api_key=api_key)
            #Creates Gemini AI connection.
            #Uses API key authentication.

            prompt = f"""
            You are an ATS resume expert recruiter.

            Analyze this resume:

            {resume_text}

            Job Description:
            {job_desc if job_desc else "General Software Role"}

            Provide:

            1. ATS Score out of 100
            2. Resume Strengths
            3. Missing Skills / Keywords
            4. ATS Optimization Suggestions
            5. One Career Advice Sentence
            """

            # ---------- AUTO MODEL DETECTION ----------

            models = client.models.list()

            usable_model = None

            # Prefer flash models (faster and cheaper)
            for m in models:
                if "flash" in m.name.lower():
                    usable_model = m.name
                    break

            # Fallback if no flash model found
            if not usable_model and len(models) > 0:
                usable_model = models[0].name

            if not usable_model:
                st.error("No Gemini model available for this API key.")
                st.stop()

            # ---------- AI GENERATION ----------

            with st.spinner(f"Using model: {usable_model}"):

                response = client.models.generate_content(
                    model=usable_model,
                    contents=prompt
                )

            st.success("Analysis Complete 🎯")
            st.markdown("---")
            st.markdown(response.text)

        except Exception as e:
            st.error(f"Error: {e}")

# ---------------- FOOTER ----------------

st.markdown("---")
st.caption("🚀 AI Resume Analyzer | Day 4 of 50 Learning Series")
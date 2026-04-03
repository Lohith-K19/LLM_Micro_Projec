import streamlit as st
import google.generativeai as genai
import nltk
import re
from PyPDF2 import PdfReader
from docx import Document

nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)

st.set_page_config(
    page_title="Course Notes Summarizer",
    page_icon="📚",
    layout="wide"
)

st.markdown("""
    <style>
    .stButton>button {
        background-color: #4A90E2;
        color: white;
        font-size: 18px;
        border-radius: 10px;
        padding: 10px 30px;
        border: none;
    }
    .stButton>button:hover { background-color: #357ABD; }
    h1 { color: #2C3E50; }
    </style>
""", unsafe_allow_html=True)

def clean_text(text):
    text = re.sub(r"\[\d{2}:\d{2}:\d{2}\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def extract_text_from_file(uploaded_file):
    if uploaded_file is None:
        return ""
    ext = uploaded_file.name.split(".")[-1].lower()
    if ext == "txt":
        return uploaded_file.read().decode("utf-8")
    elif ext == "pdf":
        reader = PdfReader(uploaded_file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif ext == "docx":
        doc = Document(uploaded_file)
        return "\n".join(p.text for p in doc.paragraphs)
    return ""

def get_working_model(api_key):
    genai.configure(api_key=api_key)
    # List all available models and pick first that supports generateContent
    available = genai.list_models()
    for m in available:
        if "generateContent" in m.supported_generation_methods:
            return genai.GenerativeModel(m.name)
    raise Exception("No generateContent model found in your account.")

def ask_gemini(model, prompt):
    response = model.generate_content(prompt)
    return response.text

def generate_summary(model, text):
    prompt = f"""You are a helpful academic assistant.
Summarize the following lecture notes clearly and concisely in 5-8 sentences for a student:

{text[:4000]}

Summary:"""
    return ask_gemini(model, prompt)

def generate_bullets(model, text):
    prompt = f"""You are a helpful academic assistant.
Extract the 5 most important key concepts from the following lecture notes.
Format each as a bullet point starting with •

{text[:4000]}

Key Concepts:"""
    return ask_gemini(model, prompt)

def generate_questions(model, text):
    prompt = f"""You are a helpful academic assistant.
Generate 5 practice study questions based on the following lecture notes.
Number each question (1. 2. 3. etc.)

{text[:4000]}

Practice Questions:"""
    return ask_gemini(model, prompt)

# ----------------------------------------
# UI
# ----------------------------------------
st.title("📚 Course Notes Summarizer")
st.markdown("#### AI-powered tool to summarize lecture notes, extract key concepts, and generate practice questions.")
st.markdown("---")

st.subheader("🔑 Enter your Google Gemini API Key")
api_key = st.text_input("API Key", type="password", placeholder="AIza...")
st.markdown("Get your **free** API key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey)", unsafe_allow_html=True)
st.markdown("---")

col1, col2 = st.columns([1, 1])
with col1:
    st.subheader("📂 Upload Your Notes")
    uploaded_file = st.file_uploader("Supported formats: TXT, PDF, DOCX", type=["txt", "pdf", "docx"])
with col2:
    st.subheader("✏️ Or Paste Notes Here")
    input_text = st.text_area("Paste your lecture notes below:", height=200)

st.markdown("---")

col_btn = st.columns([2, 1, 2])
with col_btn[1]:
    generate = st.button("🚀 Generate Summary")

if generate:
    if not api_key.strip():
        st.error("❌ Please enter your Gemini API key first.")
    else:
        text_data = extract_text_from_file(uploaded_file) if uploaded_file else input_text
        if not text_data.strip():
            st.warning("⚠️ Please upload a file or paste some text first.")
        else:
            try:
                with st.spinner("🔍 Analyzing your notes... please wait"):
                    model = get_working_model(api_key)
                    cleaned = clean_text(text_data)
                    summary = generate_summary(model, cleaned)
                    bullets = generate_bullets(model, cleaned)
                    questions = generate_questions(model, cleaned)

                st.markdown("---")
                tab1, tab2, tab3 = st.tabs(["📌 Summary", "📝 Key Concepts", "❓ Practice Questions"])
                with tab1:
                    st.markdown("### Summary")
                    st.info(summary)
                with tab2:
                    st.markdown("### Key Concepts")
                    st.success(bullets)
                with tab3:
                    st.markdown("### Practice Questions")
                    st.warning(questions)

                st.markdown("---")
                combined = (
                    f"SUMMARY\n{'='*40}\n{summary}\n\n"
                    f"KEY CONCEPTS\n{'='*40}\n{bullets}\n\n"
                    f"PRACTICE QUESTIONS\n{'='*40}\n{questions}"
                )
                st.download_button(
                    label="⬇️ Download Full Summary as TXT",
                    data=combined,
                    file_name="course_summary.txt",
                    mime="text/plain"
                )
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

st.markdown("---")
st.markdown(
    "<center><small>Built with Streamlit & Google Gemini AI | Course Notes Summarizer — Micro Project</small></center>",
    unsafe_allow_html=True
)
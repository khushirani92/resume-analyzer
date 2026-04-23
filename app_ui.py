import streamlit as st
import re
from collections import Counter
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io

# -------- TESSERACT PATH --------
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# -------- FUNCTIONS --------

def extract_text_from_pdf(file):
    text = ""
    pdf = fitz.open(stream=file.getvalue(), filetype="pdf")

    for page in pdf:
        # Try normal extraction
        page_text = page.get_text("text")

        if page_text.strip():
            text += page_text
        else:
            # 🔥 OCR fallback (for scanned PDFs)
            pix = page.get_pixmap()
            img = Image.open(io.BytesIO(pix.tobytes()))
            text += pytesseract.image_to_string(img)

    return text.strip()

def extract_email(text):
    return re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}', text)

def extract_phone(text):
    return re.findall(r'\+?\d{10,13}', text)

skills_list = [
    "python", "java", "c++", "machine learning",
    "data analysis", "ai", "nlp", "sql"
]

def extract_skills(text):
    text = text.lower()
    return list(set([skill for skill in skills_list if skill in text]))

def extract_keywords(text):
    words = text.lower().split()

    stop_words = {
        "the","is","and","in","to","of",
        "for","on","with","a","an"
    }

    filtered = [
        word.strip(",.!?")
        for word in words
        if word.isalpha() and word not in stop_words
    ]

    return Counter(filtered).most_common(10)

# -------- UI --------

st.set_page_config(page_title="Resume Analyzer", layout="centered")

st.title("🧾 Resume Analyzer")
st.write("Upload your resume (TXT or PDF, 20KB - 700KB)")

uploaded_file = st.file_uploader("Upload Resume", type=["txt", "pdf"])

if uploaded_file is not None:

    # -------- FILE SIZE CHECK --------
    file_size_kb = uploaded_file.size / 1024

    if file_size_kb < 20 or file_size_kb > 700:
        st.error("❌ File size must be between 20KB and 700KB")

    else:
        st.success(f"✅ File uploaded! Size: {round(file_size_kb, 2)} KB")

        # -------- READ FILE --------
        if uploaded_file.type == "application/pdf":
            text = extract_text_from_pdf(uploaded_file)
        else:
            text = uploaded_file.read().decode("utf-8")

        # -------- DEBUG --------
        st.write("🔍 Text Length:", len(text))

        if len(text) == 0:
            st.error("❌ No readable text found even after OCR.")
        else:
            # -------- OUTPUT --------
            st.markdown("---")
            st.subheader("📊 Extracted Information")

            st.markdown("### 📧 Email")
            st.write(extract_email(text) or "Not found")

            st.markdown("### 📱 Phone")
            st.write(extract_phone(text) or "Not found")

            st.markdown("### 🛠 Skills")
            st.write(extract_skills(text) or "Not found")

            st.markdown("### 🔑 Keywords")
            st.write(extract_keywords(text) or "Not found")
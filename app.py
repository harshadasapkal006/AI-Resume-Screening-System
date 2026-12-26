
import streamlit as st
import re
import docx
import PyPDF2
import chardet
import matplotlib.pyplot as plt
import requests
from fpdf import FPDF
from io import BytesIO

# ---------- PAGE CONFIGURATION ----------
st.set_page_config(
    page_title="AI Resume Screening Dashboard",
    page_icon="🤖",
    layout="wide"
)

# ---------- TECHNICAL SKILLS ----------
TECH_SKILLS = {
    "python", "java", "c", "c++", "sql",
    "machine learning", "deep learning", "data science",
    "tensorflow", "pytorch", "sklearn",
    "nlp", "computer vision",
    "power bi", "tableau",
    "excel", "pandas", "numpy",
    "flask", "django", "streamlit"
}

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
.main {
    background-color: #f5f5f5;
    padding: 20px;
}
h1, h2, h3 {
    color: #4CAF50;
    font-family: Arial;
}
.stButton>button {
    background-color: #4CAF50;
    color: white;
    border-radius: 10px;
    height: 40px;
}
</style>
""", unsafe_allow_html=True)


# ---------- FILE READER ----------
def read_file(uploaded_file):

    if uploaded_file is None:
        raise ValueError("Please upload a file.")

    extension = uploaded_file.name.split(".")[-1].lower()

    file_bytes = uploaded_file.getvalue()

    if extension == "pdf":
        return read_pdf(file_bytes)

    elif extension == "docx":
        return read_docx(file_bytes)

    elif extension == "txt":
        return read_text_auto(file_bytes)

    else:
        raise ValueError("Unsupported file format.")


# ---------- TEXT READER ----------
def read_text_auto(raw):

    encoding = chardet.detect(raw).get("encoding") or "utf-8"

    return raw.decode(encoding, errors="ignore")


# ---------- PDF READER ----------
def read_pdf(raw):

    text = ""

    reader = PyPDF2.PdfReader(BytesIO(raw))

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# ---------- DOCX READER ----------
def read_docx(raw):

    document = docx.Document(BytesIO(raw))

    return "\n".join(
        paragraph.text for paragraph in document.paragraphs
    )


# ---------- SKILL EXTRACTION ----------
def extract_skills(text):

    text = text.lower()

    found_skills = set()

    for skill in TECH_SKILLS:

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            found_skills.add(skill)

    return found_skills


# ---------- RESUME ANALYSIS ----------
def analyze_resume(resume_text, jd_text):

    resume_skills = extract_skills(resume_text)

    jd_skills = extract_skills(jd_text)

    matched = resume_skills & jd_skills

    missing = jd_skills - resume_skills

    score = (
        round((len(matched) / len(jd_skills)) * 100, 2)
        if jd_skills else 0
    )

    return score, matched, missing


# ---------- RULE BASED RECOMMENDATIONS ----------
def generate_recommendations(missing_skills):

    recommendations = []

    for skill in sorted(missing_skills):

        if skill in ["python", "java", "c++"]:

            recommendations.append(
                f"Add strong projects using {skill}."
            )

        elif skill in ["machine learning", "deep learning"]:

            recommendations.append(
                "Include ML/DL projects with real datasets."
            )

        elif skill in ["tensorflow", "pytorch"]:

            recommendations.append(
                f"Build a hands-on {skill} project."
            )

        elif skill == "sql":

            recommendations.append(
                "Add database-related project experience."
            )

        elif skill in ["power bi", "tableau"]:

            recommendations.append(
                "Include dashboard or data visualization projects."
            )

        else:

            recommendations.append(
                f"Improve your knowledge in {skill}."
            )

    if not recommendations:

        recommendations.append(
            "Your resume matches most required skills. "
            "Improve your project depth and practical experience."
        )

    return "\n".join(recommendations[:5])


# ---------- AI CAREER MENTOR ----------
def generate_llm_recommendation(resume_text, missing_skills):

    prompt = f"""
    You are an AI career mentor.

    Candidate Resume:
    {resume_text[:5000]}

    Missing Skills:
    {', '.join(sorted(missing_skills))}

    Give professional resume improvement suggestions
    in 5-6 simple and useful lines.
    """

    try:

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )

        response.raise_for_status()

        return response.json().get(
            "response",
            "No recommendation generated."
        )

    except requests.exceptions.ConnectionError:

        return (
            "Ollama server is not running. "
            "Start Ollama and try again."
        )

    except requests.exceptions.Timeout:

        return "AI response timed out. Please try again."

    except Exception as error:

        return f"AI recommendation error: {error}"


# ---------- PDF REPORT ----------
def create_pdf(
    match_percentage,
    matched_keywords,
    missing_skills,
    recommendations
):

    pdf = FPDF()

    pdf.add_page()

    pdf.set_font("Arial", "B", 16)

    pdf.cell(
        0, 10,
        "AI Resume Screening Report",
        ln=True,
        align="C"
    )

    pdf.ln(10)

    pdf.set_font("Arial", "", 12)

    pdf.cell(
        0, 10,
        f"Match Percentage: {match_percentage}%",
        ln=True
    )

    pdf.ln(5)

    pdf.cell(0, 10, "Matched Skills:", ln=True)

    matched_text = ", ".join(sorted(matched_keywords)) or "None"

    pdf.multi_cell(0, 8, matched_text)

    pdf.ln(5)

    pdf.cell(0, 10, "Missing Skills:", ln=True)

    missing_text = ", ".join(sorted(missing_skills)) or "None"

    pdf.multi_cell(0, 8, missing_text)

    pdf.ln(5)

    pdf.cell(0, 10, "Recommendations:", ln=True)

    safe_recommendations = (
        recommendations.encode("latin-1", "replace")
        .decode("latin-1")
    )

    pdf.multi_cell(0, 8, safe_recommendations)

    result = pdf.output(dest="S")

    if isinstance(result, str):
        return result.encode("latin-1")

    return bytes(result)


# ---------- MAIN DASHBOARD ----------
st.markdown("""
# 🤖 LLM-Based Intelligent Resume Screening System

### AI-Powered Career Mentor & Skill Gap Analyzer

---
""")

# ---------- SIDEBAR ----------
st.sidebar.header("Navigation")

section = st.sidebar.radio(
    "Go to",
    [
        "Resume Analysis",
        "AI Recommendations",
        "PDF Export"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "Upload your resume and job description "
    "to analyze matching technical skills."
)

# ---------- FILE UPLOAD ----------
col1, col2 = st.columns(2)

with col1:

    uploaded_resume = st.file_uploader(
        "📄 Upload Resume",
        type=["txt", "pdf", "docx"],
        key="resume"
    )

with col2:

    uploaded_job_desc = st.file_uploader(
        "🧾 Upload Job Description",
        type=["txt", "pdf", "docx"],
        key="job_description"
    )


# ---------- PROCESS FILES ----------
if uploaded_resume and uploaded_job_desc:

    try:

        resume_text = read_file(uploaded_resume)

        jd_text = read_file(uploaded_job_desc)

        if not resume_text.strip():

            st.error("Resume file is empty or unreadable.")
            st.stop()

        if not jd_text.strip():

            st.error("Job Description file is empty or unreadable.")
            st.stop()

        (
            match_percentage,
            matched_keywords,
            missing_skills
        ) = analyze_resume(resume_text, jd_text)

    except Exception as error:

        st.error(f"File processing error: {error}")
        st.stop()


    # ---------- RESUME ANALYSIS ----------
    if section == "Resume Analysis":

        st.subheader("📊 Resume Match Overview")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Match Score",
                f"{match_percentage}%"
            )

        with col2:

            st.metric(
                "Matched Skills",
                len(matched_keywords)
            )

        with col3:

            st.metric(
                "Missing Skills",
                len(missing_skills)
            )

        st.progress(match_percentage / 100)

        # Profile Strength

        if match_percentage < 40:

            strength = "🔴 Weak Profile"

        elif match_percentage < 70:

            strength = "🟡 Moderate Profile"

        else:

            strength = "🟢 Strong Profile"

        st.markdown(
            f"### Profile Strength: {strength}"
        )

        st.markdown("---")

        # Matched and Missing Skills

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### ✅ Matched Skills")

            if matched_keywords:
                st.success(", ".join(sorted(matched_keywords)))
            else:
                st.info("No matched skills found.")

        with col2:

            st.markdown("### ❌ Missing Skills")

            if missing_skills:
                st.error(", ".join(sorted(missing_skills)))
            else:
                st.success("No missing skills found.")

        # Pie Chart

        st.markdown("---")

        st.subheader("📈 Skill Matching Visualization")

        if matched_keywords or missing_skills:

            sizes = [
                len(matched_keywords),
                len(missing_skills)
            ]

            labels = ["Matched", "Missing"]

            fig, ax = plt.subplots()

            ax.pie(
                sizes,
                labels=labels,
                autopct="%1.1f%%",
                startangle=90
            )

            ax.axis("equal")

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info("No technical skills found in the Job Description.")


    # ---------- AI RECOMMENDATIONS ----------
    elif section == "AI Recommendations":

        st.subheader("💡 AI Career Recommendations")

        st.markdown("### 📌 Quick Suggestions")

        rule_based = generate_recommendations(missing_skills)

        st.success(rule_based)

        st.markdown("---")

        st.markdown("### 🤖 AI Career Mentor Advice")

        if st.button("Generate AI Recommendations"):

            with st.spinner("AI Mentor is analyzing your resume..."):

                llm_based = generate_llm_recommendation(
                    resume_text,
                    missing_skills
                )

            st.info(llm_based)


    # ---------- PDF EXPORT ----------
    elif section == "PDF Export":

        st.subheader("📄 Download Resume Screening Report")

        recommendations = generate_recommendations(
            missing_skills
        )

        try:

            pdf_data = create_pdf(
                match_percentage,
                matched_keywords,
                missing_skills,
                recommendations
            )

            st.success("Your PDF report is ready!")

            st.download_button(
                label="📥 Download PDF Report",
                data=pdf_data,
                file_name="Resume_Report.pdf",
                mime="application/pdf"
            )

        except Exception as error:

            st.error(f"PDF generation error: {error}")


else:

    st.info(
        "👆 Please upload both your Resume and Job Description "
        "to start the analysis."
    )

    st.markdown("""
    ### Features

    - 📄 Resume Upload (PDF, DOCX, TXT)
    - 🧠 Technical Skill Extraction
    - 📊 Resume Match Percentage
    - ✅ Matched and Missing Skills
    - 🤖 AI Career Recommendations using Ollama
    - 📥 Downloadable PDF Report
    """)

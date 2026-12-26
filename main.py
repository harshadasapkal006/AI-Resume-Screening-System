
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import re
import docx
import PyPDF2
import chardet
import nltk
from nltk.corpus import stopwords

# Download stopwords if not already available
try:
    nltk.data.find("corpora/stopwords")
except LookupError:
    nltk.download("stopwords", quiet=True)

stop_words = set(stopwords.words("english"))

TECH_SKILLS = {
    "python", "java", "c", "c++", "sql",
    "machine learning", "deep learning", "data science",
    "tensorflow", "pytorch", "sklearn",
    "nlp", "computer vision", "power bi", "tableau",
    "excel", "pandas", "numpy", "flask", "django",
    "streamlit"
}


# ---------- FILE READER ----------
def read_file(path):
    if not os.path.isfile(path):
        raise FileNotFoundError("Selected file does not exist.")

    extension = os.path.splitext(path)[1].lower()

    if extension == ".pdf":
        return read_pdf(path)
    elif extension == ".docx":
        return read_docx(path)
    elif extension == ".txt":
        return read_text_auto(path)
    else:
        raise ValueError("Please select PDF, DOCX or TXT files.")


# ---------- TEXT FILE READER ----------
def read_text_auto(path):
    with open(path, "rb") as file:
        raw = file.read()

    encoding = chardet.detect(raw).get("encoding") or "utf-8"
    return raw.decode(encoding, errors="ignore")


# ---------- PDF READER ----------
def read_pdf(path):
    text = ""

    with open(path, "rb") as file:
        reader = PyPDF2.PdfReader(file)

        for page in reader.pages:
            text += page.extract_text() or ""

    return text


# ---------- DOCX READER ----------
def read_docx(path):
    document = docx.Document(path)
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


# ---------- RESUME ANALYSIS ----------
def analyze_resume(resume_text, jd_text):

    resume_words = {
        word for word in re.findall(r"\w+", resume_text.lower())
        if word not in stop_words and len(word) > 2
    }

    jd_words = {
        word for word in re.findall(r"\w+", jd_text.lower())
        if word not in stop_words and len(word) > 2
    }

    matched = resume_words & jd_words
    missing = jd_words - resume_words

    score = (
        round((len(matched) / len(jd_words)) * 100, 2)
        if jd_words else 0
    )

    return score, matched, missing


# ---------- BROWSE RESUME ----------
def browse_resume():
    path = filedialog.askopenfilename(
        filetypes=[
            ("Supported files", "*.pdf *.docx *.txt"),
            ("All files", "*.*")
        ]
    )

    if path:
        resume_entry.delete(0, tk.END)
        resume_entry.insert(0, path)


# ---------- BROWSE JOB DESCRIPTION ----------
def browse_jd():
    path = filedialog.askopenfilename(
        filetypes=[
            ("Supported files", "*.pdf *.docx *.txt"),
            ("All files", "*.*")
        ]
    )

    if path:
        jd_entry.delete(0, tk.END)
        jd_entry.insert(0, path)


# ---------- CHECK MATCH SCORE ----------
def check_score():

    r_path = resume_entry.get().strip()
    j_path = jd_entry.get().strip()

    if not r_path or not j_path:
        messagebox.showerror(
            "Error",
            "Please upload both Resume and Job Description."
        )
        return

    try:
        resume_text = read_file(r_path)
        jd_text = read_file(j_path)

        if not resume_text.strip() or not jd_text.strip():
            raise ValueError("One of the selected files is empty or unreadable.")

        score, matched, missing = analyze_resume(
            resume_text, jd_text
        )

        result_label.config(
            text=f"Match Score: {score}%"
        )

        matched_label.config(
            text="Matched Keywords:\n" +
            ", ".join(sorted(matched))
        )

        missing_label.config(
            text="Missing Keywords:\n" +
            ", ".join(sorted(missing))
        )

    except Exception as error:
        messagebox.showerror("Error", str(error))


# ---------- TKINTER UI ----------
root = tk.Tk()

root.title("AI Resume Screening System")
root.geometry("700x600")
root.configure(bg="#f4f6f9")

title_label = tk.Label(
    root,
    text="AI Resume Screening System",
    font=("Arial", 20, "bold"),
    bg="#f4f6f9"
)
title_label.pack(pady=20)

tk.Label(
    root,
    text="Resume File:",
    font=("Arial", 12),
    bg="#f4f6f9"
).pack()

resume_entry = tk.Entry(root, width=65)
resume_entry.pack(pady=5)

tk.Button(
    root,
    text="Browse Resume",
    command=browse_resume
).pack(pady=5)

tk.Label(
    root,
    text="Job Description File:",
    font=("Arial", 12),
    bg="#f4f6f9"
).pack(pady=10)

jd_entry = tk.Entry(root, width=65)
jd_entry.pack(pady=5)

tk.Button(
    root,
    text="Browse Job Description",
    command=browse_jd
).pack(pady=5)

tk.Button(
    root,
    text="Check Score",
    command=check_score,
    bg="#198754",
    fg="white",
    font=("Arial", 12, "bold"),
    padx=15,
    pady=5
).pack(pady=20)

result_label = tk.Label(
    root,
    text="",
    font=("Arial", 18, "bold"),
    bg="#f4f6f9"
)
result_label.pack(pady=10)

matched_label = tk.Label(
    root,
    text="",
    wraplength=650,
    justify="left",
    bg="#f4f6f9"
)
matched_label.pack(pady=10)

missing_label = tk.Label(
    root,
    text="",
    wraplength=650,
    justify="left",
    bg="#f4f6f9"
)
missing_label.pack(pady=10)

root.mainloop()

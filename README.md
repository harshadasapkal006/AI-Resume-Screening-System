# 🤖 AI Resume Screening System

### AI-Powered Resume Analysis & Skill Gap Analyzer

## 📌 Project Overview

The AI Resume Screening System is an intelligent application developed using Python and Streamlit. It analyzes candidate resumes against job descriptions, identifies matching and missing technical skills, and calculates a resume matching percentage.

The system also provides AI-powered career recommendations using Llama 3 and Ollama to help candidates improve their resumes and identify skill gaps.

## ✨ Features

- 📄 Upload resumes in PDF, DOCX, and TXT formats.
- 📝 Upload job descriptions.
- 🔍 Automatic technical skill extraction.
- 📊 Calculate resume matching percentage.
- ✅ Identify matched technical skills.
- ❌ Identify missing technical skills.
- 🤖 AI-based career recommendations.
- 📥 Generate and download PDF screening reports.
- 📈 Visualize skill matching results.

## 🛠️ Technologies Used

- **Programming Language:** Python
- **Frontend / Framework:** Streamlit
- **NLP:** NLTK
- **AI Model:** Llama 3
- **AI Integration:** Ollama
- **Document Processing:** PyPDF2, Python-docx
- **Data Visualization:** Matplotlib
- **Other Libraries:** Requests, Chardet, FPDF

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Resume-Screening-System.git
```

### 2. Navigate to Project Directory

```bash
cd AI-Resume-Screening-System
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Download NLTK Stopwords

```bash
python -c "import nltk; nltk.download('stopwords')"
```

### 7. Run the Application

```bash
streamlit run app.py
```

## 🤖 AI Recommendations Setup

This project uses Ollama with the Llama 3 model for AI-powered career recommendations.

Install Ollama and download the model:

```bash
ollama pull llama3
```

Start the Ollama server before using the AI Recommendations feature.

## 🎯 Project Objective

The main objective of this project is to simplify the resume screening process by comparing candidate technical skills with job requirements, calculating a matching percentage, and providing recommendations to improve candidate profiles.

## 👩‍💻 Author

**Harshada Yashvant Sapkal**

B.Tech – Artificial Intelligence and Data Science

## 🔧 Tech Stack

Python | Streamlit | NLP | NLTK | Ollama | Llama 3 | Matplotlib

---

⭐ If you find this project useful, consider giving it a star!
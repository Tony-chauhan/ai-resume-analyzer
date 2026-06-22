<div align="center">

<!-- LOGO / BANNER -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,20,24&height=200&section=header&text=AI%20Resume%20Analyzer&fontSize=52&fontAlignY=38&animation=fadeIn&fontColor=ffffff&desc=Python%20%7C%20Flask%20%7C%20NLP%20%7C%20Sqrock%20IT%20Solution&descSize=18&descAlignY=62" width="100%"/>

<!-- BADGES -->
<p>
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white"/>
  <img src="https://img.shields.io/badge/NLP-NLTK%20%7C%20spaCy-9b59b6?style=for-the-badge&logo=probot&logoColor=white"/>
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white"/>
  <img src="https://img.shields.io/badge/AI-Gemini%20Optional-4285F4?style=for-the-badge&logo=google&logoColor=white"/>
</p>

<p>
  <img src="https://img.shields.io/badge/Phase-2%20%E2%80%94%20Task%202-gold?style=flat-square"/>
  <img src="https://img.shields.io/badge/Internship-Sqrock%20IT%20Solution-blueviolet?style=flat-square"/>
  <img src="https://img.shields.io/badge/Status-Completed-brightgreen?style=flat-square"/>
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square"/>
</p>

<h3>🤖 AI-Powered Resume Analysis · ATS Scoring · Job Matching · PDF Reports</h3>

[Live Demo](#) · [Report Bug](../../issues) · [Request Feature](../../issues)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Screenshots](#-screenshots)
- [Quick Start](#-quick-start)
- [How It Works](#-how-it-works)
- [API Endpoints](#-api-endpoints)
- [Configuration](#-configuration)
- [Deployment](#-deployment)
- [Developer](#-developer)

---

## 🌟 Overview

**AI Resume Analyzer** is a full-featured web application built for the **Sqrock IT Solution Python Internship — Phase 2, Task 2**. It allows users to upload their resume (PDF / DOCX / TXT) and instantly receive:

- A comprehensive **resume score** (Overall, ATS, Skills, Experience, Education, Format)
- **Skills extraction** across 200+ technologies, frameworks, databases, cloud, and soft skills
- **Job description matching** — paste a JD and see your compatibility score + missing keywords
- **Priority-ranked improvement recommendations** (Critical → High → Medium → Low)
- An optional **AI-generated summary** powered by Google Gemini
- **Downloadable PDF analysis report**
- **Resume history** with comparison feature
- Full **authentication system** (Login / Signup)
- Beautiful **dark mode** interface

---

## ✨ Features

### Core Features
| Feature | Description |
|---|---|
| 📤 **Resume Upload** | Drag & drop or click — supports PDF, DOCX, TXT up to 16 MB |
| 🤖 **AI Analysis** | NLP-powered engine analyzes content across 7 dimensions |
| 🎯 **ATS Score** | Applicant Tracking System compatibility score (0–100) |
| 🔍 **Skills Extraction** | Detects 200+ skills: languages, frameworks, DBs, cloud, tools, soft skills |
| 💼 **Job Matching** | Paste any job description to get match %, missing skills & tailoring tips |
| 📈 **Score Dashboard** | Interactive radar chart + progress bars for all dimensions |
| 🔧 **Improvements** | Priority-ranked actionable recommendations |
| 💪 **Strengths** | Identified resume strengths and key selling points |

### Bonus Features (All Implemented ✅)
| Feature | Description |
|---|---|
| 🔐 **Login / Signup** | Secure authentication with hashed passwords (Werkzeug) |
| 📚 **Resume History** | Every analysis saved, viewable anytime |
| ⚖️ **Resume Comparison** | Side-by-side score comparison of two resumes |
| 📊 **ATS Compatibility** | Dedicated ATS score with specific recommendations |
| 🧠 **AI Summary** | Google Gemini-powered professional analysis (optional) |
| 📄 **PDF Report** | Downloadable professional report (ReportLab) |
| 🌙 **Dark Mode** | Full dark / light theme toggle with localStorage persistence |

---

## 🛠 Tech Stack

<div align="center">

| Layer | Technology |
|---|---|
| **Backend** | Python 3.10+, Flask 3.0, Flask-Login, Flask-SQLAlchemy |
| **Database** | SQLite (via SQLAlchemy ORM) |
| **NLP / Parsing** | pdfplumber, PyPDF2, python-docx, NLTK, scikit-learn |
| **AI (Optional)** | Google Gemini 1.5 Flash API |
| **PDF Reports** | ReportLab |
| **Frontend** | Bootstrap 5.3, Chart.js 4.4, Font Awesome 6.5, Animate.css |
| **JS** | Vanilla JavaScript (ES6+) — no framework needed |
| **Security** | Werkzeug password hashing, CSRF via Flask secret key, secure filenames |

</div>

---

## 📁 Project Structure

```
AI Resume Analyzer/
│
├── app.py                   # 🚀 Flask app — all routes & logic
├── config.py                # ⚙️  Configuration (DB, uploads, API keys)
├── models.py                # 🗄️  SQLAlchemy models (User, Resume, Analysis)
├── requirements.txt         # 📦 Python dependencies
├── .env.example             # 🔑 Environment variables template
│
├── modules/                 # 🧠 Core analysis engine
│   ├── __init__.py
│   ├── skills_db.py         # 200+ skills database across 8 categories
│   ├── parser.py            # PDF/DOCX/TXT text extraction
│   ├── analyzer.py          # NLP analysis, scoring, improvements, matching
│   └── ai_enhancer.py       # Google Gemini integration + rule-based fallback
│
├── utils/
│   ├── __init__.py
│   └── pdf_report.py        # ReportLab PDF report generator
│
├── templates/               # 🎨 Jinja2 HTML templates
│   ├── base.html            # Base layout (navbar, flash, footer)
│   ├── index.html           # 🏠 Homepage with upload
│   ├── dashboard.html       # 📊 Analysis results dashboard
│   ├── history.html         # 📚 Resume history
│   ├── compare.html         # ⚖️  Resume comparison
│   ├── login.html           # 🔐 Login
│   ├── signup.html          # ✍️  Registration
│   └── error.html           # ❌ Error pages
│
└── static/
    ├── css/style.css         # 🎨 Premium dark theme CSS (1000+ lines)
    ├── js/main.js            # ⚡ Theme toggle, animations, UX
    ├── js/upload.js          # 📤 Drag & drop file upload
    └── uploads/              # 📁 Uploaded resume files (gitignored)
```

---

## 📸 Screenshots

> _Add screenshots of: Homepage, Dashboard, History, Compare, PDF Report_

| Homepage (Upload) | Analysis Dashboard |
|---|---|
| *screenshot here* | *screenshot here* |

| Resume History | Comparison View |
|---|---|
| *screenshot here* | *screenshot here* |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/ai-resume-analyzer.git
cd ai-resume-analyzer
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

> **Note:** On first run, NLTK data will download automatically. If it doesn't, run:
> ```python
> import nltk; nltk.download('stopwords'); nltk.download('punkt')
> ```

### 4. Configure Environment

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your keys
# GEMINI_API_KEY is optional — the app works without it
```

### 5. Run the App

```bash
python app.py
```

Open your browser at **[http://localhost:5000](http://localhost:5000)** 🎉

---

## ⚙️ How It Works

### 🔍 Analysis Pipeline

```
Upload Resume
      │
      ▼
 Text Extraction (pdfplumber → PyPDF2 fallback → python-docx)
      │
      ▼
 Section Detection (regex-based: experience, education, skills...)
      │
      ├── Contact Info Extraction (email, phone, LinkedIn, GitHub)
      ├── Skills Detection (pattern matching against 200+ skill DB)
      ├── Experience Analysis (action verbs, quantifiable achievements, years)
      ├── Education Analysis (degree level detection)
      └── Keyword Extraction (frequency analysis, stop-word filtered)
      │
      ▼
 Scoring Engine (weighted formula)
 ┌─────────────────────────────────────┐
 │ Overall  = weighted avg of all      │
 │ ATS      = sections + keywords + fmt│
 │ Skills   = total skills × 5 (max100)│
 │ Exp      = verbs + achievements     │
 │ Education= degree level mapping     │
 │ Format   = word count + sections    │
 │ Contact  = email+phone+social links │
 └─────────────────────────────────────┘
      │
      ▼
 Improvements Generator (priority-ranked)
      │
      ▼
 Job Description Matching (skill overlap + keyword TF analysis)
      │
      ▼
 AI Summary (Gemini API → rule-based fallback)
      │
      ▼
 Results Dashboard + PDF Report
```

### 📊 Scoring Weights

| Dimension | Weight | What's Measured |
|---|---|---|
| Experience | 30% | Action verbs, quantifiable achievements, date ranges |
| Skills | 25% | Number of technical & soft skills detected |
| Contact | 12% | Email, phone, LinkedIn, GitHub, website |
| Education | 13% | Degree level (PhD → Masters → Bachelors → Diploma) |
| ATS | 10% | Section headers, keyword density, format |
| Format | 10% | Word count, structure, sections present |

---

## 🔌 API Endpoints

| Method | Route | Description | Auth |
|---|---|---|---|
| GET | `/` | Homepage with upload form | No |
| POST | `/analyze` | Submit resume for analysis | No |
| GET | `/history` | View all past analyses | ✅ |
| GET | `/analysis/<id>` | View specific analysis | ✅ |
| GET | `/download-report/<id>` | Download PDF report | ✅ |
| GET/POST | `/compare` | Compare two resumes | ✅ |
| POST | `/delete-resume/<id>` | Delete resume + analyses | ✅ |
| GET/POST | `/login` | User login | No |
| GET/POST | `/signup` | User registration | No |
| GET | `/logout` | User logout | ✅ |

---

## 🔧 Configuration

Edit `.env` to configure:

```env
# Required
SECRET_KEY=your-very-secret-key-here

# Database (defaults to SQLite)
DATABASE_URL=sqlite:///resume_analyzer.db

# Optional: AI-powered summaries via Google Gemini (free tier available)
GEMINI_API_KEY=your-gemini-api-key
```

**Get a free Gemini API key:** [Google AI Studio](https://aistudio.google.com/app/apikey)

---

## 🌐 Deployment

### Deploy to Railway / Render / Heroku

1. **Add a `Procfile`:**
   ```
   web: gunicorn app:app
   ```

2. **Install gunicorn:**
   ```bash
   pip install gunicorn
   pip freeze > requirements.txt
   ```

3. **Set environment variables** in your hosting dashboard

4. **Push to GitHub** and connect to your hosting provider

### Docker (Optional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

---

## 👨‍💻 Developer

<div align="center">

<table>
<tr>
<td align="center">
<img src="https://avatars.githubusercontent.com/u/0?v=4" width="100" style="border-radius:50%;"/>
<br/>
<b>Dharmender Chauhan</b>
<br/>
<sub>Python Developer · AI Enthusiast</sub>
<br/><br/>

[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/dharmenderchauhan)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat-square&logo=linkedin&logoColor=white)](https://linkedin.com/in/dharmenderchauhan)

</td>
</tr>
</table>

**Internship:** Sqrock IT Solution  
**Program:** Python Programming Internship — Phase 2  
**Task:** Task 2 — AI Resume Analyzer  
**Duration:** 15 Days

</div>

---

## 📄 License

```
MIT License

Copyright (c) 2024 Dharmender Chauhan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software.
```

---

<div align="center">

**⭐ Star this repo if it helped you!**

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,20,24&height=100&section=footer" width="100%"/>

*Built with ❤️ by **Dharmender Chauhan** for Sqrock IT Solution Internship*

</div>

# ResumeIQ — AI Resume Analyzer (Python NLP + React)

An end-to-end **AI Resume Analyzer** built with **Python NLP** (`FastAPI`, `NLTK`, `scikit-learn`, `pdfminer.six`, `docx2txt`) and a **React + Vite** interactive dashboard.

## Features

- **Multi-Format Resume Parsing**: Upload `.pdf`, `.docx`, or `.txt` resumes, or paste text directly.
- **Python NLP Pipeline**:
  - Tokenization, stopword removal, and Porter stemming (`NLTK` + `scikit-learn`).
  - **TF-IDF + Cosine Similarity** job-description matching with n-grams `(1, 2)`.
  - Boundary-aware **Technical Skill Extraction** across 7 domains (Languages, Frontend, Backend, AI/ML & NLP, Databases, Cloud/DevOps, Testing).
  - **Entity & Structure Audit**: Extracts candidate name, email, phone, GitHub/LinkedIn, estimated years of experience, resume sections, quantified metrics, and strong action verbs.
- **ATS Readiness Score (0–100)**: Interpretable weighted breakdown + prioritized recommendations (High / Medium / Low).
- **Preset Job Roles & Sample Resume**: Test immediately with built-in roles or paste your own custom Job Description.

## Project Structure

```text
ai-resume-analyzer/
├── backend/
│   ├── main.py          # FastAPI server (/api/health, /api/roles, /api/analyze)
│   ├── nlp_engine.py    # Python NLP parsing, TF-IDF matching, ATS scoring
│   ├── roles_data.py    # Preset job descriptions & sample resume
│   ├── test_nlp.py      # Backend API & NLP tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── components/
│   ├── index.html
│   ├── package.json
│   └── vite.config.js   # Proxies /api -> http://127.0.0.1:8000
└── start.ps1            # One-command launcher for Windows PowerShell
```

## How to Run

### Option 1: Quick Launch (PowerShell)
```powershell
.\start.ps1
```

### Option 2: Run Manually in Two Terminals

**Terminal 1 — Python NLP Backend:**
```powershell
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 — React Frontend:**
```powershell
cd frontend
npm install
npm run dev
```

Then open **http://localhost:5173** in your browser.

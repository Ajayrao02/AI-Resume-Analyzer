"""FastAPI backend exposing the Python NLP Resume Analyzer endpoints."""

from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from nlp_engine import analyze_resume_text, extract_text_from_bytes
from roles_data import PRESET_ROLES, SAMPLE_RESUME_TEXT

app = FastAPI(
    title="AI Resume Analyzer API",
    description="Python NLP resume parser, ATS scorer, and TF-IDF job matcher.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok", "engine": "python-nlp-tfidf-nltk"}


@app.get("/api/roles")
def get_preset_roles():
    """Return preset target job roles and sample resume text."""
    return {
        "roles": PRESET_ROLES,
        "sample_resume": SAMPLE_RESUME_TEXT,
    }


@app.post("/api/analyze")
async def analyze_resume(
    file: Optional[UploadFile] = File(default=None),
    resume_text: str = Form(default=""),
    job_description: str = Form(default=""),
    preset_role: str = Form(default=""),
):
    """Analyze an uploaded resume file (PDF/DOCX/TXT) or pasted resume text."""
    resolved_jd = job_description.strip()
    if not resolved_jd and preset_role and preset_role in PRESET_ROLES:
        resolved_jd = PRESET_ROLES[preset_role]["description"]

    if file is not None and file.filename:
        raw_bytes = await file.read()
        if not raw_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")
        try:
            extracted_text = extract_text_from_bytes(raw_bytes, file.filename)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Could not parse '{file.filename}'. Try a text-based PDF, DOCX, or TXT file.",
            ) from exc
        source_name = file.filename
    else:
        extracted_text = resume_text
        source_name = "pasted_resume.txt"

    if not extracted_text or len(extracted_text.strip()) < 40:
        raise HTTPException(
            status_code=400,
            detail="Please upload a valid resume file or paste at least 40 characters of resume text.",
        )

    try:
        analysis = analyze_resume_text(
            resume_text=extracted_text,
            job_description=resolved_jd,
            filename=source_name,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return analysis


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

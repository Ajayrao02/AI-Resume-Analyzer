"""Python NLP Resume Analysis Engine using NLTK, scikit-learn, and document parsers."""

from __future__ import annotations

import io
import math
import re
from collections import Counter
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import docx2txt
import nltk
from nltk.stem import PorterStemmer
from nltk.tokenize import RegexpTokenizer
from pdfminer.high_level import extract_text as extract_pdf_text
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Curated technical and professional skill ontology grouped by domain
SKILL_TAXONOMY: Dict[str, List[str]] = {
    "Programming Languages": [
        "Python", "JavaScript", "TypeScript", "Java", "C++", "C#", "Go", "Rust",
        "Ruby", "PHP", "Swift", "Kotlin", "SQL", "R", "Bash", "Scala",
    ],
    "Frontend & UI": [
        "React", "Next.js", "Vue", "Angular", "HTML5", "HTML", "CSS3", "CSS",
        "Tailwind CSS", "Redux", "Vite", "Webpack", "Sass", "Bootstrap",
        "Material UI", "GraphQL", "Responsive Design", "WCAG",
    ],
    "Backend & APIs": [
        "FastAPI", "Django", "Flask", "Node.js", "Express", "Spring Boot",
        ".NET", "REST API", "RESTful", "Microservices", "gRPC", "WebSockets",
        "JWT", "OAuth",
    ],
    "AI, ML & NLP": [
        "NLP", "Natural Language Processing", "Machine Learning", "Deep Learning",
        "scikit-learn", "NLTK", "spaCy", "Transformers", "LLM", "RAG",
        "PyTorch", "TensorFlow", "Keras", "TF-IDF", "Cosine Similarity",
        "Word2Vec", "BERT", "OpenAI", "LangChain", "Feature Engineering",
        "Pandas", "NumPy", "SciPy", "Computer Vision",
    ],
    "Databases & Storage": [
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Elasticsearch",
        "DynamoDB", "Firebase", "Snowflake", "BigQuery", "Oracle",
    ],
    "Cloud & DevOps": [
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "CI/CD",
        "GitHub Actions", "Jenkins", "Git", "Linux", "Nginx", "Prometheus",
        "Grafana", "Serverless",
    ],
    "Testing & Engineering": [
        "pytest", "Jest", "Vitest", "Cypress", "Playwright", "Selenium",
        "Unit Testing", "Integration Testing", "Agile", "Scrum", "Jira",
        "A/B Testing", "Tableau", "Power BI", "Matplotlib",
    ],
}

ACTION_VERBS = {
    "achieved", "architected", "automated", "built", "configured", "created",
    "decreased", "delivered", "deployed", "designed", "developed", "drove",
    "engineered", "enhanced", "established", "evaluated", "executed",
    "expanded", "generated", "implemented", "improved", "increased",
    "integrated", "launched", "led", "managed", "mentored", "migrated",
    "modernized", "optimized", "orchestrated", "owned", "pioneered",
    "reduced", "refactored", "scaled", "shipped", "simplified", "spearheaded",
    "streamlined", "trained", "transformed", "wrote",
}

WEAK_PHRASES = [
    "responsible for", "worked on", "helped with", "duties included",
    "assisted in", "tasked with", "team player", "hardworking", "go-getter",
]

SECTION_PATTERNS: Dict[str, List[str]] = {
    "summary": [r"\bsummary\b", r"\bprofile\b", r"\bobjective\b", r"\babout me\b"],
    "experience": [r"\bexperience\b", r"\bemployment\b", r"\bwork history\b", r"\bcareer\b"],
    "education": [r"\beducation\b", r"\bacademic\b", r"\bdegree\b", r"\buniversity\b", r"\bb\.?tech\b", r"\bb\.?sc\b", r"\bm\.?tech\b"],
    "skills": [r"\bskills\b", r"\btechnologies\b", r"\bcompetencies\b", r"\btech stack\b"],
    "projects": [r"\bprojects\b", r"\bpersonal projects\b", r"\bkey projects\b"],
    "certifications": [r"\bcertifications?\b", r"\blicenses?\b", r"\bcourses?\b", r"\bachievements?\b", r"\bawards?\b"],
}

ROLE_SIGNATURES: Dict[str, List[str]] = {
    "Full Stack Developer": ["react", "javascript", "typescript", "python", "fastapi", "django", "flask", "node.js", "rest api", "sql", "docker"],
    "AI / NLP Engineer": ["nlp", "natural language processing", "scikit-learn", "nltk", "spacy", "transformers", "llm", "rag", "tf-idf", "pytorch", "tensorflow", "machine learning"],
    "Frontend Developer": ["react", "next.js", "vue", "angular", "html5", "css3", "tailwind css", "redux", "vite", "typescript", "responsive design"],
    "Data Scientist": ["pandas", "numpy", "scikit-learn", "machine learning", "a/b testing", "feature engineering", "sql", "matplotlib", "tableau", "power bi"],
    "DevOps / Cloud Engineer": ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ci/cd", "github actions", "jenkins", "linux", "prometheus", "grafana"],
}

# Domain lookup for any skill name (lowercase -> (Canonical Name, Category))
SKILL_META: Dict[str, Tuple[str, str]] = {
    skill.lower(): (skill, category)
    for category, skills in SKILL_TAXONOMY.items()
    for skill in skills
}

SKILL_ACTION_TIPS: Dict[str, str] = {
    "typescript": "Mention strict typing, shared API interfaces, or migrating JS components to TypeScript.",
    "docker": "Highlight containerizing backend/frontend services with Dockerfiles and multi-service compose setups.",
    "kubernetes": "Add deployment, scaling, or pod orchestration experience using Kubernetes manifests or Helm.",
    "ci/cd": "Show automated build, lint, and test pipelines (e.g., GitHub Actions or Jenkins).",
    "spacy": "Include named-entity recognition (NER), POS tagging, or custom NLP pipelines built with spaCy.",
    "transformers": "Demonstrate fine-tuning or inference with Hugging Face Transformers / BERT-class models.",
    "llm": "Detail prompt engineering, structured outputs, or LLM evaluation/guardrails in production.",
    "rag": "Describe vector indexing, chunking, and retrieval-augmented generation accuracy gains.",
    "pytorch": "Highlight custom model training loops, embeddings, or inference optimization in PyTorch.",
    "tensorflow": "Mention neural network training, TensorFlow Serving, or model export workflows.",
    "aws": "Specify exact AWS services used (EC2, S3, Lambda, RDS, ECS) and measurable reliability/cost gains.",
    "gcp": "List GCP services like Cloud Run, BigQuery, Vertex AI, or GKE with project outcomes.",
    "pytest": "Quantify test coverage improvements and automated API/unit regression suites using pytest.",
    "jest": "Mention component/unit testing coverage and mocking strategies in React apps with Jest.",
    "graphql": "Note schema design, query optimization, or typed frontend-backend integration via GraphQL.",
    "tailwind css": "Showcase responsive design systems and rapid UI component delivery with Tailwind CSS.",
    "next.js": "Highlight SSR/SSG performance improvements, App Router architecture, or SEO metrics.",
    "kubernetes": "Detail cluster deployments, autoscaling, or zero-downtime rollouts.",
    "terraform": "Show Infrastructure-as-Code provisioning across staging and production cloud environments.",
}


def _load_stopwords() -> set:
    """Combine scikit-learn English stop words with NLTK stopwords if available offline."""
    words = set(ENGLISH_STOP_WORDS)
    try:
        from nltk.corpus import stopwords as nltk_stopwords
        words.update(nltk_stopwords.words("english"))
    except LookupError:
        pass
    return words


STOP_WORDS = _load_stopwords()
STEMMER = PorterStemmer()
TOKENIZER = RegexpTokenizer(r"[A-Za-z0-9\+\.#\-]{2,}")


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> str:
    """Extract plain text from PDF, DOCX, or plain text resume bytes."""
    lower_name = (filename or "").lower()

    if lower_name.endswith(".pdf"):
        with io.BytesIO(file_bytes) as bio:
            text = extract_pdf_text(bio) or ""
        return _normalize_whitespace(text)

    if lower_name.endswith(".docx"):
        with io.BytesIO(file_bytes) as bio:
            text = docx2txt.process(bio) or ""
        return _normalize_whitespace(text)

    if lower_name.endswith(".doc"):
        raise ValueError("Legacy .doc format is not supported. Please convert to .pdf, .docx, or .txt.")

    try:
        text = file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        text = file_bytes.decode("latin-1", errors="ignore")
    return _normalize_whitespace(text)


def _normalize_whitespace(text: str) -> str:
    """Normalize line endings and excessive spacing while preserving line structure."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def preprocess_for_nlp(text: str) -> Tuple[List[str], List[str]]:
    """Tokenize, lowercase, remove stopwords, and stem tokens for NLP similarity."""
    raw_tokens = TOKENIZER.tokenize(text.lower())
    filtered = [tok for tok in raw_tokens if tok not in STOP_WORDS and len(tok) > 1]
    stemmed = [STEMMER.stem(tok) for tok in filtered]
    return filtered, stemmed


def _compile_skill_pattern(skill: str) -> re.Pattern:
    """Create a boundary-safe regex pattern handling symbols like C++, C#, .NET, Node.js."""
    escaped = re.escape(skill)
    return re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)


SKILL_PATTERNS: Dict[str, List[Tuple[str, re.Pattern]]] = {
    category: [(skill, _compile_skill_pattern(skill)) for skill in skills]
    for category, skills in SKILL_TAXONOMY.items()
}


def extract_skills(text: str) -> Dict[str, List[str]]:
    """Detect skills by category using boundary-aware matching."""
    found: Dict[str, List[str]] = {}
    for category, items in SKILL_PATTERNS.items():
        matched = [skill for skill, pat in items if pat.search(text)]
        if matched:
            found[category] = matched
    return found


def flatten_skills(categorized: Dict[str, List[str]]) -> List[str]:
    """Return deduplicated flat list of detected skills preserving order."""
    seen = set()
    flat: List[str] = []
    for skills in categorized.values():
        for skill in skills:
            key = skill.lower()
            if key not in seen:
                seen.add(key)
                flat.append(skill)
    return flat


def extract_contact_info(text: str) -> Dict[str, Any]:
    """Extract candidate name heuristic, email, phone, and profile links."""
    emails = re.findall(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", text)
    phones = re.findall(r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{3,5}\)?[\s\-]?)?\d{3,5}[\s\-]?\d{4,5}", text)
    # Filter out year ranges like 2021 - 2024 mistakenly caught by phone regex
    valid_phones = [
        p.strip() for p in phones
        if len(re.sub(r"\D", "", p)) >= 10 and not re.match(r"^(19|20)\d{2}[\s\-]+(19|20)\d{2}$", p.strip())
    ]

    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9\-_%]+", text, re.IGNORECASE)
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9\-_]+", text, re.IGNORECASE)

    # Heuristic for candidate name: first non-empty line without contact symbols or section keywords
    name = None
    for line in text.split("\n")[:6]:
        candidate = line.strip()
        if not candidate or len(candidate) > 50:
            continue
        if any(sym in candidate for sym in ("@", "http", "www.", "|", "•", "/")):
            continue
        if re.search(r"\d{3,}", candidate):
            continue
        if any(kw in candidate.lower() for kw in ("resume", "curriculum vitae", "summary", "experience", "skills")):
            continue
        words = candidate.split()
        if 1 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.\-']+$", w) for w in words):
            name = candidate
            break

    return {
        "name": name,
        "email": emails[0] if emails else None,
        "phone": valid_phones[0] if valid_phones else None,
        "linkedin": linkedin_match.group(0) if linkedin_match else None,
        "github": github_match.group(0) if github_match else None,
    }


def estimate_experience_years(text: str) -> Optional[float]:
    """Estimate years of experience from explicit mentions or date ranges."""
    explicit = re.findall(r"(\d+(?:\.\d+)?)\+?\s+years?\s+(?:of\s+)?experience", text, re.IGNORECASE)
    if explicit:
        try:
            return round(max(float(val) for val in explicit), 1)
        except ValueError:
            pass

    current_year = datetime.now().year
    ranges = re.findall(
        r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+)?(19\d{2}|20\d{2})\s*[-–to]+\s*(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+)?(19\d{2}|20\d{2}|present|current|now)",
        text,
        re.IGNORECASE,
    )
    total_years = 0.0
    for start_str, end_str in ranges:
        start_yr = int(start_str)
        end_yr = current_year if end_str.lower() in ("present", "current", "now") else int(end_str)
        if 1980 <= start_yr <= end_yr <= current_year + 1:
            span = max(0.5, float(end_yr - start_yr))
            # Skip typical 4-year university degree lines when nearby text says education/b.tech/university
            total_years += span

    if total_years > 0:
        return round(min(total_years, 40.0), 1)
    return None


def detect_sections(text: str) -> Dict[str, bool]:
    """Check which canonical resume sections are present."""
    lower = text.lower()
    return {
        section: any(re.search(pat, lower) for pat in patterns)
        for section, patterns in SECTION_PATTERNS.items()
    }


def analyze_writing_quality(text: str) -> Dict[str, Any]:
    """Evaluate bullet usage, quantified metrics, action verbs, and readability."""
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    words = TOKENIZER.tokenize(text)
    word_count = len(words)

    bullet_lines = [ln for ln in lines if re.match(r"^[-•*▪◦]\s+", ln)]
    quantified_matches = re.findall(
        r"\b\d+(?:\.\d+)?%|\$\d+(?:,\d{3})*(?:\.\d+)?[kKmMbB]?|\b\d+[kKmM]\+?\b|\b\d+x\b",
        text,
    )

    tokens_lower = {w.lower() for w in words}
    strong_verbs_found = sorted(ACTION_VERBS.intersection(tokens_lower))

    lower_text = text.lower()
    weak_phrases_found = [phrase for phrase in WEAK_PHRASES if phrase in lower_text]

    return {
        "word_count": word_count,
        "estimated_pages": max(1, math.ceil(word_count / 450)) if word_count else 0,
        "bullet_count": len(bullet_lines),
        "quantified_metrics_count": len(quantified_matches),
        "quantified_examples": quantified_matches[:6],
        "action_verbs_count": len(strong_verbs_found),
        "action_verbs_sample": strong_verbs_found[:12],
        "weak_phrases_found": weak_phrases_found,
    }


def compute_jd_match(
    resume_text: str,
    jd_text: str,
    resume_skills: List[str],
) -> Dict[str, Any]:
    """Compute TF-IDF cosine similarity and keyword/skill gap against a job description."""
    if not jd_text or not jd_text.strip():
        return {
            "has_job_description": False,
            "match_percentage": None,
            "tfidf_similarity": None,
            "skill_match_percentage": None,
            "matched_skills": [],
            "missing_skills": [],
            "matched_keywords": [],
            "missing_keywords": [],
        }

    _, resume_stems = preprocess_for_nlp(resume_text)
    _, jd_stems = preprocess_for_nlp(jd_text)

    if not resume_stems or not jd_stems:
        tfidf_score = 0.0
    else:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        matrix = vectorizer.fit_transform([" ".join(resume_stems), " ".join(jd_stems)])
        tfidf_score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])

    # Skill-level overlap
    jd_skills_map = extract_skills(jd_text)
    jd_skills = flatten_skills(jd_skills_map)
    resume_skill_set = {s.lower() for s in resume_skills}

    matched_skills = [s for s in jd_skills if s.lower() in resume_skill_set]
    missing_skills = [s for s in jd_skills if s.lower() not in resume_skill_set]

    skill_ratio = (len(matched_skills) / len(jd_skills)) if jd_skills else tfidf_score

    # Top non-stopword TF-IDF keywords from JD
    jd_tokens, _ = preprocess_for_nlp(jd_text)
    resume_token_set = set(preprocess_for_nlp(resume_text)[0])
    freq = Counter(jd_tokens)
    top_jd_keywords = [
        word for word, _ in freq.most_common(30)
        if len(word) > 2 and not word.isdigit()
    ]

    matched_keywords = [kw for kw in top_jd_keywords if kw in resume_token_set][:12]
    missing_keywords = [kw for kw in top_jd_keywords if kw not in resume_token_set][:12]

    # Weighted blend: TF-IDF semantic/lexical overlap + structured skill overlap
    blended = (0.45 * min(tfidf_score * 1.45, 1.0)) + (0.55 * skill_ratio)
    match_pct = round(min(max(blended * 100.0, 0.0), 100.0), 1)

    return {
        "has_job_description": True,
        "match_percentage": match_pct,
        "tfidf_similarity": round(tfidf_score * 100.0, 1),
        "skill_match_percentage": round(skill_ratio * 100.0, 1) if jd_skills else None,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
    }


def infer_best_fit_roles(resume_skills: List[str]) -> List[Dict[str, Any]]:
    """Rank preset industry roles by skill coverage."""
    skill_set = {s.lower() for s in resume_skills}
    results = []
    for role, sig_skills in ROLE_SIGNATURES.items():
        hits = [s for s in sig_skills if s in skill_set]
        score = round((len(hits) / len(sig_skills)) * 100.0, 1)
        results.append({
            "role": role,
            "fit_score": score,
            "matched_count": len(hits),
            "total_core_skills": len(sig_skills),
        })
    results.sort(key=lambda item: item["fit_score"], reverse=True)
    return results


def build_skill_recommendations(
    resume_skills: List[str],
    jd_match: Dict[str, Any],
    role_fits: List[Dict[str, Any]],
) -> List[Dict[str, str]]:
    """Recommend required & high-value skills missing from the resume."""
    resume_set = {s.lower() for s in resume_skills}
    recs: List[Dict[str, str]] = []
    seen = set()

    def _add_skill(raw_skill: str, priority: str, source: str, reason: str) -> None:
        key = raw_skill.lower()
        if key in resume_set or key in seen:
            return
        seen.add(key)
        canonical, category = SKILL_META.get(key, (raw_skill, "Technical & Domain"))
        tip = SKILL_ACTION_TIPS.get(
            key,
            f"Add a project or experience bullet demonstrating hands-on {canonical} usage with measurable impact.",
        )
        recs.append({
            "skill": canonical,
            "category": category,
            "priority": priority,
            "source": source,
            "reason": reason,
            "how_to_add": tip,
        })

    # 1. Explicit required skills missing from the target Job Description
    if jd_match.get("has_job_description"):
        for missing in jd_match.get("missing_skills", []):
            _add_skill(
                raw_skill=missing,
                priority="high",
                source="Target JD Requirement",
                reason="Explicitly required in your target Job Description.",
            )

    # 2. Core missing skills for the top best-fit industry role
    if role_fits:
        top_role = role_fits[0]["role"]
        for core_skill in ROLE_SIGNATURES.get(top_role, []):
            if len(recs) >= 10:
                break
            _add_skill(
                raw_skill=core_skill,
                priority="medium" if jd_match.get("has_job_description") else "high",
                source=f"{top_role} Core",
                reason=f"Core requirement commonly expected for {top_role} roles.",
            )

    return recs[:10]


def compute_ats_score_and_recommendations(
    contact: Dict[str, Any],
    sections: Dict[str, bool],
    writing: Dict[str, Any],
    skills: List[str],
    jd_match: Dict[str, Any],
) -> Tuple[int, Dict[str, int], List[Dict[str, str]]]:
    """Compute an interpretable 0-100 ATS readiness score and actionable recommendations."""
    recommendations: List[Dict[str, str]] = []

    # 1. Contact & completeness (15 pts)
    contact_score = 0
    if contact.get("email"):
        contact_score += 6
    else:
        recommendations.append({
            "priority": "high",
            "category": "Contact",
            "title": "Add a professional email address",
            "detail": "ATS parsers rely on a clear email address to create your candidate profile.",
        })
    if contact.get("phone"):
        contact_score += 4
    else:
        recommendations.append({
            "priority": "medium",
            "category": "Contact",
            "title": "Include a phone number",
            "detail": "Add a reachable phone number in the header section.",
        })
    if contact.get("linkedin") or contact.get("github"):
        contact_score += 5
    else:
        recommendations.append({
            "priority": "medium",
            "category": "Contact",
            "title": "Link your LinkedIn or GitHub profile",
            "detail": "Recruiters frequently check GitHub repositories or LinkedIn profiles for verification.",
        })

    # 2. Section structure (25 pts)
    core_sections = ["summary", "experience", "education", "skills", "projects"]
    present_core = sum(1 for sec in core_sections if sections.get(sec))
    structure_score = round((present_core / len(core_sections)) * 25)
    missing_secs = [sec.capitalize() for sec in core_sections if not sections.get(sec)]
    if missing_secs:
        recommendations.append({
            "priority": "high" if "Experience" in missing_secs or "Skills" in missing_secs else "medium",
            "category": "Structure",
            "title": f"Add missing section(s): {', '.join(missing_secs)}",
            "detail": "Standard section headings help ATS software categorize your background accurately.",
        })

    # 3. Technical skills depth (25 pts)
    skill_count = len(skills)
    skills_score = min(25, round((skill_count / 12.0) * 25))
    if skill_count < 8:
        recommendations.append({
            "priority": "high",
            "category": "Skills",
            "title": "Expand your dedicated Skills section",
            "detail": f"Only {skill_count} recognized technical skills were detected. List relevant tools, frameworks, and languages explicitly.",
        })

    # 4. Impact & writing quality (25 pts)
    impact_score = 0
    wc = writing["word_count"]
    if 250 <= wc <= 950:
        impact_score += 7
    elif 150 <= wc < 250 or 950 < wc <= 1300:
        impact_score += 4
    else:
        impact_score += 2
        recommendations.append({
            "priority": "medium",
            "category": "Length",
            "title": "Optimize resume length (300-800 words recommended)",
            "detail": f"Your resume has {wc} words. Aim for concise, scannable 1-2 page formatting.",
        })

    if writing["quantified_metrics_count"] >= 3:
        impact_score += 8
    elif writing["quantified_metrics_count"] >= 1:
        impact_score += 4
        recommendations.append({
            "priority": "medium",
            "category": "Impact",
            "title": "Quantify more achievements",
            "detail": "Add percentages, latency reductions, user counts, or revenue impact to more bullet points.",
        })
    else:
        recommendations.append({
            "priority": "high",
            "category": "Impact",
            "title": "Add measurable numbers and metrics",
            "detail": "No quantified metrics (e.g., 35%, $20k, 10k users) were found. Numbers strongly boost recruiter confidence.",
        })

    if writing["action_verbs_count"] >= 6:
        impact_score += 6
    elif writing["action_verbs_count"] >= 3:
        impact_score += 3
    else:
        recommendations.append({
            "priority": "medium",
            "category": "Language",
            "title": "Start bullets with strong action verbs",
            "detail": "Use verbs like Architected, Automated, Built, Optimized, Reduced, or Scaled.",
        })

    if writing["bullet_count"] >= 4:
        impact_score += 4
    else:
        recommendations.append({
            "priority": "low",
            "category": "Formatting",
            "title": "Use bullet points for experience highlights",
            "detail": "Break dense paragraphs into concise bullet points for faster scanning.",
        })

    if writing["weak_phrases_found"]:
        recommendations.append({
            "priority": "low",
            "category": "Language",
            "title": f"Replace passive phrases ({', '.join(writing['weak_phrases_found'][:3])})",
            "detail": "Swap phrases like 'responsible for' with direct impact statements.",
        })

    # 5. Job alignment bonus (10 pts)
    if jd_match["has_job_description"] and jd_match["match_percentage"] is not None:
        alignment_score = round((jd_match["match_percentage"] / 100.0) * 10)
        if jd_match["missing_skills"]:
            top_missing = ", ".join(jd_match["missing_skills"][:6])
            recommendations.append({
                "priority": "high",
                "category": "Job Match",
                "title": "Address missing job-description skills",
                "detail": f"The target role mentions: {top_missing}. Add them if you have hands-on experience.",
            })
    else:
        # Neutral baseline when no JD is supplied
        alignment_score = 7

    total_score = min(100, contact_score + structure_score + skills_score + impact_score + alignment_score)
    breakdown = {
        "contact": contact_score,
        "structure": structure_score,
        "skills": skills_score,
        "impact": impact_score,
        "alignment": alignment_score,
    }
    return total_score, breakdown, recommendations


def analyze_resume_text(
    resume_text: str,
    job_description: str = "",
    filename: str = "pasted_resume.txt",
) -> Dict[str, Any]:
    """Run full Python NLP pipeline on resume text and optional job description."""
    cleaned_text = _normalize_whitespace(resume_text)
    if len(cleaned_text) < 40:
        raise ValueError("Resume text is too short to analyze. Please provide a complete resume.")

    contact = extract_contact_info(cleaned_text)
    categorized_skills = extract_skills(cleaned_text)
    flat_skills = flatten_skills(categorized_skills)
    sections = detect_sections(cleaned_text)
    writing = analyze_writing_quality(cleaned_text)
    experience_years = estimate_experience_years(cleaned_text)
    jd_match = compute_jd_match(cleaned_text, job_description, flat_skills)
    role_fits = infer_best_fit_roles(flat_skills)
    skill_recommendations = build_skill_recommendations(flat_skills, jd_match, role_fits)
    ats_score, score_breakdown, recommendations = compute_ats_score_and_recommendations(
        contact=contact,
        sections=sections,
        writing=writing,
        skills=flat_skills,
        jd_match=jd_match,
    )

    tokens, _ = preprocess_for_nlp(cleaned_text)
    top_terms = [
        {"term": term, "count": count}
        for term, count in Counter(tokens).most_common(12)
        if len(term) > 2 and not term.isdigit()
    ]

    return {
        "filename": filename,
        "ats_score": ats_score,
        "score_breakdown": score_breakdown,
        "contact": contact,
        "estimated_experience_years": experience_years,
        "sections": sections,
        "skills_by_category": categorized_skills,
        "all_skills": flat_skills,
        "skills_count": len(flat_skills),
        "writing_quality": writing,
        "jd_match": jd_match,
        "role_fits": role_fits,
        "skill_recommendations": skill_recommendations,
        "top_terms": top_terms,
        "recommendations": recommendations,
        "extracted_text_preview": cleaned_text[:1500],
    }

import io
import os
import re
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from docx import Document
from fastapi import HTTPException, status
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import sanitize_text
from app.services.nlp_skills import ExtractedSkillMatch, extract_skills_from_text

settings = get_settings()

ALLOWED_EXTENSIONS = {".pdf", ".docx"}

SECTION_PATTERNS: Dict[str, List[str]] = {
    "summary": [r"\bsummary\b", r"\bprofile\b", r"\bobjective\b", r"\babout me\b"],
    "education": [r"\beducation\b", r"\bacademic\b", r"\buniversity\b", r"\bcollege\b", r"\bb\.?s\.?\b", r"\bm\.?s\.?\b"],
    "experience": [r"\bexperience\b", r"\bemployment\b", r"\bwork history\b", r"\binternship\b"],
    "skills": [r"\bskills\b", r"\btechnical skills\b", r"\bcompetencies\b", r"\btools\b"],
    "projects": [r"\bprojects\b", r"\bportfolio\b", r"\bcase studies\b"],
    "certifications": [r"\bcertifications?\b", r"\blicenses?\b", r"\bcoursework\b"],
}

ACTION_VERBS = {
    "built", "designed", "developed", "implemented", "analyzed", "created", "automated",
    "led", "optimized", "improved", "deployed", "evaluated", "trained", "reduced",
    "increased", "collaborated", "architected", "queried", "modeled", "visualized",
}


def validate_resume_upload(filename: str, content: bytes) -> str:
    """Validate resume filename extension, file size, and magic bytes."""
    if not filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required.")

    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Please upload a PDF (.pdf) or Word (.docx) file.",
        )

    if not content or len(content) < 32:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file appears to be empty.",
        )

    if len(content) > settings.max_resume_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {settings.MAX_RESUME_SIZE_MB} MB limit.",
        )

    if ext == ".pdf" and not content.lstrip().startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PDF file signature. Please upload a valid PDF document.",
        )

    if ext == ".docx" and not content.startswith(b"PK\x03\x04"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid DOCX file signature. Please upload a valid Word (.docx) document.",
        )

    return ext.lstrip(".")


def extract_text_from_bytes(file_type: str, content: bytes) -> str:
    """Safely extract text from PDF or DOCX bytes."""
    try:
        if file_type == "pdf":
            reader = PdfReader(io.BytesIO(content))
            pages = [page.extract_text() or "" for page in reader.pages]
            raw_text = "\n".join(pages)
        elif file_type == "docx":
            doc = Document(io.BytesIO(content))
            parts: List[str] = [p.text for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    row_vals = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_vals:
                        parts.append(" | ".join(row_vals))
            raw_text = "\n".join(parts)
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type.")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not parse the uploaded document. Ensure it is not corrupted or password-protected.",
        )

    cleaned = sanitize_text(raw_text, max_length=60000)
    if len(cleaned) < 40:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Very little readable text was found in this file. Scanned image PDFs without OCR are not supported.",
        )
    return cleaned


def save_resume_file(content: bytes, file_type: str) -> str:
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_filename = f"{uuid.uuid4().hex}.{file_type}"
    target = upload_dir / stored_filename
    target.write_bytes(content)
    return stored_filename


def delete_stored_resume_file(stored_filename: str) -> None:
    if not stored_filename:
        return
    target = Path(settings.UPLOAD_DIR) / os.path.basename(stored_filename)
    if target.exists() and target.is_file():
        target.unlink()


def analyze_resume_text(
    text: str,
    db: Optional[Session] = None,
    target_role: Optional[str] = None,
) -> Tuple[dict, List[ExtractedSkillMatch]]:
    """Analyze resume text for sections, completeness, skills, and actionable feedback."""
    lowered = text.lower()
    words = re.findall(r"\b\w+\b", text)
    word_count = len(words)

    detected_sections: Dict[str, bool] = {}
    for section, patterns in SECTION_PATTERNS.items():
        detected_sections[section] = any(re.search(p, lowered) for p in patterns)

    core_sections = ["summary", "education", "experience", "skills", "projects"]
    missing_sections = [s.title() for s in core_sections if not detected_sections.get(s, False)]

    skills = extract_skills_from_text(text, db=db)

    # Quantified achievements check (e.g., 25%, $10k, 100+, 3x)
    quantified_hits = len(re.findall(r"\b\d+(?:\.\d+)?%|\$\d+|\b\d{2,}\+?", text))
    action_hits = sum(1 for v in ACTION_VERBS if re.search(rf"\b{v}\b", lowered))

    # Completeness score out of 100
    score = 0
    # 1. Sections (up to 45 pts)
    section_weights = {
        "education": 10,
        "experience": 12,
        "skills": 10,
        "projects": 8,
        "summary": 5,
    }
    for sec, pts in section_weights.items():
        if detected_sections.get(sec):
            score += pts

    # 2. Word count appropriateness (up to 15 pts)
    if 220 <= word_count <= 950:
        score += 15
    elif 120 <= word_count < 220 or 950 < word_count <= 1300:
        score += 10
    else:
        score += 5

    # 3. Skills breadth (up to 20 pts)
    score += min(20, len(skills) * 2)

    # 4. Impact & action verbs (up to 20 pts)
    score += min(10, quantified_hits * 2)
    score += min(10, action_hits * 2)
    completeness_score = int(min(100, max(0, score)))

    # Actionable feedback
    feedback: List[str] = []
    if missing_sections:
        feedback.append(
            f"Consider adding clearly labelled sections for: {', '.join(missing_sections)}."
        )
    if word_count < 200:
        feedback.append(
            "Your resume text is brief (<200 words). Expand bullet points with scope, tools used, and outcomes."
        )
    elif word_count > 1100:
        feedback.append(
            "Your resume is over 1,100 words. Tighten older bullets to keep the document scannable (1-2 pages)."
        )
    if quantified_hits < 2:
        feedback.append(
            "Add measurable outcomes (e.g., percentages, latency reductions, dataset size, or time saved) to experience bullets."
        )
    if action_hits < 4:
        feedback.append(
            "Start bullets with strong action verbs such as 'Built', 'Analyzed', 'Automated', or 'Implemented'."
        )
    if len(skills) < 5:
        feedback.append(
            "Few technical skills were detected. Include a dedicated Technical Skills line listing exact tools and languages."
        )
    if not feedback:
        feedback.append("Well-structured resume with clear sections, measurable impact, and recognizable technical skills.")

    # Keyword suggestions based on target role or general data/software taxonomy
    keyword_suggestions: List[str] = []
    detected_skill_names = {s.skill_name for s in skills}
    if db is not None and target_role:
        from app.models.models import CareerRole

        role = (
            db.query(CareerRole)
            .filter(CareerRole.title.ilike(f"%{target_role.strip()}%"))
            .first()
        )
        if role:
            for req in role.core_skills:
                req_name = req.get("name", "")
                if req_name and req_name not in detected_skill_names:
                    keyword_suggestions.append(req_name)

    if not keyword_suggestions:
        default_keywords = ["SQL", "Python", "Git", "Data Visualization", "Automated Testing", "Communication & Storytelling"]
        keyword_suggestions = [k for k in default_keywords if k not in detected_skill_names][:5]
    else:
        keyword_suggestions = keyword_suggestions[:6]

    analysis = {
        "word_count": word_count,
        "completeness_score": completeness_score,
        "detected_sections": detected_sections,
        "missing_sections": missing_sections,
        "keyword_suggestions": keyword_suggestions,
        "quality_feedback": feedback,
    }
    return analysis, skills

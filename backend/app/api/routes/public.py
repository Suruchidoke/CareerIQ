from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import sanitize_text
from app.models.models import AssessmentCategory, CareerRole
from app.services.job_feed import fetch_job_listings
from app.services.matching_engine import analyze_job_match, compute_skill_gap
from app.services.nlp_skills import extract_skills_from_text
from app.services.resume_parser import (
    analyze_resume_text,
    extract_text_from_bytes,
    validate_resume_upload,
)
from app.services.roadmap_generator import generate_personalized_roadmap

router = APIRouter(prefix="/api/public", tags=["Guest / Public Tools"])
settings = get_settings()

SAMPLE_RESUMES_META = [
    {
        "id": "data-analyst",
        "label": "Jordan Patel — Data Analyst Intern",
        "filename": "sample_data_analyst_resume.txt",
        "target_role": "Data Analyst",
    },
    {
        "id": "software-engineer",
        "label": "Maya Chen — Full-Stack Software Engineer",
        "filename": "sample_software_engineer_resume.txt",
        "target_role": "Full-Stack Engineer",
    },
    {
        "id": "ml-engineer",
        "label": "Arjun Rao — Machine Learning Engineer",
        "filename": "sample_ml_engineer_resume.txt",
        "target_role": "ML Engineer",
    },
    {
        "id": "financial-analyst",
        "label": "Priya Nair — Financial Analyst (FP&A)",
        "filename": "sample_financial_analyst_resume.txt",
        "target_role": "Financial Analyst",
    },
    {
        "id": "digital-marketer",
        "label": "Elena Gomez — Digital Marketing Specialist",
        "filename": "sample_digital_marketer_resume.txt",
        "target_role": "Digital Marketing Specialist",
    },
]


class GuestResumeTextRequest(BaseModel):
    resume_text: str = Field(..., min_length=40, max_length=60000)
    filename: str = Field("pasted_resume.txt", max_length=160)
    target_role: Optional[str] = Field(None, max_length=120)


class GuestJobMatchRequest(BaseModel):
    resume_text: str = Field(..., min_length=40, max_length=60000)
    title: str = Field(..., min_length=2, max_length=160)
    company: str = Field("", max_length=160)
    job_description: str = Field(..., min_length=40, max_length=30000)


class GuestSkillGapRequest(BaseModel):
    role_slug: str = Field("data-analyst", min_length=2, max_length=80)
    skills: List[str] = Field(default_factory=list, max_length=60)
    resume_text: str = Field("", max_length=60000)


class GuestRoadmapRequest(BaseModel):
    target_role: str = Field("Data Analyst", min_length=2, max_length=120)
    weekly_hours: int = Field(8, ge=2, le=40)
    skills: List[str] = Field(default_factory=list, max_length=60)
    resume_text: str = Field("", max_length=60000)


class GuestAssessmentSubmit(BaseModel):
    category_slug: str = Field(..., min_length=1, max_length=80)
    answers: Dict[int, int]


@router.get("/jobs/listings")
async def public_job_listings(
    q: Optional[str] = Query(None, description="Search keyword"),
    source: str = Query("auto", description="auto | live | sample"),
):
    return await fetch_job_listings(query=q, source=source)


@router.get("/sample-resumes")
def list_sample_resumes():
    sample_dir = settings.data_dir / "sample_resumes"
    items = []
    for meta in SAMPLE_RESUMES_META:
        path = sample_dir / meta["filename"]
        if path.exists():
            items.append(
                {
                    "id": meta["id"],
                    "label": meta["label"],
                    "target_role": meta["target_role"],
                    "text": path.read_text(encoding="utf-8"),
                }
            )
    return items


@router.post(
    "/resume-analyze",
    dependencies=[Depends(rate_limit_dependency("public_resume", settings.RATE_LIMIT_ANALYZE_PER_MINUTE))],
)
async def public_resume_analyze(
    file: UploadFile = File(...),
    target_role: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Stateless guest resume analysis: parses in memory without storing files or PII."""
    content = await file.read()
    safe_name = sanitize_text(file.filename or "resume", max_length=255)
    file_type = validate_resume_upload(safe_name, content)
    extracted_text = extract_text_from_bytes(file_type, content)

    analysis, skills = analyze_resume_text(extracted_text, db=db, target_role=target_role)
    return {
        "original_filename": safe_name,
        "file_type": file_type,
        "file_size_bytes": len(content),
        "extracted_text": extracted_text,
        "word_count": analysis["word_count"],
        "completeness_score": analysis["completeness_score"],
        "detected_sections": analysis["detected_sections"],
        "missing_sections": analysis["missing_sections"],
        "keyword_suggestions": analysis["keyword_suggestions"],
        "quality_feedback": analysis["quality_feedback"],
        "extracted_skills": [
            {
                "skill_name": s.skill_name,
                "category": s.category,
                "confidence": s.confidence,
                "mention_count": s.mention_count,
                "matched_alias": s.matched_alias,
            }
            for s in skills
        ],
        "persisted": False,
    }


@router.post(
    "/resume-analyze-text",
    dependencies=[Depends(rate_limit_dependency("public_resume_text", settings.RATE_LIMIT_ANALYZE_PER_MINUTE))],
)
def public_resume_analyze_text(payload: GuestResumeTextRequest, db: Session = Depends(get_db)):
    clean_text = sanitize_text(payload.resume_text, max_length=60000)
    analysis, skills = analyze_resume_text(clean_text, db=db, target_role=payload.target_role)
    return {
        "original_filename": sanitize_text(payload.filename, max_length=160) or "pasted_resume.txt",
        "file_type": "text",
        "file_size_bytes": len(clean_text.encode("utf-8")),
        "extracted_text": clean_text,
        "word_count": analysis["word_count"],
        "completeness_score": analysis["completeness_score"],
        "detected_sections": analysis["detected_sections"],
        "missing_sections": analysis["missing_sections"],
        "keyword_suggestions": analysis["keyword_suggestions"],
        "quality_feedback": analysis["quality_feedback"],
        "extracted_skills": [
            {
                "skill_name": s.skill_name,
                "category": s.category,
                "confidence": s.confidence,
                "mention_count": s.mention_count,
                "matched_alias": s.matched_alias,
            }
            for s in skills
        ],
        "persisted": False,
    }


@router.post(
    "/job-match",
    dependencies=[Depends(rate_limit_dependency("public_job_match", settings.RATE_LIMIT_ANALYZE_PER_MINUTE))],
)
def public_job_match(payload: GuestJobMatchRequest, db: Session = Depends(get_db)):
    clean_resume = sanitize_text(payload.resume_text, max_length=60000)
    clean_jd = sanitize_text(payload.job_description, max_length=30000)
    extracted = extract_skills_from_text(clean_resume, db=db)
    resume_skills = [
        {
            "skill_name": s.skill_name,
            "category": s.category,
            "confidence": s.confidence,
            "mention_count": s.mention_count,
        }
        for s in extracted
    ]
    result = analyze_job_match(
        resume_text=clean_resume,
        resume_skills=resume_skills,
        job_description_text=clean_jd,
        db=db,
    )
    return {
        "job_title": sanitize_text(payload.title, max_length=160),
        "company": sanitize_text(payload.company, max_length=160),
        **result,
        "persisted": False,
    }


@router.post("/skill-gap")
def public_skill_gap(payload: GuestSkillGapRequest, db: Session = Depends(get_db)):
    role = db.query(CareerRole).filter(CareerRole.slug == payload.role_slug.strip().lower()).first()
    if not role:
        role = db.query(CareerRole).order_by(CareerRole.id).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career role not found.")

    resume_skills = []
    if payload.resume_text.strip():
        extracted = extract_skills_from_text(sanitize_text(payload.resume_text), db=db)
        resume_skills = [
            {
                "skill_name": s.skill_name,
                "category": s.category,
                "confidence": s.confidence,
                "mention_count": s.mention_count,
            }
            for s in extracted
        ]

    return compute_skill_gap(
        role_slug=role.slug,
        role_title=role.title,
        role_core_skills=role.core_skills or [],
        resume_skills=resume_skills,
        profile_skills=payload.skills,
        db=db,
    )


@router.post("/roadmap")
def public_roadmap(payload: GuestRoadmapRequest, db: Session = Depends(get_db)):
    q = payload.target_role.strip()
    role = (
        db.query(CareerRole)
        .filter((CareerRole.slug == q.lower()) | (CareerRole.title.ilike(f"%{q}%")))
        .first()
    )
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target career role not found.")

    resume_skills = []
    if payload.resume_text.strip():
        extracted = extract_skills_from_text(sanitize_text(payload.resume_text), db=db)
        resume_skills = [
            {
                "skill_name": s.skill_name,
                "category": s.category,
                "confidence": s.confidence,
                "mention_count": s.mention_count,
            }
            for s in extracted
        ]

    gap = compute_skill_gap(
        role_slug=role.slug,
        role_title=role.title,
        role_core_skills=role.core_skills or [],
        resume_skills=resume_skills,
        profile_skills=payload.skills,
        db=db,
    )
    generated = generate_personalized_roadmap(role.title, gap["skills"], weekly_hours=payload.weekly_hours)
    return {
        **generated,
        "persisted": False,
    }


@router.post("/assessments/score")
def public_score_assessment(payload: GuestAssessmentSubmit, db: Session = Depends(get_db)):
    category = (
        db.query(AssessmentCategory)
        .filter(AssessmentCategory.slug == payload.category_slug.strip().lower())
        .first()
    )
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment category not found.")

    questions = category.questions
    correct_count = 0
    answers_detail = []
    for q in questions:
        selected = payload.answers.get(q.id, -1)
        is_correct = selected == q.correct_index
        if is_correct:
            correct_count += 1
        answers_detail.append(
            {
                "question_id": q.id,
                "prompt": q.prompt,
                "options": q.options,
                "selected_index": selected,
                "correct_index": q.correct_index,
                "is_correct": is_correct,
                "explanation": q.explanation,
            }
        )

    total_questions = len(questions)
    score_pct = round((correct_count / total_questions) * 100.0, 1) if total_questions else 0.0
    return {
        "id": 0,
        "category_slug": category.slug,
        "category_name": category.name,
        "score_pct": score_pct,
        "correct_count": correct_count,
        "total_questions": total_questions,
        "answers_detail": answers_detail,
        "disclaimer": category.disclaimer,
        "persisted": False,
    }

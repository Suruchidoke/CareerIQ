from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user, sanitize_text
from app.models.models import JobDescription, JobMatch, Resume, User
from app.schemas.schemas import JobAnalyzeRequest, JobMatchOut
from app.services.matching_engine import ATS_DISCLAIMER, analyze_job_match

router = APIRouter(prefix="/api/jobs", tags=["Job Matching"])
settings = get_settings()


def _to_job_match_out(jm: JobMatch) -> JobMatchOut:
    return JobMatchOut(
        id=jm.id,
        resume_id=jm.resume_id,
        resume_filename=jm.resume.original_filename if jm.resume else "Resume",
        job_description_id=jm.job_description_id,
        job_title=jm.job_description.title if jm.job_description else "Job Posting",
        company=jm.job_description.company if jm.job_description else "",
        overall_score=jm.overall_score,
        skill_coverage_score=jm.skill_coverage_score,
        tfidf_similarity_score=jm.tfidf_similarity_score,
        matched_skills=jm.matched_skills or [],
        missing_skills=jm.missing_skills or [],
        relevant_experience=jm.relevant_experience or [],
        suggestions=jm.suggestions or [],
        methodology_note=jm.methodology_note,
        disclaimer=ATS_DISCLAIMER,
        created_at=jm.created_at,
    )


@router.post(
    "/analyze",
    response_model=JobMatchOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("job_analyze", settings.RATE_LIMIT_ANALYZE_PER_MINUTE))],
)
def analyze_job(
    payload: JobAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Selected resume not found for your account.",
        )

    clean_jd = sanitize_text(payload.job_description, max_length=30000)
    clean_title = sanitize_text(payload.title, max_length=160)
    clean_company = sanitize_text(payload.company, max_length=160)

    resume_skills = [
        {
            "skill_name": sk.skill_name,
            "category": sk.category,
            "confidence": sk.confidence,
            "mention_count": sk.mention_count,
        }
        for sk in resume.extracted_skills
    ]

    result = analyze_job_match(
        resume_text=resume.extracted_text,
        resume_skills=resume_skills,
        job_description_text=clean_jd,
        db=db,
    )

    jd = JobDescription(
        user_id=current_user.id,
        title=clean_title,
        company=clean_company,
        raw_text=clean_jd,
        extracted_skills=result["jd_extracted_skills"],
    )
    db.add(jd)
    db.flush()

    jm = JobMatch(
        user_id=current_user.id,
        resume_id=resume.id,
        job_description_id=jd.id,
        overall_score=result["overall_score"],
        skill_coverage_score=result["skill_coverage_score"],
        tfidf_similarity_score=result["tfidf_similarity_score"],
        matched_skills=result["matched_skills"],
        missing_skills=result["missing_skills"],
        relevant_experience=result["relevant_experience"],
        suggestions=result["suggestions"],
        methodology_note=result["methodology_note"],
    )
    db.add(jm)
    db.commit()
    db.refresh(jm)
    return _to_job_match_out(jm)


@router.get("", response_model=List[JobMatchOut])
def list_job_matches(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matches = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .all()
    )
    return [_to_job_match_out(m) for m in matches]


@router.delete("/{match_id}", status_code=status.HTTP_200_OK)
def delete_job_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    jm = (
        db.query(JobMatch)
        .filter(JobMatch.id == match_id, JobMatch.user_id == current_user.id)
        .first()
    )
    if not jm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job match analysis not found.")
    jd = jm.job_description
    if jd and len(jd.matches) <= 1:
        db.delete(jd)
    else:
        db.delete(jm)
    db.commit()
    return {"message": "Saved job match deleted."}

from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import AssessmentAttempt, CareerRole, Resume, SkillTaxonomy, User, UserProfile
from app.schemas.schemas import SkillGapResponse
from app.services.matching_engine import compute_skill_gap

router = APIRouter(prefix="/api/skills", tags=["Skills & Gap Analysis"])


def gather_user_skill_evidence(db: Session, user_id: int) -> tuple[List[dict], List[str], Dict[str, float]]:
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == user_id)
        .order_by(Resume.created_at.desc())
        .first()
    )
    resume_skills: List[dict] = []
    if latest_resume:
        resume_skills = [
            {
                "skill_name": sk.skill_name,
                "category": sk.category,
                "confidence": sk.confidence,
                "mention_count": sk.mention_count,
            }
            for sk in latest_resume.extracted_skills
        ]

    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    profile_skills = list(profile.self_reported_skills or []) if profile else []

    attempts = db.query(AssessmentAttempt).filter(AssessmentAttempt.user_id == user_id).all()
    topic_scores: Dict[str, List[float]] = {}
    for att in attempts:
        if att.category:
            topic_scores.setdefault(att.category.name, []).append(att.score_pct)
    assessment_avg = {k: sum(v) / len(v) for k, v in topic_scores.items()}
    return resume_skills, profile_skills, assessment_avg


@router.get("/taxonomy")
def get_skill_taxonomy(db: Session = Depends(get_db)):
    skills = db.query(SkillTaxonomy).order_by(SkillTaxonomy.category, SkillTaxonomy.canonical_name).all()
    return [
        {
            "id": s.id,
            "canonical_name": s.canonical_name,
            "category": s.category,
            "aliases": s.aliases or [],
            "description": s.description,
        }
        for s in skills
    ]


@router.get("/gap-analysis", response_model=SkillGapResponse)
def get_skill_gap_analysis(
    role_slug: Optional[str] = Query(None, description="Slug of target career role"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()

    role: Optional[CareerRole] = None
    if role_slug:
        role = db.query(CareerRole).filter(CareerRole.slug == role_slug.strip().lower()).first()
    elif profile and profile.target_role:
        role = (
            db.query(CareerRole)
            .filter(CareerRole.title.ilike(f"%{profile.target_role.strip()}%"))
            .first()
        )
    if not role:
        role = db.query(CareerRole).order_by(CareerRole.id).first()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No career role definitions found.",
        )

    resume_skills, profile_skills, assessment_avg = gather_user_skill_evidence(db, current_user.id)
    gap = compute_skill_gap(
        role_slug=role.slug,
        role_title=role.title,
        role_core_skills=role.core_skills or [],
        resume_skills=resume_skills,
        profile_skills=profile_skills,
        assessment_avg_by_topic=assessment_avg,
        db=db,
    )
    return SkillGapResponse(**gap)

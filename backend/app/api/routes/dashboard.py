from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.routes.jobs import _to_job_match_out
from app.api.routes.roadmaps import to_roadmap_out
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import (
    AssessmentAttempt,
    JobMatch,
    LearningRoadmap,
    Resume,
    ResumeSkill,
    User,
    UserProfile,
)
from app.schemas.schemas import (
    AssessmentAttemptOut,
    DashboardOverviewOut,
    ResumeSummaryOut,
)
from app.services.nlp_skills import normalize_skill_name
from app.services.progress_service import sync_user_progress

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/overview", response_model=DashboardOverviewOut)
def get_dashboard_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    progress = sync_user_progress(db, current_user.id)
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()

    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    job_matches = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .all()
    )
    attempts = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.desc())
        .all()
    )
    latest_roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .first()
    )

    skill_set = []
    seen = set()
    if resumes:
        for sk in (
            db.query(ResumeSkill)
            .filter(ResumeSkill.resume_id == resumes[0].id)
            .order_by(ResumeSkill.confidence.desc())
            .all()
        ):
            if sk.skill_name not in seen:
                seen.add(sk.skill_name)
                skill_set.append(sk.skill_name)
    if profile:
        for raw in (profile.self_reported_skills or []):
            norm = normalize_skill_name(raw, db=db)
            if norm and norm not in seen:
                seen.add(norm)
                skill_set.append(norm)

    roadmap_total = progress.roadmap_tasks_total
    roadmap_done = progress.roadmap_tasks_completed
    roadmap_pct = round((roadmap_done / roadmap_total) * 100.0, 1) if roadmap_total > 0 else 0.0

    return DashboardOverviewOut(
        profile_completion_pct=progress.profile_completion_pct,
        skills_acquired_count=progress.skills_acquired_count,
        resumes_count=len(resumes),
        job_matches_count=len(job_matches),
        roadmap_tasks_completed=roadmap_done,
        roadmap_tasks_total=roadmap_total,
        roadmap_progress_pct=roadmap_pct,
        assessments_completed=progress.assessments_completed,
        average_assessment_score=progress.average_assessment_score,
        target_role=profile.target_role if profile else "",
        top_skills=skill_set[:12],
        recent_resumes=[ResumeSummaryOut.model_validate(r) for r in resumes[:4]],
        recent_job_matches=[_to_job_match_out(m) for m in job_matches[:4]],
        recent_assessments=[
            AssessmentAttemptOut(
                id=a.id,
                category_slug=a.category.slug if a.category else "",
                category_name=a.category.name if a.category else "Assessment",
                score_pct=a.score_pct,
                correct_count=a.correct_count,
                total_questions=a.total_questions,
                answers_detail=a.answers_detail or [],
                disclaimer=a.category.disclaimer
                if a.category
                else "Practice skill check only; not a validated certification.",
                created_at=a.created_at,
            )
            for a in attempts[:5]
        ],
        active_roadmap=to_roadmap_out(latest_roadmap) if latest_roadmap else None,
    )

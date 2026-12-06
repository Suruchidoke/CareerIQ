from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.models.models import (
    AssessmentAttempt,
    LearningRoadmap,
    Resume,
    ResumeSkill,
    User,
    UserProfile,
    UserProgress,
)
from app.services.nlp_skills import normalize_skill_name


def calculate_profile_completion(profile: UserProfile, user: User) -> int:
    checks = [
        bool(user.full_name and user.full_name.strip()),
        bool(profile.headline and profile.headline.strip()),
        bool(profile.education_level and profile.education_level.strip()),
        bool(profile.target_role and profile.target_role.strip()),
        bool(profile.career_goals and profile.career_goals.strip()),
        bool(profile.interests and len(profile.interests) > 0),
        bool(profile.self_reported_skills and len(profile.self_reported_skills) > 0),
        bool(profile.location and profile.location.strip()),
    ]
    return int(round((sum(1 for c in checks if c) / len(checks)) * 100))


def sync_user_progress(db: Session, user_id: int) -> UserProgress:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise ValueError("User not found")

    profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
    if profile is None:
        profile = UserProfile(user_id=user_id)
        db.add(profile)
        db.flush()

    profile_pct = calculate_profile_completion(profile, user)
    profile.completion_pct = profile_pct

    # Unique normalized skills across latest resumes + self-reported skills
    resume_ids = [r.id for r in db.query(Resume.id).filter(Resume.user_id == user_id).all()]
    skill_set = set()
    if resume_ids:
        for (skill_name,) in db.query(ResumeSkill.skill_name).filter(ResumeSkill.resume_id.in_(resume_ids)).all():
            skill_set.add(skill_name)
    for raw in (profile.self_reported_skills or []):
        norm = normalize_skill_name(raw, db=db)
        if norm:
            skill_set.add(norm)

    latest_roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == user_id)
        .order_by(LearningRoadmap.created_at.desc())
        .first()
    )
    if latest_roadmap:
        total_tasks = len(latest_roadmap.tasks)
        completed_tasks = sum(1 for t in latest_roadmap.tasks if t.is_completed)
    else:
        total_tasks = 0
        completed_tasks = 0

    attempts = db.query(AssessmentAttempt).filter(AssessmentAttempt.user_id == user_id).all()
    assessments_completed = len(attempts)
    avg_score = round(sum(a.score_pct for a in attempts) / assessments_completed, 1) if attempts else 0.0

    progress = db.query(UserProgress).filter(UserProgress.user_id == user_id).first()
    if progress is None:
        progress = UserProgress(user_id=user_id)
        db.add(progress)

    progress.profile_completion_pct = profile_pct
    progress.skills_acquired_count = len(skill_set)
    progress.roadmap_tasks_completed = completed_tasks
    progress.roadmap_tasks_total = total_tasks
    progress.assessments_completed = assessments_completed
    progress.average_assessment_score = avg_score
    progress.last_activity_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(progress)
    return progress

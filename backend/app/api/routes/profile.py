from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, sanitize_text
from app.models.models import Resume, User, UserProfile
from app.schemas.schemas import ProfileOut, ProfileUpdate
from app.services.nlp_skills import normalize_skill_name
from app.services.progress_service import sync_user_progress
from app.services.resume_parser import delete_stored_resume_file

router = APIRouter(prefix="/api/profile", tags=["Profile"])


def _to_profile_out(user: User, profile: UserProfile) -> ProfileOut:
    return ProfileOut(
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        headline=profile.headline,
        education_level=profile.education_level,
        institution=profile.institution,
        graduation_year=profile.graduation_year,
        years_of_experience=profile.years_of_experience,
        current_role=profile.current_role,
        target_role=profile.target_role,
        interests=profile.interests or [],
        self_reported_skills=profile.self_reported_skills or [],
        career_goals=profile.career_goals,
        location=profile.location,
        completion_pct=profile.completion_pct,
        subscription_tier=user.subscription_tier,
        is_demo=user.is_demo,
        updated_at=profile.updated_at,
    )


@router.get("", response_model=ProfileOut)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
        sync_user_progress(db, current_user.id)
    return _to_profile_out(current_user, profile)


@router.put("", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)

    if payload.full_name is not None:
        current_user.full_name = sanitize_text(payload.full_name, max_length=120)

    profile.headline = sanitize_text(payload.headline, max_length=160)
    profile.education_level = sanitize_text(payload.education_level, max_length=120)
    profile.institution = sanitize_text(payload.institution, max_length=160)
    profile.graduation_year = payload.graduation_year
    profile.years_of_experience = payload.years_of_experience
    profile.current_role = sanitize_text(payload.current_role, max_length=120)
    profile.target_role = sanitize_text(payload.target_role, max_length=120)
    profile.interests = [sanitize_text(i, max_length=80) for i in payload.interests if i.strip()]
    profile.self_reported_skills = [
        normalize_skill_name(sanitize_text(s, max_length=80), db=db)
        for s in payload.self_reported_skills
        if s.strip()
    ]
    profile.career_goals = sanitize_text(payload.career_goals, max_length=2000)
    profile.location = sanitize_text(payload.location, max_length=120)

    db.commit()
    sync_user_progress(db, current_user.id)
    db.refresh(profile)
    db.refresh(current_user)
    return _to_profile_out(current_user, profile)


@router.delete("/account", status_code=status.HTTP_200_OK)
def delete_my_account(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.is_demo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The shared demo account cannot be deleted. Register a personal account to test account deletion.",
        )

    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    for r in resumes:
        delete_stored_resume_file(r.stored_filename)

    db.delete(current_user)
    db.commit()
    return {"message": "Your account, profile, resumes, and analysis history have been permanently deleted."}

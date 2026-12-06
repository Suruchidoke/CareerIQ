from typing import List
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user, sanitize_text
from app.models.models import Resume, ResumeSkill, User, UserProfile
from app.schemas.schemas import ResumeDetailOut, ResumeSummaryOut
from app.services.progress_service import sync_user_progress
from app.services.resume_parser import (
    analyze_resume_text,
    delete_stored_resume_file,
    extract_text_from_bytes,
    save_resume_file,
    validate_resume_upload,
)

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])
settings = get_settings()


@router.post(
    "/upload",
    response_model=ResumeDetailOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("resume_upload", settings.RATE_LIMIT_ANALYZE_PER_MINUTE))],
)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = await file.read()
    safe_original_name = sanitize_text(file.filename or "resume", max_length=255)
    file_type = validate_resume_upload(safe_original_name, content)
    extracted_text = extract_text_from_bytes(file_type, content)

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    target_role = profile.target_role if profile else None

    analysis, skills = analyze_resume_text(extracted_text, db=db, target_role=target_role)
    stored_filename = save_resume_file(content, file_type)

    resume = Resume(
        user_id=current_user.id,
        original_filename=safe_original_name,
        stored_filename=stored_filename,
        file_type=file_type,
        file_size_bytes=len(content),
        extracted_text=extracted_text,
        word_count=analysis["word_count"],
        completeness_score=analysis["completeness_score"],
        detected_sections=analysis["detected_sections"],
        missing_sections=analysis["missing_sections"],
        keyword_suggestions=analysis["keyword_suggestions"],
        quality_feedback=analysis["quality_feedback"],
    )
    db.add(resume)
    db.flush()

    for sk in skills:
        db.add(
            ResumeSkill(
                resume_id=resume.id,
                skill_name=sk.skill_name,
                category=sk.category,
                confidence=sk.confidence,
                mention_count=sk.mention_count,
                matched_alias=sk.matched_alias,
            )
        )

    db.commit()
    sync_user_progress(db, current_user.id)
    db.refresh(resume)
    return ResumeDetailOut.model_validate(resume)


@router.get("", response_model=List[ResumeSummaryOut])
def list_resumes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    return [ResumeSummaryOut.model_validate(r) for r in resumes]


@router.get("/{resume_id}", response_model=ResumeDetailOut)
def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    return ResumeDetailOut.model_validate(resume)


@router.delete("/{resume_id}", status_code=status.HTTP_200_OK)
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    if not resume.stored_filename.startswith("demo_"):
        delete_stored_resume_file(resume.stored_filename)

    db.delete(resume)
    db.commit()
    sync_user_progress(db, current_user.id)
    return {"message": "Resume deleted successfully."}

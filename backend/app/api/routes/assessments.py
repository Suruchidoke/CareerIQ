from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import AssessmentAttempt, AssessmentCategory, User
from app.schemas.schemas import (
    AssessmentAttemptOut,
    AssessmentCategoryOut,
    AssessmentSubmitRequest,
    QuizQuestionOut,
)
from app.services.progress_service import sync_user_progress

router = APIRouter(prefix="/api/assessments", tags=["Skill Assessments"])


@router.get("/categories", response_model=List[AssessmentCategoryOut])
def list_assessment_categories(db: Session = Depends(get_db)):
    categories = db.query(AssessmentCategory).order_by(AssessmentCategory.id).all()
    return [
        AssessmentCategoryOut(
            id=c.id,
            slug=c.slug,
            name=c.name,
            description=c.description,
            difficulty_level=c.difficulty_level,
            disclaimer=c.disclaimer,
            question_count=len(c.questions),
        )
        for c in categories
    ]


@router.get("/history", response_model=List[AssessmentAttemptOut])
def get_assessment_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    attempts = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.desc())
        .all()
    )
    return [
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
        for a in attempts
    ]


@router.get("/{slug}/questions", response_model=List[QuizQuestionOut])
def get_category_questions(
    slug: str,
    db: Session = Depends(get_db),
):
    category = db.query(AssessmentCategory).filter(AssessmentCategory.slug == slug.strip().lower()).first()
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment category not found.")
    return [
        QuizQuestionOut(
            id=q.id,
            prompt=q.prompt,
            options=q.options,
            difficulty=q.difficulty,
        )
        for q in category.questions
    ]


@router.post("/submit", response_model=AssessmentAttemptOut, status_code=status.HTTP_201_CREATED)
def submit_assessment(
    payload: AssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category = (
        db.query(AssessmentCategory)
        .filter(AssessmentCategory.slug == payload.category_slug.strip().lower())
        .first()
    )
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment category not found.")

    questions = category.questions
    if not questions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No questions in this category.")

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
    score_pct = round((correct_count / total_questions) * 100.0, 1)

    attempt = AssessmentAttempt(
        user_id=current_user.id,
        category_id=category.id,
        score_pct=score_pct,
        correct_count=correct_count,
        total_questions=total_questions,
        answers_detail=answers_detail,
    )
    db.add(attempt)
    db.commit()
    sync_user_progress(db, current_user.id)
    db.refresh(attempt)

    return AssessmentAttemptOut(
        id=attempt.id,
        category_slug=category.slug,
        category_name=category.name,
        score_pct=attempt.score_pct,
        correct_count=attempt.correct_count,
        total_questions=attempt.total_questions,
        answers_detail=attempt.answers_detail,
        disclaimer=category.disclaimer,
        created_at=attempt.created_at,
    )

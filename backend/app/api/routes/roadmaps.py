from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.routes.skills import gather_user_skill_evidence
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import CareerRole, LearningRoadmap, RoadmapTask, User
from app.schemas.schemas import RoadmapGenerateRequest, RoadmapOut, RoadmapTaskOut
from app.services.matching_engine import compute_skill_gap
from app.services.progress_service import sync_user_progress
from app.services.roadmap_generator import generate_personalized_roadmap

router = APIRouter(prefix="/api/roadmaps", tags=["Learning Roadmaps"])


def to_roadmap_out(rm: LearningRoadmap) -> RoadmapOut:
    tasks = [RoadmapTaskOut.model_validate(t) for t in rm.tasks]
    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t.is_completed)
    progress_pct = round((completed_tasks / total_tasks) * 100.0, 1) if total_tasks > 0 else 0.0
    return RoadmapOut(
        id=rm.id,
        target_role=rm.target_role,
        title=rm.title,
        summary=rm.summary,
        total_weeks=rm.total_weeks,
        total_estimated_hours=rm.total_estimated_hours,
        completed_tasks=completed_tasks,
        total_tasks=total_tasks,
        progress_pct=progress_pct,
        tasks=tasks,
        created_at=rm.created_at,
    )


@router.post("/generate", response_model=RoadmapOut, status_code=status.HTTP_201_CREATED)
def generate_roadmap(
    payload: RoadmapGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query_val = payload.target_role.strip()
    role = (
        db.query(CareerRole)
        .filter((CareerRole.slug == query_val.lower()) | (CareerRole.title.ilike(f"%{query_val}%")))
        .first()
    )
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Career role '{payload.target_role}' was not found.",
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

    generated = generate_personalized_roadmap(
        target_role=role.title,
        skill_gap_items=gap["skills"],
        weekly_hours=payload.weekly_hours,
    )

    roadmap = LearningRoadmap(
        user_id=current_user.id,
        target_role=generated["target_role"],
        title=generated["title"],
        summary=generated["summary"],
        total_weeks=generated["total_weeks"],
        total_estimated_hours=generated["total_estimated_hours"],
    )
    db.add(roadmap)
    db.flush()

    for t in generated["tasks"]:
        db.add(
            RoadmapTask(
                roadmap_id=roadmap.id,
                order_index=t["order_index"],
                week_number=t["week_number"],
                skill_name=t["skill_name"],
                priority=t["priority"],
                title=t["title"],
                description=t["description"],
                estimated_hours=t["estimated_hours"],
                practice_task=t["practice_task"],
                project_idea=t["project_idea"],
                is_completed=False,
            )
        )

    db.commit()
    sync_user_progress(db, current_user.id)
    db.refresh(roadmap)
    return to_roadmap_out(roadmap)


@router.get("", response_model=List[RoadmapOut])
def list_roadmaps(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    roadmaps = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )
    return [to_roadmap_out(r) for r in roadmaps]


@router.patch("/tasks/{task_id}/toggle", response_model=RoadmapTaskOut)
def toggle_roadmap_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = (
        db.query(RoadmapTask)
        .join(LearningRoadmap, RoadmapTask.roadmap_id == LearningRoadmap.id)
        .filter(RoadmapTask.id == task_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap task not found.")

    task.is_completed = not task.is_completed
    task.completed_at = datetime.now(timezone.utc) if task.is_completed else None
    db.commit()
    sync_user_progress(db, current_user.id)
    db.refresh(task)
    return RoadmapTaskOut.model_validate(task)


@router.delete("/{roadmap_id}", status_code=status.HTTP_200_OK)
def delete_roadmap(
    roadmap_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")
    db.delete(rm)
    db.commit()
    sync_user_progress(db, current_user.id)
    return {"message": "Learning roadmap deleted."}

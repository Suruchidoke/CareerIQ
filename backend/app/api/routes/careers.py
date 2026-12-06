from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import CareerRole
from app.schemas.schemas import CareerRoleOut

router = APIRouter(prefix="/api/careers", tags=["Career Path Explorer"])


@router.get("/roles", response_model=List[CareerRoleOut])
def list_career_roles(db: Session = Depends(get_db)):
    roles = db.query(CareerRole).order_by(CareerRole.id).all()
    return [CareerRoleOut.model_validate(r) for r in roles]


@router.get("/compare")
def compare_career_roles(
    slugs: str = Query(..., description="Comma-separated role slugs to compare (2 to 3)"),
    db: Session = Depends(get_db),
):
    slug_list = [s.strip().lower() for s in slugs.split(",") if s.strip()][:3]
    if len(slug_list) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least two comma-separated role slugs to compare.",
        )

    roles = db.query(CareerRole).filter(CareerRole.slug.in_(slug_list)).all()
    if len(roles) < 2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Could not find at least two matching career roles.",
        )

    skill_sets = [set(sk["name"] for sk in (r.core_skills or [])) for r in roles]
    shared_skills = sorted(set.intersection(*skill_sets)) if skill_sets else []

    return {
        "roles": [CareerRoleOut.model_validate(r) for r in roles],
        "shared_skills": shared_skills,
        "unique_skills_by_role": {
            r.slug: sorted(
                set(sk["name"] for sk in (r.core_skills or [])) - set(shared_skills)
            )
            for r in roles
        },
    }


@router.get("/roles/{slug}", response_model=CareerRoleOut)
def get_career_role(slug: str, db: Session = Depends(get_db)):
    role = db.query(CareerRole).filter(CareerRole.slug == slug.strip().lower()).first()
    if not role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career role not found.")
    return CareerRoleOut.model_validate(role)

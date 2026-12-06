from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.market_analytics import build_market_intelligence

router = APIRouter(prefix="/api/market", tags=["Job Market Intelligence"])


@router.get("/intelligence")
def get_market_intelligence(
    role: Optional[str] = Query(None, description="Optional role title filter"),
    db: Session = Depends(get_db),
):
    return build_market_intelligence(db=db, role_filter=role)

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import (
    bearer_scheme,
    create_access_token,
    decode_access_token,
    get_current_user,
    hash_password,
    revoke_token,
    sanitize_text,
    verify_password,
)
from app.models.models import User, UserProfile, UserProgress
from app.schemas.schemas import AuthResponse, UserLogin, UserOut, UserRegister
from app.services.progress_service import sync_user_progress

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_dependency("auth_register", settings.RATE_LIMIT_AUTH_PER_MINUTE))],
)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=email,
        full_name=sanitize_text(payload.full_name, max_length=120),
        password_hash=hash_password(payload.password),
        is_active=True,
        is_demo=False,
        subscription_tier="free",
    )
    db.add(user)
    db.flush()

    db.add(UserProfile(user_id=user.id))
    db.add(UserProgress(user_id=user.id))
    db.commit()
    db.refresh(user)
    sync_user_progress(db, user.id)

    token, _ = create_access_token(user.id)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.post(
    "/login",
    response_model=AuthResponse,
    dependencies=[Depends(rate_limit_dependency("auth_login", settings.RATE_LIMIT_AUTH_PER_MINUTE))],
)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email, User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token, _ = create_access_token(user.id)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/logout")
def logout(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    _current_user: User = Depends(get_current_user),
):
    if credentials is not None:
        payload = decode_access_token(credentials.credentials)
        jti = payload.get("jti")
        if jti:
            revoke_token(jti, payload.get("exp"))
    return {"message": "Signed out successfully."}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)

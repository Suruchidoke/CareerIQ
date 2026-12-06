from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import (
    assessments,
    auth,
    billing,
    careers,
    dashboard,
    jobs,
    market,
    profile,
    public,
    resumes,
    roadmaps,
    skills,
)
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.services.seed_data import seed_all

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_all(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="CareerIQ API",
    description="Career Intelligence Platform API for resume parsing, transparent job matching, skill gap analysis, learning roadmaps, and market analytics.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def safe_global_exception_handler(_request: Request, _exc: Exception):
    # Never expose internal stack traces or uploaded resume contents in responses
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected server error occurred. Please try again."},
    )


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "database_backend": "sqlite" if settings.DATABASE_URL.startswith("sqlite") else "postgresql",
    }


app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(resumes.router)
app.include_router(jobs.router)
app.include_router(skills.router)
app.include_router(roadmaps.router)
app.include_router(careers.router)
app.include_router(market.router)
app.include_router(assessments.router)
app.include_router(dashboard.router)
app.include_router(billing.router)
app.include_router(public.router)

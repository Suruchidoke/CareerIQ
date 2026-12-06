from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_demo = Column(Boolean, default=False, nullable=False)
    subscription_tier = Column(String(32), default="free", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    job_descriptions = relationship("JobDescription", back_populates="user", cascade="all, delete-orphan")
    job_matches = relationship("JobMatch", back_populates="user", cascade="all, delete-orphan")
    roadmaps = relationship("LearningRoadmap", back_populates="user", cascade="all, delete-orphan")
    assessment_attempts = relationship("AssessmentAttempt", back_populates="user", cascade="all, delete-orphan")
    progress = relationship("UserProgress", back_populates="user", uselist=False, cascade="all, delete-orphan")


class UserProfile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    headline = Column(String(160), default="", nullable=False)
    education_level = Column(String(120), default="", nullable=False)
    institution = Column(String(160), default="", nullable=False)
    graduation_year = Column(Integer, nullable=True)
    years_of_experience = Column(Float, default=0.0, nullable=False)
    current_role = Column(String(120), default="", nullable=False)
    target_role = Column(String(120), default="", nullable=False, index=True)
    interests = Column(JSON, default=list, nullable=False)
    self_reported_skills = Column(JSON, default=list, nullable=False)
    career_goals = Column(Text, default="", nullable=False)
    location = Column(String(120), default="", nullable=False)
    completion_pct = Column(Integer, default=0, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="profile")


class SkillTaxonomy(Base):
    __tablename__ = "skill_taxonomy"

    id = Column(Integer, primary_key=True, index=True)
    canonical_name = Column(String(120), unique=True, nullable=False, index=True)
    category = Column(String(80), nullable=False, index=True)
    aliases = Column(JSON, default=list, nullable=False)
    description = Column(Text, default="", nullable=False)
    difficulty_weight = Column(Float, default=1.0, nullable=False)


class CareerRole(Base):
    __tablename__ = "career_roles"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    title = Column(String(120), unique=True, nullable=False)
    category = Column(String(80), nullable=False)
    description = Column(Text, nullable=False)
    prerequisites = Column(JSON, default=list, nullable=False)
    core_skills = Column(JSON, default=list, nullable=False)  # [{name, importance, weight}]
    recommended_projects = Column(JSON, default=list, nullable=False)
    progression_next = Column(JSON, default=list, nullable=False)
    typical_entry_level = Column(String(80), default="Entry to Mid-Level", nullable=False)
    salary_note = Column(String(255), default="", nullable=False)


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_type = Column(String(16), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    extracted_text = Column(Text, nullable=False)
    word_count = Column(Integer, default=0, nullable=False)
    completeness_score = Column(Integer, default=0, nullable=False)
    detected_sections = Column(JSON, default=dict, nullable=False)
    missing_sections = Column(JSON, default=list, nullable=False)
    keyword_suggestions = Column(JSON, default=list, nullable=False)
    quality_feedback = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="resumes")
    extracted_skills = relationship("ResumeSkill", back_populates="resume", cascade="all, delete-orphan")
    job_matches = relationship("JobMatch", back_populates="resume", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_resumes_user_created", "user_id", "created_at"),)


class ResumeSkill(Base):
    __tablename__ = "extracted_skills"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(120), nullable=False, index=True)
    category = Column(String(80), nullable=False)
    confidence = Column(Float, default=1.0, nullable=False)
    mention_count = Column(Integer, default=1, nullable=False)
    matched_alias = Column(String(120), default="", nullable=False)

    resume = relationship("Resume", back_populates="extracted_skills")

    __table_args__ = (UniqueConstraint("resume_id", "skill_name", name="uq_resume_skill"),)


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(160), nullable=False)
    company = Column(String(160), default="", nullable=False)
    raw_text = Column(Text, nullable=False)
    extracted_skills = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="job_descriptions")
    matches = relationship("JobMatch", back_populates="job_description", cascade="all, delete-orphan")


class JobMatch(Base):
    __tablename__ = "job_matches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    job_description_id = Column(
        Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    overall_score = Column(Float, nullable=False)
    skill_coverage_score = Column(Float, nullable=False)
    tfidf_similarity_score = Column(Float, nullable=False)
    matched_skills = Column(JSON, default=list, nullable=False)
    missing_skills = Column(JSON, default=list, nullable=False)
    relevant_experience = Column(JSON, default=list, nullable=False)
    suggestions = Column(JSON, default=list, nullable=False)
    methodology_note = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="job_matches")
    resume = relationship("Resume", back_populates="job_matches")
    job_description = relationship("JobDescription", back_populates="matches")


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_role = Column(String(120), nullable=False)
    title = Column(String(200), nullable=False)
    summary = Column(Text, default="", nullable=False)
    total_weeks = Column(Integer, default=4, nullable=False)
    total_estimated_hours = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="roadmaps")
    tasks = relationship(
        "RoadmapTask",
        back_populates="roadmap",
        cascade="all, delete-orphan",
        order_by="RoadmapTask.order_index",
    )


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    order_index = Column(Integer, nullable=False)
    week_number = Column(Integer, nullable=False)
    skill_name = Column(String(120), nullable=False)
    priority = Column(String(32), default="High", nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    estimated_hours = Column(Integer, default=6, nullable=False)
    practice_task = Column(Text, nullable=False)
    project_idea = Column(Text, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    roadmap = relationship("LearningRoadmap", back_populates="tasks")


class AssessmentCategory(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(120), unique=True, nullable=False)
    description = Column(Text, nullable=False)
    difficulty_level = Column(String(40), default="Foundational to Intermediate", nullable=False)
    disclaimer = Column(
        String(300),
        default="Practice skill check for self-assessment only; not a validated professional certification.",
        nullable=False,
    )

    questions = relationship("QuizQuestion", back_populates="category", cascade="all, delete-orphan")
    attempts = relationship("AssessmentAttempt", back_populates="category", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    prompt = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)  # list of 4 option strings
    correct_index = Column(Integer, nullable=False)
    explanation = Column(Text, nullable=False)
    difficulty = Column(String(32), default="Medium", nullable=False)

    category = relationship("AssessmentCategory", back_populates="questions")


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    score_pct = Column(Float, nullable=False)
    correct_count = Column(Integer, nullable=False)
    total_questions = Column(Integer, nullable=False)
    answers_detail = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="assessment_attempts")
    category = relationship("AssessmentCategory", back_populates="attempts")


class UserProgress(Base):
    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    profile_completion_pct = Column(Integer, default=0, nullable=False)
    skills_acquired_count = Column(Integer, default=0, nullable=False)
    roadmap_tasks_completed = Column(Integer, default=0, nullable=False)
    roadmap_tasks_total = Column(Integer, default=0, nullable=False)
    assessments_completed = Column(Integer, default=0, nullable=False)
    average_assessment_score = Column(Float, default=0.0, nullable=False)
    last_activity_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="progress")


class MarketInsightSnapshot(Base):
    __tablename__ = "market_insight_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    role_title = Column(String(120), nullable=False, index=True)
    skill_name = Column(String(120), nullable=False, index=True)
    demand_index = Column(Integer, nullable=False)
    trend_pct = Column(Float, nullable=False)
    salary_min_usd = Column(Integer, nullable=False)
    salary_max_usd = Column(Integer, nullable=False)
    region = Column(String(120), nullable=False)
    source_label = Column(String(160), nullable=False)
    dataset_date = Column(String(32), nullable=False)
    limitations_note = Column(Text, nullable=False)
    is_sample_data = Column(Boolean, default=True, nullable=False)

    __table_args__ = (
        UniqueConstraint("role_title", "skill_name", "dataset_date", name="uq_market_role_skill_date"),
    )

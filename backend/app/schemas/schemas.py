from datetime import datetime
from typing import Any, List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# --- Auth ---
class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    is_demo: bool
    subscription_tier: str
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Profile ---
class ProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=120)
    headline: str = Field("", max_length=160)
    education_level: str = Field("", max_length=120)
    institution: str = Field("", max_length=160)
    graduation_year: Optional[int] = Field(None, ge=1960, le=2035)
    years_of_experience: float = Field(0.0, ge=0.0, le=60.0)
    current_role: str = Field("", max_length=120)
    target_role: str = Field("", max_length=120)
    interests: List[str] = Field(default_factory=list, max_length=25)
    self_reported_skills: List[str] = Field(default_factory=list, max_length=60)
    career_goals: str = Field("", max_length=2000)
    location: str = Field("", max_length=120)

    @field_validator("interests", "self_reported_skills")
    @classmethod
    def clean_string_list(cls, items: List[str]) -> List[str]:
        cleaned = []
        seen = set()
        for item in items:
            s = item.strip()
            if s and s.lower() not in seen:
                seen.add(s.lower())
                cleaned.append(s[:80])
        return cleaned


class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    email: str
    full_name: str
    headline: str
    education_level: str
    institution: str
    graduation_year: Optional[int]
    years_of_experience: float
    current_role: str
    target_role: str
    interests: List[str]
    self_reported_skills: List[str]
    career_goals: str
    location: str
    completion_pct: int
    subscription_tier: str
    is_demo: bool
    updated_at: datetime


# --- Resume ---
class ExtractedSkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill_name: str
    category: str
    confidence: float
    mention_count: int
    matched_alias: str


class ResumeSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    word_count: int
    completeness_score: int
    detected_sections: dict[str, bool]
    missing_sections: List[str]
    keyword_suggestions: List[str]
    quality_feedback: List[str]
    extracted_skills: List[ExtractedSkillOut]
    created_at: datetime


class ResumeDetailOut(ResumeSummaryOut):
    extracted_text: str


# --- Job Matching ---
class JobAnalyzeRequest(BaseModel):
    resume_id: int = Field(..., gt=0)
    title: str = Field(..., min_length=2, max_length=160)
    company: str = Field("", max_length=160)
    job_description: str = Field(..., min_length=40, max_length=30000)


class JobMatchOut(BaseModel):
    id: int
    resume_id: int
    resume_filename: str
    job_description_id: int
    job_title: str
    company: str
    overall_score: float
    skill_coverage_score: float
    tfidf_similarity_score: float
    matched_skills: List[dict[str, Any]]
    missing_skills: List[dict[str, Any]]
    relevant_experience: List[str]
    suggestions: List[str]
    methodology_note: str
    disclaimer: str
    created_at: datetime


# --- Skill Gap ---
class SkillGapItem(BaseModel):
    skill_name: str
    category: str
    status: str  # Strong, Developing, Missing
    importance: str  # Core, Important, Beneficial
    importance_weight: float
    user_coverage: float  # 0-100
    sources: List[str]


class SkillGapResponse(BaseModel):
    role_slug: str
    role_title: str
    overall_readiness_score: float
    strong_count: int
    developing_count: int
    missing_count: int
    scoring_explanation: str
    skills: List[SkillGapItem]
    category_summary: List[dict[str, Any]]


# --- Roadmap ---
class RoadmapGenerateRequest(BaseModel):
    target_role: str = Field(..., min_length=2, max_length=120)
    weekly_hours: int = Field(8, ge=2, le=40)


class RoadmapTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_index: int
    week_number: int
    skill_name: str
    priority: str
    title: str
    description: str
    estimated_hours: int
    practice_task: str
    project_idea: str
    is_completed: bool
    completed_at: Optional[datetime]


class RoadmapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    target_role: str
    title: str
    summary: str
    total_weeks: int
    total_estimated_hours: int
    completed_tasks: int
    total_tasks: int
    progress_pct: float
    tasks: List[RoadmapTaskOut]
    created_at: datetime


# --- Career Explorer ---
class CareerRoleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    category: str
    description: str
    prerequisites: List[str]
    core_skills: List[dict[str, Any]]
    recommended_projects: List[str]
    progression_next: List[str]
    typical_entry_level: str
    salary_note: str


# --- Assessments ---
class AssessmentCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    description: str
    difficulty_level: str
    disclaimer: str
    question_count: int


class QuizQuestionOut(BaseModel):
    id: int
    prompt: str
    options: List[str]
    difficulty: str


class AssessmentSubmitRequest(BaseModel):
    category_slug: str = Field(..., min_length=1, max_length=80)
    answers: dict[int, int]  # question_id -> selected_index (0-3)


class AssessmentAttemptOut(BaseModel):
    id: int
    category_slug: str
    category_name: str
    score_pct: float
    correct_count: int
    total_questions: int
    answers_detail: List[dict[str, Any]]
    disclaimer: str
    created_at: datetime


# --- Dashboard ---
class DashboardOverviewOut(BaseModel):
    profile_completion_pct: int
    skills_acquired_count: int
    resumes_count: int
    job_matches_count: int
    roadmap_tasks_completed: int
    roadmap_tasks_total: int
    roadmap_progress_pct: float
    assessments_completed: int
    average_assessment_score: float
    target_role: str
    top_skills: List[str]
    recent_resumes: List[ResumeSummaryOut]
    recent_job_matches: List[JobMatchOut]
    recent_assessments: List[AssessmentAttemptOut]
    active_roadmap: Optional[RoadmapOut]

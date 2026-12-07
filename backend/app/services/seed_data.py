import csv
import json
from pathlib import Path
from typing import List
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.models.models import (
    AssessmentCategory,
    AssessmentAttempt,
    CareerRole,
    JobDescription,
    JobMatch,
    LearningRoadmap,
    MarketInsightSnapshot,
    QuizQuestion,
    Resume,
    ResumeSkill,
    RoadmapTask,
    SkillTaxonomy,
    User,
    UserProfile,
)
from app.services.matching_engine import analyze_job_match, compute_skill_gap
from app.services.nlp_skills import load_fallback_taxonomy
from app.services.progress_service import sync_user_progress
from app.services.resume_parser import analyze_resume_text
from app.services.roadmap_generator import generate_personalized_roadmap

settings = get_settings()


def _load_json_dataset(filename: str) -> List[dict]:
    path = settings.data_dir / filename
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return []


def seed_all(db: Session) -> None:
    """Idempotently populate and update reference taxonomy, roles, assessments, sample market data, and demo account."""
    # Clear cached fallback taxonomy so edits to data/skill_taxonomy.json take effect immediately
    load_fallback_taxonomy.cache_clear()

    # 1. Skill Taxonomy (upsert aliases & descriptions)
    for item in _load_json_dataset("skill_taxonomy.json"):
        existing = (
            db.query(SkillTaxonomy)
            .filter(SkillTaxonomy.canonical_name == item["canonical_name"])
            .first()
        )
        if not existing:
            db.add(
                SkillTaxonomy(
                    canonical_name=item["canonical_name"],
                    category=item["category"],
                    aliases=item.get("aliases", []),
                    description=item.get("description", ""),
                    difficulty_weight=float(item.get("difficulty_weight", 1.0)),
                )
            )
        else:
            existing.category = item["category"]
            existing.aliases = item.get("aliases", [])
            existing.description = item.get("description", "")
            existing.difficulty_weight = float(item.get("difficulty_weight", 1.0))
    db.flush()

    # 2. Career Roles (upsert from data/career_roles.json)
    for role in _load_json_dataset("career_roles.json"):
        existing_role = db.query(CareerRole).filter(CareerRole.slug == role["slug"]).first()
        if not existing_role:
            db.add(CareerRole(**role))
        else:
            for field, val in role.items():
                setattr(existing_role, field, val)
    db.flush()

    # 3. Assessment Categories & Quiz Questions (upsert from data/assessments.json)
    for cat_data in _load_json_dataset("assessments.json"):
        cat = db.query(AssessmentCategory).filter(AssessmentCategory.slug == cat_data["slug"]).first()
        if not cat:
            cat = AssessmentCategory(
                slug=cat_data["slug"],
                name=cat_data["name"],
                description=cat_data["description"],
                difficulty_level=cat_data["difficulty_level"],
            )
            db.add(cat)
            db.flush()
        else:
            cat.name = cat_data["name"]
            cat.description = cat_data["description"]
            cat.difficulty_level = cat_data["difficulty_level"]

        existing_prompts = {q.prompt for q in cat.questions}
        for q in cat_data["questions"]:
            if q["prompt"] not in existing_prompts:
                db.add(
                    QuizQuestion(
                        category_id=cat.id,
                        prompt=q["prompt"],
                        options=q["options"],
                        correct_index=q["correct_index"],
                        explanation=q["explanation"],
                        difficulty=q["difficulty"],
                    )
                )
    db.flush()

    # 4. Labelled Sample Market Intelligence Data (upsert new sample rows)
    market_csv = settings.data_dir / "sample_market_data.csv"
    if market_csv.exists():
        existing_keys = {
            (m.role_title, m.skill_name, m.dataset_date)
            for m in db.query(MarketInsightSnapshot).all()
        }
        with market_csv.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                key = (row["role_title"], row["skill_name"], row["dataset_date"])
                if key not in existing_keys:
                    db.add(
                        MarketInsightSnapshot(
                            role_title=row["role_title"],
                            skill_name=row["skill_name"],
                            demand_index=int(row["demand_index"]),
                            trend_pct=float(row["trend_pct"]),
                            salary_min_usd=int(row["salary_min_usd"]),
                            salary_max_usd=int(row["salary_max_usd"]),
                            region=row["region"],
                            source_label=row["source_label"],
                            dataset_date=row["dataset_date"],
                            limitations_note=row["limitations_note"],
                            is_sample_data=True,
                        )
                    )
                    existing_keys.add(key)
        db.flush()

    # 5. Demo User Account (clearly marked is_demo=True, separate from real user accounts)
    demo_email = "demo@example.com"
    legacy_demo = db.query(User).filter(User.email == "demo@careeriq.local").first()
    if legacy_demo:
        legacy_demo.email = demo_email
        db.flush()

    demo_user = db.query(User).filter(User.email == demo_email).first()
    if not demo_user:
        demo_user = User(
            email=demo_email,
            full_name="Jordan Patel (Demo)",
            password_hash=hash_password("DemoCareerIQ2026!"),
            is_active=True,
            is_demo=True,
            subscription_tier="free",
        )
        db.add(demo_user)
        db.flush()

        profile = UserProfile(
            user_id=demo_user.id,
            headline="Final-Year CS Student targeting Data Analyst & Analytics roles",
            education_level="B.S. in Computer Science",
            institution="State University",
            graduation_year=2026,
            years_of_experience=0.5,
            current_role="Data Analytics Intern",
            target_role="Data Analyst",
            interests=["Product Analytics", "Data Visualization", "SQL Modeling"],
            self_reported_skills=["Python", "SQL", "Pandas", "Tableau", "Excel"],
            career_goals="Transition from internship experience into a full-time Data Analyst role focusing on retention and KPI analytics.",
            location="Austin, TX",
        )
        db.add(profile)
        db.flush()

        sample_resume_path: Path = settings.data_dir / "sample_resumes" / "sample_data_analyst_resume.txt"
        sample_text = (
            sample_resume_path.read_text(encoding="utf-8")
            if sample_resume_path.exists()
            else "JORDAN PATEL\nSUMMARY\nCS graduate skilled in Python, SQL, Pandas, Excel, Tableau, Statistics.\nEDUCATION\nB.S. Computer Science\nEXPERIENCE\nData Analytics Intern built SQL queries and KPI dashboards.\nPROJECTS\nCustomer churn analysis with scikit-learn.\nSKILLS\nPython, SQL, Pandas, NumPy, Excel, Tableau, Statistics, Git"
        )
        analysis, extracted_skills = analyze_resume_text(sample_text, db=db, target_role="Data Analyst")
        demo_resume = Resume(
            user_id=demo_user.id,
            original_filename="Jordan_Patel_Sample_Resume.pdf",
            stored_filename="demo_sample_placeholder.txt",
            file_type="pdf",
            file_size_bytes=len(sample_text.encode("utf-8")),
            extracted_text=sample_text,
            word_count=analysis["word_count"],
            completeness_score=analysis["completeness_score"],
            detected_sections=analysis["detected_sections"],
            missing_sections=analysis["missing_sections"],
            keyword_suggestions=analysis["keyword_suggestions"],
            quality_feedback=analysis["quality_feedback"],
        )
        db.add(demo_resume)
        db.flush()

        skill_dicts = []
        for sk in extracted_skills:
            db.add(
                ResumeSkill(
                    resume_id=demo_resume.id,
                    skill_name=sk.skill_name,
                    category=sk.category,
                    confidence=sk.confidence,
                    mention_count=sk.mention_count,
                    matched_alias=sk.matched_alias,
                )
            )
            skill_dicts.append(
                {
                    "skill_name": sk.skill_name,
                    "category": sk.category,
                    "confidence": sk.confidence,
                    "mention_count": sk.mention_count,
                }
            )
        db.flush()

        jd_text = (
            "We are hiring an Entry-Level Data Analyst to partner with Product and Finance teams. "
            "Required skills: strong SQL (joins, CTEs, window functions), Python and Pandas for data cleaning, "
            "Power BI or Tableau for executive dashboards, Statistics and A/B testing fundamentals, and clear "
            "stakeholder communication."
        )
        match_result = analyze_job_match(sample_text, skill_dicts, jd_text, db=db)
        demo_jd = JobDescription(
            user_id=demo_user.id,
            title="Junior Data Analyst (Sample Posting)",
            company="BrightMetric Analytics (Sample)",
            raw_text=jd_text,
            extracted_skills=match_result["jd_extracted_skills"],
        )
        db.add(demo_jd)
        db.flush()

        db.add(
            JobMatch(
                user_id=demo_user.id,
                resume_id=demo_resume.id,
                job_description_id=demo_jd.id,
                overall_score=match_result["overall_score"],
                skill_coverage_score=match_result["skill_coverage_score"],
                tfidf_similarity_score=match_result["tfidf_similarity_score"],
                matched_skills=match_result["matched_skills"],
                missing_skills=match_result["missing_skills"],
                relevant_experience=match_result["relevant_experience"],
                suggestions=match_result["suggestions"],
                methodology_note=match_result["methodology_note"],
            )
        )

        role = db.query(CareerRole).filter(CareerRole.slug == "data-analyst").first()
        if role:
            gap = compute_skill_gap(
                role_slug=role.slug,
                role_title=role.title,
                role_core_skills=role.core_skills,
                resume_skills=skill_dicts,
                profile_skills=profile.self_reported_skills,
                db=db,
            )
            rm_data = generate_personalized_roadmap("Data Analyst", gap["skills"], weekly_hours=8)
            roadmap = LearningRoadmap(
                user_id=demo_user.id,
                target_role=rm_data["target_role"],
                title=rm_data["title"],
                summary=rm_data["summary"],
                total_weeks=rm_data["total_weeks"],
                total_estimated_hours=rm_data["total_estimated_hours"],
            )
            db.add(roadmap)
            db.flush()
            for idx, task in enumerate(rm_data["tasks"]):
                db.add(
                    RoadmapTask(
                        roadmap_id=roadmap.id,
                        order_index=task["order_index"],
                        week_number=task["week_number"],
                        skill_name=task["skill_name"],
                        priority=task["priority"],
                        title=task["title"],
                        description=task["description"],
                        estimated_hours=task["estimated_hours"],
                        practice_task=task["practice_task"],
                        project_idea=task["project_idea"],
                        is_completed=(idx == 0),
                    )
                )

        sql_cat = db.query(AssessmentCategory).filter(AssessmentCategory.slug == "sql").first()
        if sql_cat and sql_cat.questions:
            total_q = len(sql_cat.questions)
            correct_q = total_q - 1
            db.add(
                AssessmentAttempt(
                    user_id=demo_user.id,
                    category_id=sql_cat.id,
                    score_pct=round((correct_q / total_q) * 100.0, 1),
                    correct_count=correct_q,
                    total_questions=total_q,
                    answers_detail=[],
                )
            )
        db.commit()
        sync_user_progress(db, demo_user.id)
    else:
        db.commit()

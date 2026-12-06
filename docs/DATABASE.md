# CareerIQ Database Design

## Supported Engines
- **Production**: PostgreSQL (`postgresql+psycopg2://user:password@host:5432/careeriq`)
- **Local Dev Fallback**: SQLite (`sqlite:///./careeriq.db`, with `PRAGMA foreign_keys=ON`)

## Normalized Schema (`backend/app/models/models.py`)
- `users`: Core auth identity, `is_demo` separation flag, `subscription_tier` (`free` default).
- `profiles`: One-to-one user education, experience, target role, interests, self-reported skills, goals, and completion percentage.
- `skill_taxonomy`: Canonical skill definitions, categories, aliases, and difficulty weights.
- `career_roles`: Target career paths, prerequisites, weighted core skills, recommended projects, and progression paths.
- `resumes` & `extracted_skills`: Private resume metadata, sanitized text, completeness score, detected/missing sections, quality feedback, and extracted normalized skills (unique per resume + skill).
- `job_descriptions` & `job_matches`: User-submitted job postings and transparent match score breakdowns (`overall_score`, `skill_coverage_score`, `tfidf_similarity_score`).
- `learning_roadmaps` & `roadmap_tasks`: Personalized weekly learning plans with estimated hours, practice tasks, portfolio projects, and completion checkboxes.
- `assessments`, `quiz_questions`, `assessment_attempts`: Practice quiz categories, questions with explanations, and historical attempt scores.
- `user_progress`: Synchronized summary metrics powering the Career Progress Dashboard.
- `market_insight_snapshots`: Labelled sample market benchmark rows (`is_sample_data=True`), kept strictly separate from user records.

## Migrations
Alembic configuration is located in `backend/alembic.ini` and `backend/alembic/versions/001_initial_schema.py`.
Run migrations from `backend/`:
```bash
alembic upgrade head
```
Note: FastAPI startup also runs `Base.metadata.create_all` and idempotent seeding for quick local startup.

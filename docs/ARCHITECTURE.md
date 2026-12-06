# CareerIQ Architecture

## Overview
CareerIQ is a full-stack Career Intelligence Platform structured as a clean monorepo:

- `frontend/` — React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide icons.
- `backend/` — Python FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, Pandas, NumPy, scikit-learn, pypdf, python-docx.
- `data/` — Curated skill taxonomy (`skill_taxonomy.json`), clearly labelled sample market dataset (`sample_market_data.csv`), and sample resume text.
- `tests/` — Pytest unit and integration suite with isolated temporary SQLite databases.
- `docs/` — Architecture, database, and API documentation.

## Data Science & Scoring Design
1. **Skill Normalization (`backend/app/services/nlp_skills.py`)**:
   - Boundary-aware regex matching maps aliases (e.g., `ML` -> `Machine Learning`, `Postgres` -> `PostgreSQL`, `Python programming` -> `Python`) to canonical taxonomy entries.
   - Optionally uses `spaCy` (`en_core_web_sm`) lemmatization when installed, falling back deterministically without requiring large model downloads.
2. **Job Match Estimation (`backend/app/services/matching_engine.py`)**:
   - Computes weighted normalized skill coverage between job description skills and resume skills.
   - Computes `scikit-learn` `TfidfVectorizer` + `cosine_similarity` between resume and job text.
   - Combines them via configurable weights (`MATCH_WEIGHT_SKILLS=0.65`, `MATCH_WEIGHT_TFIDF=0.35`) and explicitly informs users that this is an analytical estimate, not an employer ATS decision.
3. **Skill Gap & Market Analytics (`matching_engine.py`, `market_analytics.py`)**:
   - Uses `pandas` and `numpy` for weighted readiness aggregation and market demand/salary summaries.
   - Uses `scikit-learn` `KMeans` clustering for exploratory role groupings only when >= 6 distinct role vectors exist.

## Security & Privacy Controls
- Passwords hashed with `bcrypt` (SHA-256 pre-hashed to safely support arbitrary UTF-8 lengths).
- Signed HS256 JWT access tokens with `jti` revocation registry for explicit `/api/auth/logout`.
- Resume upload checks: `.pdf`/`.docx` extension, max 5 MB size, magic byte verification (`%PDF-` / `PK\x03\x04`), UUID storage filenames, text sanitization, and zero PII logging.
- Sliding-window rate limiting on auth, upload, and analysis endpoints.
- Users can delete individual resumes, job matches, roadmaps, or their entire account.

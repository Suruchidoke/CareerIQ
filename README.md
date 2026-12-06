# CareerIQ — Career Intelligence Platform

CareerIQ is a full-stack web application designed for college students, fresh graduates, job seekers, and working professionals to evaluate career readiness, analyze resumes, estimate job-description alignment transparently, identify skill gaps, explore career paths, and execute personalized weekly learning roadmaps.

## Tech Stack
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React
- **Backend**: Python FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2
- **Database**: PostgreSQL (primary) with SQLite local development fallback
- **Data Science & NLP**: Pandas, NumPy, scikit-learn (`TfidfVectorizer`, `cosine_similarity`, `KMeans`), boundary-aware skill taxonomy + optional `spaCy`
- **Resume Parsing**: `pypdf` (PDF) and `python-docx` (DOCX)
- **Auth & Security**: `bcrypt` password hashing, HS256 JWT tokens with logout revocation, sliding-window rate limiting, strict file signature/size validation

## Project Structure
```text
CareerIQ/
├── backend/
│   ├── alembic/                # Database migrations
│   ├── app/
│   │   ├── api/routes/         # Modular FastAPI routers
│   │   ├── core/               # Config, DB engine, security, rate limiter
│   │   ├── models/             # Normalized SQLAlchemy ORM models
│   │   ├── schemas/            # Pydantic v2 validation schemas
│   │   ├── services/           # Resume parser, NLP taxonomy, TF-IDF matching, roadmaps, analytics
│   │   └── main.py             # FastAPI entrypoint
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # UI system + collapsible AppShell
│   │   ├── context/            # AuthContext
│   │   ├── pages/              # Landing, Auth, Dashboard, Resume, Job Match, Skill Gap, Roadmap, Explorer, Market, Assessments, Profile
│   │   ├── services/           # Typed API client
│   │   └── types/              # TypeScript interfaces
│   ├── .env.example
│   └── package.json
├── data/
│   ├── skill_taxonomy.json
│   ├── sample_market_data.csv
│   └── sample_resumes/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   └── API.md
└── tests/
    ├── conftest.py
    ├── test_auth_and_profile.py
    ├── test_resume_and_skills.py
    └── test_matching_gap_roadmap.py
```

## Setup & Running Locally

### 1. Backend Setup (FastAPI + SQLite fallback or PostgreSQL)
From the `backend/` directory:
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # or `cp .env.example .env` on macOS/Linux
```

Optional PostgreSQL setup: edit `backend/.env` and set:
```env
DATABASE_URL=postgresql+psycopg2://careeriq:your_password@localhost:5432/careeriq
```
If left as default, `backend/.env.example` uses SQLite (`sqlite:///./careeriq.db`) automatically.

Run Alembic migrations (optional—tables and seed data also initialize automatically on startup):
```bash
alembic upgrade head
```

Start the FastAPI server:
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
API docs will be available at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup (React + Vite)
From the `frontend/` directory:
```bash
npm install
npm run dev
```
Open `http://localhost:5173` in your browser. Vite automatically proxies `/api/*` requests to `http://127.0.0.1:8000`.

### 3. Running Automated Tests
From the repository root (`CareerIQ/`):
```bash
pytest -v
```
(Ensure the backend virtual environment with `pytest` and `backend/requirements.txt` installed is active.)

## Demo Account
A clearly labelled sample demo account is seeded on first startup for evaluation:
- **Email**: `demo@careeriq.local`
- **Password**: `DemoCareerIQ2026!`

Real user registrations (`is_demo=False`) are stored completely separately from demo records.

## Known Limitations & Optional External Credentials
- **Job Match Scores**: Estimates only (65% normalized skill coverage + 35% TF-IDF cosine similarity). Not an actual employer ATS score.
- **Scanned PDFs**: Image-only PDFs without embedded selectable text cannot be parsed without an external OCR service.
- **Practice Assessments**: Self-check quizzes with explanations—not proctored or validated professional certifications.
- **Market Intelligence**: Uses an included, clearly labelled sample dataset (`data/sample_market_data.csv`) when no live external API is configured. Optional credentials in `backend/.env`:
  - `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` (optional external job listings integration if added later)
  - `BLS_API_KEY` (optional US Bureau of Labor Statistics API key)
- **Monetization**: All core features are free; no payment gateway or ads are active in this release.
"# CareerIQ" 

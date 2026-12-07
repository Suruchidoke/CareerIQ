# CareerIQ — Career Intelligence Platform

CareerIQ is a full-stack web application designed for college students, fresh graduates, job seekers, and working professionals to evaluate career readiness, analyze resumes, estimate job-description alignment transparently, identify skill gaps, explore career paths, and execute personalized weekly learning roadmaps.

Core analysis tools (**Resume Analyzer**, **Job Match**, **Skill Gap**, **Learning Roadmap**, **Career Explorer**, **Market Intelligence**, and **Skill Quizzes**) work immediately in **Guest Mode without login**. Creating an account is optional and used to save resumes, match history, and roadmap progress across sessions.

---

## Tech Stack
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React
- **Backend**: Python FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2
- **Database**: PostgreSQL (primary) with SQLite local development fallback (`backend/careeriq.db`)
- **Data Science & NLP**: Pandas, NumPy, scikit-learn (`TfidfVectorizer`, `cosine_similarity`, `KMeans`), boundary-aware skill taxonomy + optional `spaCy`
- **Resume Parsing**: `pypdf` (PDF) and `python-docx` (DOCX)
- **Auth & Security**: `bcrypt` password hashing, HS256 JWT tokens with logout revocation, sliding-window rate limiting, strict file signature/size validation

---

## Project Structure
```text
CareerIQ/
├── backend/
│   ├── alembic/                    # Database migrations
│   ├── app/
│   │   ├── api/routes/             # Modular FastAPI routers (auth, profile, resumes, jobs, skills, roadmaps, careers, market, assessments, dashboard, public)
│   │   ├── core/                   # Config, DB engine, security, rate limiter
│   │   ├── models/                 # Normalized SQLAlchemy ORM models
│   │   ├── schemas/                # Pydantic v2 validation schemas
│   │   ├── services/               # Resume parser, NLP taxonomy, TF-IDF matching, job feed, roadmaps, analytics
│   │   └── main.py                 # FastAPI entrypoint
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/             # UI component system + collapsible AppShell
│   │   ├── context/                # AuthContext + GuestWorkspaceContext
│   │   ├── pages/                  # Landing, Auth, Dashboard, Resume, Job Match, Skill Gap, Roadmap, Explorer, Market, Assessments, Profile
│   │   ├── services/               # Typed API client
│   │   └── types/                  # TypeScript interfaces
│   ├── .env.example
│   └── package.json
├── data/
│   ├── skill_taxonomy.json         # 85+ canonical skills & aliases (IT + Finance, Marketing, Product, HR, Ops, Sales, Engineering)
│   ├── career_roles.json           # 22 multi-sector career role definitions
│   ├── assessments.json            # 12 quiz categories (120 questions with explanations)
│   ├── sample_jobs.json            # 23 multi-sector sample job postings
│   ├── sample_market_data.csv      # 112-row labelled sample market benchmark dataset
│   └── sample_resumes/             # 5 sample resumes (Data Analyst, SWE, ML Engineer, Financial Analyst, Digital Marketer)
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   └── API.md
└── tests/
    ├── conftest.py
    ├── test_auth_and_profile.py
    ├── test_resume_and_skills.py
    ├── test_matching_gap_roadmap.py
    ├── test_public_tools.py
    └── test_security_and_multisector.py
```

---

## How to Start CareerIQ (Per-Terminal Guide)

You need **2 terminals running side by side** (Terminal 1 for the Backend API, Terminal 2 for the Frontend UI), plus an optional **Terminal 3** for running tests.

> **Windows Note:** Use **Command Prompt (`cmd.exe`)** and run Python tools via `python -m ...` (instead of `.venv\Scripts\pip.exe` or `uvicorn.exe`) so Windows Device Guard policies do not block unsigned `.exe` script stubs inside `.venv\Scripts\`.

---

### Terminal 1 — Backend API (FastAPI)

**Windows Command Prompt (`cmd.exe`):**
1. Open Command Prompt and move into `backend/`:
   ```bat
   cd C:\Users\suruc\OneDrive\Desktop\project\CareerIQ\backend
   ```
2. Create and activate the virtual environment *(only create `.venv` the first time)*:
   ```bat
   py -m venv .venv
   .venv\Scripts\activate.bat
   ```
3. Copy `.env.example` to `.env` *(first time only)* and install Python dependencies:
   ```bat
   copy .env.example .env
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```
4. *(Optional)* To use **PostgreSQL** instead of the default SQLite fallback, edit `backend/.env` and set:
   ```env
   DATABASE_URL=postgresql+psycopg2://careeriq:your_password@localhost:5432/careeriq
   ```
5. *(Optional)* Run Alembic migrations manually (FastAPI also initializes tables & seed data automatically on startup):
   ```bat
   python -m alembic upgrade head
   ```
6. Start the FastAPI server and **leave Terminal 1 open**:
   ```bat
   python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   Wait until you see `INFO: Application startup complete.`
   - API health check: `http://127.0.0.1:8000/api/health`
   - Swagger API docs: `http://127.0.0.1:8000/docs`

**macOS / Linux (`bash` / `zsh`):**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
cp .env.example .env
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

---

### Terminal 2 — Frontend Web App (React + Vite)

Open a **second** terminal window (keep Terminal 1 running):

**Windows Command Prompt (`cmd.exe`) / macOS / Linux:**
```bat
cd C:\Users\suruc\OneDrive\Desktop\project\CareerIQ\frontend
npm install
npm run dev
```
*(Run `npm install` only the first time or when `package.json` changes. Wait until Vite prints `Local: http://localhost:5173/` and leave Terminal 2 open.)*

### Open the Application
Open **http://localhost:5173** in your browser.
*(Do not open `127.0.0.1:8000` in your browser as the main UI—port `8000` is the JSON API server proxied automatically by Vite on port `5173`.)*

---

### Terminal 3 — Automated Tests & Build Check (Optional)

Open a **third** terminal from the repository root (`CareerIQ/`):

**Run Backend `pytest` Suite:**
```bat
cd C:\Users\suruc\OneDrive\Desktop\project\CareerIQ
backend\.venv\Scripts\activate.bat
python -m pytest -v
```
*(On macOS/Linux: `source backend/.venv/bin/activate && python -m pytest -v`)*

**Verify Frontend TypeScript & Production Build:**
```bat
cd C:\Users\suruc\OneDrive\Desktop\project\CareerIQ\frontend
npm run build
```

---

## Demo Account (Optional)
A clearly labelled sample demo account is seeded automatically on startup:
- **Email**: `demo@careeriq.local`
- **Password**: `DemoCareerIQ2026!`

Real user registrations (`is_demo=False`) are stored separately from demo records.

---

## Known Limitations & Optional External Credentials
- **Job Match Scores**: Transparent analytical estimates only (65% normalized skill coverage + 35% TF-IDF cosine similarity). Not an actual employer ATS score.
- **Scanned PDFs**: Image-only PDFs without embedded selectable text cannot be parsed without an external OCR service.
- **Practice Assessments**: Self-check quizzes with explanations—not proctored or validated professional certifications.
- **Job Postings & Market Intelligence**:
  - **Live Public Jobs**: Job Match includes a **Live Public Jobs** toggle powered by **Remotive** / **Arbeitnow** public APIs (no key required) when reachable, alongside 15 clearly labelled sample postings in `data/sample_jobs.json`.
  - **Market Intelligence**: Uses an included, clearly labelled sample dataset (`data/sample_market_data.csv`) when no live external API is configured.
  - Optional credentials in `backend/.env`:
    - `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` (prioritizes Adzuna live job search when configured)
    - `BLS_API_KEY` (optional US Bureau of Labor Statistics API key for future live market extensions)
- **Monetization**: All core features are free; no payment gateway or ads are active in this release.

---

## Author & Copyright
- **Created by**: **Suruchi Doke**
- **Live App**: https://careeriq-frontend-kohl.vercel.app
- **Portfolio**: https://suruchidoke.github.io/portfolio/
- **License**: All Rights Reserved — see [LICENSE](LICENSE) (proprietary copyright; no copying, modification, or redistribution without written permission)

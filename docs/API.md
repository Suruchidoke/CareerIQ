# CareerIQ API Documentation

Interactive OpenAPI/Swagger documentation is automatically served by FastAPI at `/docs` and ReDoc at `/redoc` when the backend is running.

## Endpoints Summary

### Health & Plans
- `GET /api/health` — Service health and active database backend (`sqlite` or `postgresql`).
- `GET /api/plans` — Active free tier and planned future tier overview (no billing or ads enabled).

### Authentication (`/api/auth`)
- `POST /api/auth/register` — Create user account and initialize profile/progress.
- `POST /api/auth/login` — Authenticate with email/password and receive Bearer JWT.
- `POST /api/auth/logout` — Revoke active JWT token (`jti` blocklist).
- `GET /api/auth/me` — Return current authenticated user.

### Profile (`/api/profile`)
- `GET /api/profile` — Fetch current user's profile.
- `PUT /api/profile` — Update education, experience, target role, skills (auto-normalized), and goals.
- `DELETE /api/profile/account` — Permanently delete personal user account, uploaded files, and history.

### Resume Analyzer (`/api/resumes`)
- `POST /api/resumes/upload` — Upload `.pdf` or `.docx` (max 5 MB), extract text, analyze sections/skills.
- `GET /api/resumes` — List user's uploaded resumes.
- `GET /api/resumes/{resume_id}` — Fetch full resume analysis and extracted text.
- `DELETE /api/resumes/{resume_id}` — Delete resume record and stored file.

### Job Match Analyzer (`/api/jobs`)
- `POST /api/jobs/analyze` — Compare selected resume against pasted job description (`overall_score`, `skill_coverage_score`, `tfidf_similarity_score`, disclaimer).
- `GET /api/jobs` — List user's saved job matches.
- `DELETE /api/jobs/{match_id}` — Delete a saved job match.

### Skill Gap & Taxonomy (`/api/skills`)
- `GET /api/skills/taxonomy` — List canonical skills and aliases.
- `GET /api/skills/gap-analysis?role_slug=...` — Classify skills into `Strong`, `Developing`, `Missing`.

### Learning Roadmaps (`/api/roadmaps`)
- `POST /api/roadmaps/generate` — Generate weekly milestones for `target_role` and `weekly_hours`.
- `GET /api/roadmaps` — List user's roadmaps.
- `PATCH /api/roadmaps/tasks/{task_id}/toggle` — Toggle completion status of a milestone task.
- `DELETE /api/roadmaps/{roadmap_id}` — Delete a roadmap.

### Career Path Explorer & Market Intelligence
- `GET /api/careers/roles` — List all career role profiles.
- `GET /api/careers/roles/{slug}` — Single role detail.
- `GET /api/careers/compare?slugs=data-analyst,data-scientist` — Compare 2–3 roles side by side.
- `GET /api/market/intelligence?role=...` — Aggregated market intelligence with source/date/limitations metadata.

### Skill Assessments & Dashboard
- `GET /api/assessments/categories` — List practice quiz topics.
- `GET /api/assessments/{slug}/questions` — Fetch questions (open without login, without answer keys).
- `POST /api/assessments/submit` — Score answers and save attempt history (authenticated).
- `GET /api/assessments/history` — User's historical attempts.
- `GET /api/dashboard/overview` — Aggregated Career Progress Dashboard metrics.

### Guest / Public Tools (`/api/public`) — No Login Required
- `GET /api/public/jobs/listings?q=...` — Fetch live Adzuna postings if configured, or clearly labelled sample job postings.
- `POST /api/public/resume-analyze` — Stateless PDF/DOCX resume analysis in memory (no files/PII stored).
- `POST /api/public/job-match` — Stateless TF-IDF + skill overlap job match estimation.
- `POST /api/public/skill-gap` — Stateless skill gap comparison against a target role.
- `POST /api/public/roadmap` — Stateless personalized weekly roadmap generator.
- `POST /api/public/assessments/score` — Score practice quiz answers without persisting an account attempt.

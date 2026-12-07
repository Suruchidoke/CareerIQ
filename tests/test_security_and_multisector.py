import io
from docx import Document

from app.core.config import get_settings
from app.core.rate_limit import rate_limiter


def _build_docx_bytes(lines: list[str]) -> bytes:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_cross_user_privacy_isolation(client):
    # Unauthenticated access blocked on private routes
    assert client.get("/api/resumes").status_code == 401
    assert client.get("/api/profile").status_code == 401
    assert client.get("/api/dashboard/overview").status_code == 401

    reg_a = client.post(
        "/api/auth/register",
        json={"email": "usera@example.com", "full_name": "User A", "password": "PasswordA123!"},
    )
    reg_b = client.post(
        "/api/auth/register",
        json={"email": "userb@example.com", "full_name": "User B", "password": "PasswordB123!"},
    )
    assert reg_a.status_code == 201 and reg_b.status_code == 201
    headers_a = {"Authorization": f"Bearer {reg_a.json()['access_token']}"}
    headers_b = {"Authorization": f"Bearer {reg_b.json()['access_token']}"}

    docx_bytes = _build_docx_bytes(
        [
            "USER A CONFIDENTIAL RESUME",
            "SUMMARY",
            "Experienced Financial Analyst skilled in Excel, Financial Modeling & Valuation, and SQL.",
            "EDUCATION",
            "B.S. Finance",
        ]
    )
    up = client.post(
        "/api/resumes/upload",
        headers=headers_a,
        files={
            "file": (
                "private_a.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert up.status_code == 201
    resume_id = up.json()["id"]

    # User B cannot read, delete, or analyze User A's resume
    assert client.get(f"/api/resumes/{resume_id}", headers=headers_b).status_code == 404
    assert client.delete(f"/api/resumes/{resume_id}", headers=headers_b).status_code == 404
    cross_match = client.post(
        "/api/jobs/analyze",
        headers=headers_b,
        json={
            "resume_id": resume_id,
            "title": "Financial Analyst",
            "company": "Test",
            "job_description": "Seeking Financial Analyst with Excel, GAAP, and Financial Modeling skills.",
        },
    )
    assert cross_match.status_code == 404


def test_demo_account_protected_and_populated(client):
    login = client.post(
        "/api/auth/login",
        json={"email": "demo@example.com", "password": "DemoCareerIQ2026!"},
    )
    assert login.status_code == 200
    assert login.json()["user"]["is_demo"] is True
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    dash = client.get("/api/dashboard/overview", headers=headers)
    assert dash.status_code == 200
    body = dash.json()
    assert body["resumes_count"] >= 1
    assert body["job_matches_count"] >= 1
    assert body["active_roadmap"] is not None

    # Shared demo account cannot be deleted
    del_demo = client.delete("/api/profile/account", headers=headers)
    assert del_demo.status_code == 403


def test_career_comparison_and_market_filtering(client):
    # Valid comparison between IT and non-IT role
    comp = client.get("/api/careers/compare?slugs=data-analyst,financial-analyst")
    assert comp.status_code == 200
    comp_data = comp.json()
    assert len(comp_data["roles"]) == 2
    assert "Excel" in comp_data["shared_skills"]
    assert "Communication & Storytelling" in comp_data["shared_skills"]
    assert "Financial Modeling & Valuation" in comp_data["unique_skills_by_role"]["financial-analyst"]

    # Single role rejected with 400
    bad_comp = client.get("/api/careers/compare?slugs=data-analyst")
    assert bad_comp.status_code == 400

    # Market filtering for non-IT role
    mkt = client.get("/api/market/intelligence?role=Financial%20Analyst")
    assert mkt.status_code == 200
    mkt_data = mkt.json()
    assert mkt_data["is_sample_data"] is True
    assert mkt_data["active_role_filter"] == "Financial Analyst"
    top_names = {s["skill_name"] for s in mkt_data["top_skills_by_demand"]}
    assert "Financial Modeling & Valuation" in top_names


def test_non_it_resume_match_gap_and_roadmap(client):
    samples = client.get("/api/public/sample-resumes").json()
    finance_resume = next(s for s in samples if s["id"] == "financial-analyst")
    marketing_resume = next(s for s in samples if s["id"] == "digital-marketer")

    # Finance skill gap check
    fin_gap = client.post(
        "/api/public/skill-gap",
        json={
            "role_slug": "financial-analyst",
            "skills": [],
            "resume_text": finance_resume["text"],
        },
    )
    assert fin_gap.status_code == 200
    fin_data = fin_gap.json()
    assert fin_data["role_title"] == "Financial Analyst"
    assert fin_data["overall_readiness_score"] >= 65.0
    assert fin_data["strong_count"] >= 3

    # Digital Marketing job match & roadmap generation
    mkt_match = client.post(
        "/api/public/job-match",
        json={
            "resume_text": marketing_resume["text"],
            "title": "Digital Marketing Specialist",
            "company": "Sample Brand",
            "job_description": (
                "Seeking Digital Marketing Specialist skilled in SEO, Google Ads, copywriting, "
                "HubSpot CRM, Meta Ads, Statistics, and Communication."
            ),
        },
    )
    assert mkt_match.status_code == 200
    assert mkt_match.json()["overall_score"] >= 50.0

    mkt_rm = client.post(
        "/api/public/roadmap",
        json={
            "target_role": "Digital Marketing Specialist",
            "weekly_hours": 6,
            "skills": ["SEO & Search Marketing"],
            "resume_text": "",
        },
    )
    assert mkt_rm.status_code == 200
    assert len(mkt_rm.json()["tasks"]) >= 3


def test_rate_limiting_returns_429(client):
    settings = get_settings()
    rate_limiter.reset()
    limit = settings.RATE_LIMIT_AUTH_PER_MINUTE

    for _ in range(limit):
        resp = client.post(
            "/api/auth/login",
            json={"email": "nobody@example.com", "password": "wrong"},
        )
        assert resp.status_code == 401

    throttled = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "wrong"},
    )
    assert throttled.status_code == 429
    assert "Retry-After" in throttled.headers
    rate_limiter.reset()


def test_empty_states_for_new_user(client, registered_headers):
    dash = client.get("/api/dashboard/overview", headers=registered_headers)
    assert dash.status_code == 200
    data = dash.json()
    assert data["resumes_count"] == 0
    assert data["job_matches_count"] == 0
    assert data["assessments_completed"] == 0
    assert data["active_roadmap"] is None
    assert client.get("/api/resumes", headers=registered_headers).json() == []
    assert client.get("/api/jobs", headers=registered_headers).json() == []
    assert client.get("/api/roadmaps", headers=registered_headers).json() == []
    assert client.get("/api/assessments/history", headers=registered_headers).json() == []

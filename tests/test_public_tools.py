import io
from docx import Document


def _make_docx(lines: list[str]) -> bytes:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_public_tools_work_without_login(client):
    # 1. Job listings feed (sample fallback when Adzuna keys unset)
    listings = client.get("/api/public/jobs/listings?q=Data")
    assert listings.status_code == 200
    body = listings.json()
    assert body["is_sample_data"] is True
    assert len(body["jobs"]) >= 1

    # 2. Guest resume analysis (in-memory, no DB persistence)
    docx_bytes = _make_docx(
        [
            "SUMMARY",
            "Graduating student skilled in Python programming, SQL, and Pandas.",
            "EDUCATION",
            "B.S. Data Science",
            "EXPERIENCE",
            "Data Intern: Built Postgres queries and Tableau KPI dashboards.",
            "SKILLS",
            "Python, SQL, Pandas, Tableau",
        ]
    )
    res = client.post(
        "/api/public/resume-analyze",
        files={
            "file": (
                "guest_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert res.status_code == 200
    parsed = res.json()
    assert parsed["persisted"] is False
    assert parsed["completeness_score"] >= 50
    skill_names = {s["skill_name"] for s in parsed["extracted_skills"]}
    assert {"Python", "SQL", "Pandas", "PostgreSQL", "Tableau"}.issubset(skill_names)

    # 3. Guest job match
    jm = client.post(
        "/api/public/job-match",
        json={
            "resume_text": parsed["extracted_text"],
            "title": "Junior Data Analyst",
            "company": "Sample Co",
            "job_description": "Looking for SQL, Python, Pandas, Power BI, and Statistics experience.",
        },
    )
    assert jm.status_code == 200
    assert jm.json()["persisted"] is False
    assert "overall_score" in jm.json()

    # 4. Guest skill gap & roadmap
    gap = client.post(
        "/api/public/skill-gap",
        json={"role_slug": "data-analyst", "skills": ["Python", "SQL"], "resume_text": ""},
    )
    assert gap.status_code == 200
    assert gap.json()["role_title"] == "Data Analyst"

    rm = client.post(
        "/api/public/roadmap",
        json={"target_role": "Data Analyst", "weekly_hours": 8, "skills": ["SQL"], "resume_text": ""},
    )
    assert rm.status_code == 200
    assert rm.json()["persisted"] is False
    assert len(rm.json()["tasks"]) >= 1

    # 5. Public assessment questions & guest scoring
    qs = client.get("/api/assessments/python/questions")
    assert qs.status_code == 200
    answers = {q["id"]: 0 for q in qs.json()}
    # 6. Multi-sector expanded datasets verification
    roles = client.get("/api/careers/roles")
    assert roles.status_code == 200
    assert len(roles.json()) >= 22

    taxonomy = client.get("/api/skills/taxonomy")
    assert taxonomy.status_code == 200
    assert len(taxonomy.json()) >= 85

    categories = client.get("/api/assessments/categories")
    assert categories.status_code == 200
    assert len(categories.json()) >= 12

    samples = client.get("/api/public/sample-resumes")
    assert samples.status_code == 200
    assert len(samples.json()) == 5

    text_res = client.post(
        "/api/public/resume-analyze-text",
        json={
            "resume_text": samples.json()[3]["text"],
            "filename": "priya_finance.txt",
            "target_role": "Financial Analyst",
        },
    )
    assert text_res.status_code == 200
    assert "Financial Modeling & Valuation" in {
        s["skill_name"] for s in text_res.json()["extracted_skills"]
    }

    scored = client.post(
        "/api/public/assessments/score",
        json={"category_slug": "python", "answers": answers},
    )
    assert scored.status_code == 200
    assert scored.json()["persisted"] is False
    assert scored.json()["total_questions"] == len(qs.json())

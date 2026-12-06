import io
from docx import Document


def _upload_test_resume(client, headers) -> int:
    doc = Document()
    for line in [
        "SUMMARY",
        "Data Analyst candidate experienced in SQL, Python, Pandas, and Data Visualization.",
        "EDUCATION",
        "B.S. Statistics",
        "EXPERIENCE",
        "Built SQL dashboards in Tableau and analyzed retention metrics with Python.",
        "PROJECTS",
        "Customer segmentation analysis using scikit-learn and NumPy.",
        "SKILLS",
        "SQL, Python, Pandas, NumPy, Tableau, Statistics, Git",
    ]:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)

    res = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={
            "file": (
                "analyst.docx",
                buf.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert res.status_code == 201
    return res.json()["id"]


def test_job_match_skill_gap_roadmap_and_assessment(client, registered_headers):
    resume_id = _upload_test_resume(client, registered_headers)

    # 1. Job match analysis
    jm_res = client.post(
        "/api/jobs/analyze",
        headers=registered_headers,
        json={
            "resume_id": resume_id,
            "title": "Data Analyst",
            "company": "TestCorp",
            "job_description": (
                "Looking for a Data Analyst proficient in SQL, Python, Pandas, Tableau, "
                "Power BI, and Statistics to build KPI dashboards and run A/B experiments."
            ),
        },
    )
    assert jm_res.status_code == 201
    jm = jm_res.json()
    assert 0.0 <= jm["overall_score"] <= 100.0
    assert "NOT an actual employer Applicant Tracking System" in jm["disclaimer"]
    matched_names = {s["skill_name"] for s in jm["matched_skills"]}
    missing_names = {s["skill_name"] for s in jm["missing_skills"]}
    assert "SQL" in matched_names
    assert "Power BI" in missing_names

    # 2. Skill Gap Analysis
    gap_res = client.get("/api/skills/gap-analysis?role_slug=data-analyst", headers=registered_headers)
    assert gap_res.status_code == 200
    gap = gap_res.json()
    assert gap["role_title"] == "Data Analyst"
    assert gap["strong_count"] >= 1
    assert gap["missing_count"] >= 1

    # 3. Roadmap Generation & Task Toggle
    rm_res = client.post(
        "/api/roadmaps/generate",
        headers=registered_headers,
        json={"target_role": "Data Analyst", "weekly_hours": 8},
    )
    assert rm_res.status_code == 201
    rm = rm_res.json()
    assert rm["total_tasks"] >= 1
    first_task_id = rm["tasks"][0]["id"]

    toggle_res = client.patch(
        f"/api/roadmaps/tasks/{first_task_id}/toggle",
        headers=registered_headers,
    )
    assert toggle_res.status_code == 200
    assert toggle_res.json()["is_completed"] is True

    # 4. Assessment Submission
    q_res = client.get("/api/assessments/sql/questions", headers=registered_headers)
    assert q_res.status_code == 200
    questions = q_res.json()
    assert len(questions) >= 5

    answers = {q["id"]: 0 for q in questions}
    sub_res = client.post(
        "/api/assessments/submit",
        headers=registered_headers,
        json={"category_slug": "sql", "answers": answers},
    )
    assert sub_res.status_code == 201
    attempt = sub_res.json()
    assert attempt["total_questions"] == len(questions)
    assert "not a validated professional certification" in attempt["disclaimer"].lower()

    # 5. Market Intelligence uses labelled sample dataset
    mkt_res = client.get("/api/market/intelligence")
    assert mkt_res.status_code == 200
    mkt = mkt_res.json()
    assert mkt["is_sample_data"] is True
    assert len(mkt["role_salaries"]) >= 6
    assert mkt["role_clusters"]["enabled"] is True

import io
from docx import Document
from app.services.nlp_skills import extract_skills_from_text


def _build_sample_docx_bytes(lines: list[str]) -> bytes:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_skill_extraction_normalizes_aliases():
    text = (
        "Experienced in Python programming, ML pipelines with scikit learn, "
        "Postgres queries, and interactive Tableau dashboards."
    )
    skills = extract_skills_from_text(text)
    names = {s.skill_name for s in skills}
    assert "Python" in names
    assert "Machine Learning" in names
    assert "scikit-learn" in names
    assert "PostgreSQL" in names
    assert "Tableau" in names


def test_upload_valid_docx_resume_and_delete(client, registered_headers):
    docx_bytes = _build_sample_docx_bytes(
        [
            "JANE DOE",
            "SUMMARY",
            "Computer Science graduate skilled in Python programming, SQL, and Pandas.",
            "EDUCATION",
            "B.S. in Data Science, State University (2026)",
            "EXPERIENCE",
            "Analytics Intern: Built SQL queries in Postgres and automated KPI reports reducing prep by 30%.",
            "PROJECTS",
            "Predictive churn modeling using ML and scikit-learn.",
            "SKILLS",
            "Python, SQL, Pandas, Tableau, Git",
        ]
    )

    res = client.post(
        "/api/resumes/upload",
        headers=registered_headers,
        files={
            "file": (
                "jane_doe_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert res.status_code == 201
    data = res.json()
    assert data["completeness_score"] >= 70
    assert data["detected_sections"]["education"] is True
    assert data["detected_sections"]["experience"] is True
    skill_names = {s["skill_name"] for s in data["extracted_skills"]}
    assert {"Python", "SQL", "Pandas", "PostgreSQL", "Machine Learning"}.issubset(skill_names)

    # Delete resume
    del_res = client.delete(f"/api/resumes/{data['id']}", headers=registered_headers)
    assert del_res.status_code == 200

    list_res = client.get("/api/resumes", headers=registered_headers)
    assert list_res.status_code == 200
    assert list_res.json() == []


def test_invalid_resume_uploads_rejected(client, registered_headers):
    # Unsupported extension
    bad_ext = client.post(
        "/api/resumes/upload",
        headers=registered_headers,
        files={"file": ("malware.exe", b"MZ" + b"0" * 100, "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    # Fake PDF magic bytes
    fake_pdf = client.post(
        "/api/resumes/upload",
        headers=registered_headers,
        files={"file": ("not_a_pdf.pdf", b"PLAIN_TEXT_NOT_PDF" * 10, "application/pdf")},
    )
    assert fake_pdf.status_code == 400

    # Empty file
    empty_file = client.post(
        "/api/resumes/upload",
        headers=registered_headers,
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert empty_file.status_code == 400

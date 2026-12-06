import re
from typing import Any, Dict, List, Optional, Sequence

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.services.nlp_skills import extract_skills_from_text, normalize_skill_name

settings = get_settings()

ATS_DISCLAIMER = (
    "Estimated Match Score only: calculated transparently from normalized skill overlap and "
    "TF-IDF textual cosine similarity. This is NOT an actual employer Applicant Tracking System (ATS) "
    "decision or guarantee of interview selection."
)


def compute_tfidf_similarity(text_a: str, text_b: str) -> float:
    """Compute TF-IDF cosine similarity (0-100) between two documents using scikit-learn."""
    a = (text_a or "").strip()
    b = (text_b or "").strip()
    if not a or not b:
        return 0.0

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=1,
    )
    try:
        matrix = vectorizer.fit_transform([a, b])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    except ValueError:
        return 0.0

    return round(max(0.0, min(100.0, sim * 100.0)), 1)


def _extract_relevant_snippets(resume_text: str, matched_skill_names: Sequence[str], limit: int = 4) -> List[str]:
    if not resume_text or not matched_skill_names:
        return []
    lines = [line.strip(" -•\t") for line in re.split(r"[\n.]+", resume_text) if len(line.strip()) > 25]
    snippets: List[str] = []
    lowered_skills = [s.lower() for s in matched_skill_names]

    for line in lines:
        low = line.lower()
        if any(re.search(rf"(?<![a-z0-9_]){re.escape(sk)}(?![a-z0-9_])", low) for sk in lowered_skills):
            snippets.append(line[:220])
        if len(snippets) >= limit:
            break
    return snippets


def analyze_job_match(
    resume_text: str,
    resume_skills: Sequence[dict],
    job_description_text: str,
    db: Optional[Session] = None,
) -> Dict[str, Any]:
    """Compare a resume against a job description transparently."""
    jd_matches = extract_skills_from_text(job_description_text, db=db)

    resume_skill_map = {s["skill_name"]: s for s in resume_skills}
    jd_skill_names = [m.skill_name for m in jd_matches]

    matched_skills: List[dict] = []
    missing_skills: List[dict] = []

    if jd_matches:
        total_weight = 0.0
        matched_weight = 0.0
        for jd_skill in jd_matches:
            # Repeated mentions in JD increase relative importance slightly
            weight = 1.0 + min(0.5, (jd_skill.mention_count - 1) * 0.2)
            total_weight += weight
            if jd_skill.skill_name in resume_skill_map:
                matched_weight += weight
                r_info = resume_skill_map[jd_skill.skill_name]
                matched_skills.append(
                    {
                        "skill_name": jd_skill.skill_name,
                        "category": jd_skill.category,
                        "resume_confidence": r_info.get("confidence", 0.85),
                        "jd_mentions": jd_skill.mention_count,
                    }
                )
            else:
                missing_skills.append(
                    {
                        "skill_name": jd_skill.skill_name,
                        "category": jd_skill.category,
                        "jd_mentions": jd_skill.mention_count,
                        "priority": "High" if jd_skill.mention_count >= 2 else "Medium",
                    }
                )
        skill_coverage = round((matched_weight / total_weight) * 100.0, 1) if total_weight > 0 else 0.0
    else:
        skill_coverage = 0.0

    tfidf_score = compute_tfidf_similarity(resume_text, job_description_text)

    w_skills = settings.MATCH_WEIGHT_SKILLS
    w_tfidf = settings.MATCH_WEIGHT_TFIDF
    weight_sum = w_skills + w_tfidf
    if weight_sum <= 0:
        w_skills, w_tfidf = 0.65, 0.35
    else:
        w_skills, w_tfidf = w_skills / weight_sum, w_tfidf / weight_sum

    if jd_matches:
        overall_score = round((w_skills * skill_coverage) + (w_tfidf * tfidf_score), 1)
    else:
        overall_score = tfidf_score

    relevant_experience = _extract_relevant_snippets(
        resume_text, [m["skill_name"] for m in matched_skills], limit=4
    )

    suggestions: List[str] = []
    if missing_skills:
        top_missing = [m["skill_name"] for m in missing_skills[:5]]
        suggestions.append(
            f"Address missing skills if you have relevant experience or plan projects around: {', '.join(top_missing)}."
        )
    if tfidf_score < 25.0:
        suggestions.append(
            "Textual overlap is modest. Mirror authentic terminology from the job responsibilities where it reflects your real work."
        )
    if not relevant_experience and matched_skills:
        suggestions.append(
            "Include matched skills inside concrete experience or project bullets rather than only in a skills list."
        )
    if not jd_matches:
        suggestions.append(
            "Few standardized technical skills were detected in this job description; rely on the TF-IDF textual overlap and review domain requirements manually."
        )
    if not suggestions:
        suggestions.append(
            "Strong alignment across key skills. Tailor your top summary and 2-3 bullets to emphasize outcomes relevant to this role."
        )

    methodology_note = (
        f"Composite Estimate = {int(round(w_skills * 100))}% Weighted Skill Coverage ({skill_coverage}%) + "
        f"{int(round(w_tfidf * 100))}% TF-IDF Cosine Similarity ({tfidf_score}%). "
        f"Detected {len(matched_skills)}/{len(jd_skill_names)} taxonomy skills from the job description."
    )

    return {
        "overall_score": overall_score,
        "skill_coverage_score": skill_coverage,
        "tfidf_similarity_score": tfidf_score,
        "jd_extracted_skills": jd_skill_names,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "relevant_experience": relevant_experience,
        "suggestions": suggestions,
        "methodology_note": methodology_note,
        "disclaimer": ATS_DISCLAIMER,
    }


def compute_skill_gap(
    role_slug: str,
    role_title: str,
    role_core_skills: Sequence[dict],
    resume_skills: Sequence[dict],
    profile_skills: Sequence[str],
    assessment_avg_by_topic: Optional[Dict[str, float]] = None,
    db: Optional[Session] = None,
) -> Dict[str, Any]:
    """Compare current user skills against a selected role using Pandas/NumPy aggregation."""
    resume_map: Dict[str, dict] = {s["skill_name"]: s for s in resume_skills}
    normalized_profile = {normalize_skill_name(s, db=db) for s in profile_skills if s.strip()}
    assessment_map = assessment_avg_by_topic or {}

    rows: List[dict] = []
    for req in role_core_skills:
        skill_name = req["name"]
        category = req.get("category", "General")
        importance = req.get("importance", "Important")
        weight = float(req.get("weight", 1.0))

        coverage = 0.0
        sources: List[str] = []

        if skill_name in resume_map:
            r_info = resume_map[skill_name]
            conf = float(r_info.get("confidence", 0.8))
            mentions = int(r_info.get("mention_count", 1))
            # Base 60 for resume mention + up to 25 from confidence/frequency
            coverage += min(85.0, 55.0 + conf * 20.0 + min(10.0, (mentions - 1) * 5.0))
            sources.append(f"Resume ({mentions}x)")

        if skill_name in normalized_profile:
            coverage = max(coverage, 45.0) if coverage == 0 else min(100.0, coverage + 15.0)
            sources.append("Profile")

        # Check if user passed an assessment related to this skill/category
        for topic_key, avg_score in assessment_map.items():
            if topic_key.lower() in skill_name.lower() or skill_name.lower() in topic_key.lower():
                if avg_score >= 75:
                    coverage = min(100.0, max(coverage, 65.0) + 15.0)
                elif avg_score >= 50:
                    coverage = min(100.0, max(coverage, 45.0) + 10.0)
                sources.append(f"Quiz ({avg_score:.0f}%)")

        coverage = round(min(100.0, coverage), 1)
        if coverage >= 70.0:
            status_label = "Strong"
        elif coverage >= 35.0:
            status_label = "Developing"
        else:
            status_label = "Missing"

        rows.append(
            {
                "skill_name": skill_name,
                "category": category,
                "status": status_label,
                "importance": importance,
                "importance_weight": weight,
                "user_coverage": coverage,
                "sources": sources,
            }
        )

    if rows:
        df = pd.DataFrame(rows)
        weights = df["importance_weight"].to_numpy(dtype=float)
        coverages = df["user_coverage"].to_numpy(dtype=float)
        overall_readiness = round(float(np.average(coverages, weights=weights)), 1) if weights.sum() > 0 else 0.0

        cat_grouped = (
            df.groupby("category", as_index=False)
            .agg(
                avg_coverage=("user_coverage", "mean"),
                skill_count=("skill_name", "count"),
                avg_importance=("importance_weight", "mean"),
            )
            .sort_values("avg_coverage", ascending=False)
        )
        category_summary = [
            {
                "category": r["category"],
                "avg_coverage": round(float(r["avg_coverage"]), 1),
                "skill_count": int(r["skill_count"]),
                "avg_importance": round(float(r["avg_importance"]), 2),
            }
            for _, r in cat_grouped.iterrows()
        ]
        strong_count = int((df["status"] == "Strong").sum())
        developing_count = int((df["status"] == "Developing").sum())
        missing_count = int((df["status"] == "Missing").sum())
    else:
        overall_readiness = 0.0
        category_summary = []
        strong_count = developing_count = missing_count = 0

    scoring_explanation = (
        "Readiness is a weighted average of your skill coverage across the role's target competencies "
        "(weighted by skill importance). Strong (>=70%) combines resume evidence, repeated usage, profile "
        "skills, and quiz scores; Developing (35-69%) indicates partial exposure; Missing (<35%) highlights priority gaps."
    )

    return {
        "role_slug": role_slug,
        "role_title": role_title,
        "overall_readiness_score": overall_readiness,
        "strong_count": strong_count,
        "developing_count": developing_count,
        "missing_count": missing_count,
        "scoring_explanation": scoring_explanation,
        "skills": rows,
        "category_summary": category_summary,
    }

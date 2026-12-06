import json
from functools import lru_cache
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import get_settings

settings = get_settings()


@lru_cache
def load_sample_jobs() -> List[Dict[str, Any]]:
    path = settings.data_dir / "sample_jobs.json"
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return []


async def fetch_job_listings(
    query: Optional[str] = None,
    country: str = "us",
) -> Dict[str, Any]:
    """Return live Adzuna jobs when credentials are configured; otherwise return clearly labelled sample postings."""
    has_adzuna = bool(settings.ADZUNA_APP_ID and settings.ADZUNA_APP_KEY)
    search_term = (query or "").strip()

    if has_adzuna:
        try:
            url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
            params = {
                "app_id": settings.ADZUNA_APP_ID,
                "app_key": settings.ADZUNA_APP_KEY,
                "results_per_page": 10,
                "what": search_term or "data analyst software engineer",
            }
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(url, params=params)
                resp.raise_for_status()
                payload = resp.json()

            jobs = []
            for item in payload.get("results", []):
                s_min = item.get("salary_min")
                s_max = item.get("salary_max")
                salary_note = (
                    f"${int(s_min):,} - ${int(s_max):,}"
                    if s_min and s_max
                    else "Salary not listed"
                )
                jobs.append(
                    {
                        "id": str(item.get("id", "")),
                        "title": item.get("title", "Job Posting"),
                        "company": (item.get("company") or {}).get("display_name", "Employer"),
                        "location": (item.get("location") or {}).get("display_name", "Unspecified"),
                        "experience_level": "See description",
                        "salary_note": salary_note,
                        "source": "Adzuna Live Jobs API",
                        "external_url": item.get("redirect_url"),
                        "is_sample": False,
                        "description": item.get("description", ""),
                    }
                )
            return {
                "is_sample_data": False,
                "source_label": "Adzuna Live Jobs API",
                "note": "Live job snippets retrieved from Adzuna. Full descriptions may require opening the external posting.",
                "jobs": jobs,
            }
        except Exception:
            # Fall back transparently to sample postings if external API is unreachable
            pass

    sample_jobs = load_sample_jobs()
    if search_term:
        low = search_term.lower()
        filtered = [
            j
            for j in sample_jobs
            if low in j["title"].lower()
            or low in j["company"].lower()
            or low in j["description"].lower()
        ]
    else:
        filtered = sample_jobs

    return {
        "is_sample_data": True,
        "source_label": "CareerIQ Curated Sample Job Postings",
        "note": (
            "No live job-board API key (ADZUNA_APP_ID / ADZUNA_APP_KEY) is configured in backend/.env. "
            "Pick any clearly labelled sample posting below to test matching immediately, or paste a real job "
            "description from LinkedIn, Indeed, or a company careers page."
        ),
        "jobs": filtered,
    }

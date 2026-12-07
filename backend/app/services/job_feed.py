import html
import json
import re
from functools import lru_cache
from typing import Any, Dict, List, Optional

import httpx

from app.core.config import get_settings

settings = get_settings()


def _strip_html(raw: str, max_len: int = 2400) -> str:
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</p>|</li>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text[:max_len]


@lru_cache
def load_sample_jobs() -> List[Dict[str, Any]]:
    path = settings.data_dir / "sample_jobs.json"
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return []


async def _fetch_remotive_jobs(search_term: str) -> List[Dict[str, Any]]:
    url = "https://remotive.com/api/remote-jobs"
    params: Dict[str, Any] = {"limit": 12}
    if search_term:
        params["search"] = search_term
    async with httpx.AsyncClient(timeout=7.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        payload = resp.json()

    jobs: List[Dict[str, Any]] = []
    for item in payload.get("jobs", [])[:12]:
        desc = _strip_html(item.get("description", ""))
        if not desc:
            continue
        jobs.append(
            {
                "id": f"remotive-{item.get('id', '')}",
                "title": item.get("title", "Remote Role"),
                "company": item.get("company_name", "Employer"),
                "location": item.get("candidate_required_location") or "Remote",
                "experience_level": item.get("job_type") or "Full-time",
                "salary_note": item.get("salary") or "Salary not listed",
                "source": "Remotive Public Jobs API (Live)",
                "external_url": item.get("url"),
                "is_sample": False,
                "description": desc,
            }
        )
    return jobs


async def _fetch_arbeitnow_jobs(search_term: str) -> List[Dict[str, Any]]:
    url = "https://www.arbeitnow.com/api/job-board-api"
    async with httpx.AsyncClient(timeout=7.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        payload = resp.json()

    raw_items = payload.get("data", [])
    low = search_term.lower()
    jobs: List[Dict[str, Any]] = []
    for idx, item in enumerate(raw_items):
        title = item.get("title", "")
        desc = _strip_html(item.get("description", ""))
        tags = " ".join(item.get("tags") or [])
        if low and low not in title.lower() and low not in desc.lower() and low not in tags.lower():
            continue
        jobs.append(
            {
                "id": f"arbeitnow-{item.get('slug', idx)}",
                "title": title or "Tech Role",
                "company": item.get("company_name", "Employer"),
                "location": item.get("location") or ("Remote" if item.get("remote") else "Europe / Hybrid"),
                "experience_level": ", ".join(item.get("job_types") or []) or "See listing",
                "salary_note": "See employer listing",
                "source": "Arbeitnow Public Jobs API (Live)",
                "external_url": item.get("url"),
                "is_sample": False,
                "description": desc,
            }
        )
        if len(jobs) >= 12:
            break
    return jobs


async def fetch_job_listings(
    query: Optional[str] = None,
    country: str = "us",
    source: str = "auto",
) -> Dict[str, Any]:
    """Fetch live public job feeds (Adzuna/Remotive/Arbeitnow) or fallback to curated sample postings."""
    has_adzuna = bool(settings.ADZUNA_APP_ID and settings.ADZUNA_APP_KEY)
    search_term = (query or "").strip()
    mode = (source or "auto").strip().lower()

    if mode != "sample":
        if has_adzuna:
            try:
                url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
                params = {
                    "app_id": settings.ADZUNA_APP_ID,
                    "app_key": settings.ADZUNA_APP_KEY,
                    "results_per_page": 12,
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
                            "id": f"adzuna-{item.get('id', '')}",
                            "title": item.get("title", "Job Posting"),
                            "company": (item.get("company") or {}).get("display_name", "Employer"),
                            "location": (item.get("location") or {}).get("display_name", "Unspecified"),
                            "experience_level": "See description",
                            "salary_note": salary_note,
                            "source": "Adzuna Live Jobs API",
                            "external_url": item.get("redirect_url"),
                            "is_sample": False,
                            "description": _strip_html(item.get("description", "")),
                        }
                    )
                if jobs:
                    return {
                        "is_sample_data": False,
                        "source_label": "Adzuna Live Jobs API",
                        "note": "Live job listings retrieved from Adzuna.",
                        "jobs": jobs,
                    }
            except Exception:
                pass

        # Zero-key public live job APIs (Remotive -> Arbeitnow) when mode is 'live' or 'auto'
        if mode == "live":
            try:
                remotive_jobs = await _fetch_remotive_jobs(search_term)
                if remotive_jobs:
                    return {
                        "is_sample_data": False,
                        "source_label": "Remotive Live Remote Jobs API",
                        "note": "Live remote postings retrieved from Remotive's public API (no API key required).",
                        "jobs": remotive_jobs,
                    }
            except Exception:
                pass

            try:
                arbeit_jobs = await _fetch_arbeitnow_jobs(search_term)
                if arbeit_jobs:
                    return {
                        "is_sample_data": False,
                        "source_label": "Arbeitnow Live Jobs API",
                        "note": "Live postings retrieved from Arbeitnow's public API (no API key required).",
                        "jobs": arbeit_jobs,
                    }
            except Exception:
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
        "source_label": "CareerIQ Multi-Sector Sample Job Library (23 Roles)",
        "note": (
            "Showing CareerIQ's 23 curated multi-sector sample postings (Tech, Finance, Marketing, Product, HR, Operations, Sales, Mechanical Engineering), or switch to 'Live Public Jobs' above / paste any real job posting."
        ),
        "jobs": filtered,
    }

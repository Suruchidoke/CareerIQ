from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.models import MarketInsightSnapshot

settings = get_settings()


def build_market_intelligence(
    db: Session,
    role_filter: Optional[str] = None,
) -> Dict[str, Any]:
    """Aggregate skill demand, trends, and salary benchmarks using Pandas & NumPy."""
    rows = db.query(MarketInsightSnapshot).all()
    if not rows:
        return {
            "is_sample_data": True,
            "live_api_configured": bool(settings.ADZUNA_APP_ID and settings.ADZUNA_APP_KEY),
            "source_label": "No market records loaded",
            "dataset_date": "N/A",
            "region": "N/A",
            "limitations_note": "No market intelligence dataset is currently loaded.",
            "available_roles": [],
            "role_salaries": [],
            "top_skills_by_demand": [],
            "fastest_growing_skills": [],
            "role_clusters": {
                "enabled": False,
                "note": "Insufficient data for clustering.",
                "clusters": [],
            },
        }

    records = [
        {
            "role_title": r.role_title,
            "skill_name": r.skill_name,
            "demand_index": r.demand_index,
            "trend_pct": r.trend_pct,
            "salary_min_usd": r.salary_min_usd,
            "salary_max_usd": r.salary_max_usd,
            "region": r.region,
            "source_label": r.source_label,
            "dataset_date": r.dataset_date,
            "limitations_note": r.limitations_note,
            "is_sample_data": r.is_sample_data,
        }
        for r in rows
    ]
    df = pd.DataFrame(records)

    available_roles = sorted(df["role_title"].unique().tolist())

    # Role salary summary across all roles
    salary_df = (
        df.groupby("role_title", as_index=False)
        .agg(
            salary_min_usd=("salary_min_usd", "min"),
            salary_max_usd=("salary_max_usd", "max"),
            avg_demand_index=("demand_index", "mean"),
            avg_trend_pct=("trend_pct", "mean"),
            tracked_skills=("skill_name", "count"),
        )
        .sort_values("salary_max_usd", ascending=False)
    )
    salary_df["salary_midpoint_usd"] = np.round(
        (salary_df["salary_min_usd"] + salary_df["salary_max_usd"]) / 2.0
    ).astype(int)

    role_salaries = [
        {
            "role_title": r["role_title"],
            "salary_min_usd": int(r["salary_min_usd"]),
            "salary_max_usd": int(r["salary_max_usd"]),
            "salary_midpoint_usd": int(r["salary_midpoint_usd"]),
            "avg_demand_index": round(float(r["avg_demand_index"]), 1),
            "avg_trend_pct": round(float(r["avg_trend_pct"]), 1),
            "tracked_skills": int(r["tracked_skills"]),
        }
        for _, r in salary_df.iterrows()
    ]

    filtered_df = df[df["role_title"] == role_filter] if role_filter and role_filter in available_roles else df

    skill_demand_df = (
        filtered_df.groupby("skill_name", as_index=False)
        .agg(
            avg_demand_index=("demand_index", "mean"),
            avg_trend_pct=("trend_pct", "mean"),
            roles_requiring=("role_title", "nunique"),
        )
        .sort_values(["avg_demand_index", "roles_requiring"], ascending=[False, False])
        .head(12)
    )

    top_skills_by_demand = [
        {
            "skill_name": r["skill_name"],
            "demand_index": round(float(r["avg_demand_index"]), 1),
            "trend_pct": round(float(r["avg_trend_pct"]), 1),
            "roles_requiring": int(r["roles_requiring"]),
        }
        for _, r in skill_demand_df.iterrows()
    ]

    fastest_df = (
        filtered_df.groupby("skill_name", as_index=False)
        .agg(avg_trend_pct=("trend_pct", "mean"), avg_demand_index=("demand_index", "mean"))
        .sort_values("avg_trend_pct", ascending=False)
        .head(8)
    )
    fastest_growing_skills = [
        {
            "skill_name": r["skill_name"],
            "trend_pct": round(float(r["avg_trend_pct"]), 1),
            "demand_index": round(float(r["avg_demand_index"]), 1),
        }
        for _, r in fastest_df.iterrows()
    ]

    # Exploratory K-Means role grouping ONLY when >= 6 distinct role vectors exist
    pivot = df.pivot_table(
        index="role_title", columns="skill_name", values="demand_index", fill_value=0.0
    )
    if len(pivot) >= 6:
        n_clusters = 3
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(pivot.to_numpy(dtype=float))
        cluster_groups: Dict[int, List[str]] = {i: [] for i in range(n_clusters)}
        for role_name, label in zip(pivot.index.tolist(), labels.tolist()):
            cluster_groups[int(label)].append(role_name)
        role_clusters = {
            "enabled": True,
            "note": (
                "Exploratory K-Means grouping (k=3) computed over sample role-skill demand vectors "
                "to highlight adjacent career families."
            ),
            "clusters": [
                {"cluster_id": cid + 1, "roles": sorted(role_list)}
                for cid, role_list in cluster_groups.items()
                if role_list
            ],
        }
    else:
        role_clusters = {
            "enabled": False,
            "note": "Role clustering skipped: fewer than 6 role skill profiles available.",
            "clusters": [],
        }

    first = rows[0]
    live_configured = bool(settings.ADZUNA_APP_ID and settings.ADZUNA_APP_KEY)
    return {
        "is_sample_data": bool(first.is_sample_data),
        "live_api_configured": live_configured,
        "source_label": first.source_label,
        "dataset_date": first.dataset_date,
        "region": first.region,
        "limitations_note": first.limitations_note,
        "active_role_filter": role_filter if role_filter in available_roles else None,
        "available_roles": available_roles,
        "role_salaries": role_salaries,
        "top_skills_by_demand": top_skills_by_demand,
        "fastest_growing_skills": fastest_growing_skills,
        "role_clusters": role_clusters,
    }

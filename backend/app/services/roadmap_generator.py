from typing import Dict, List, Sequence

SKILL_LEARNING_BLUEPRINTS: Dict[str, dict] = {
    "SQL": {
        "hours": 10,
        "practice": "Write 15 analytical queries using JOINs, GROUP BY, CTEs, and window functions (ROW_NUMBER, LAG, SUM OVER) on a multi-table sales dataset.",
        "project": "Build an E-Commerce Cohort & Revenue Retention SQL workbook with documented query optimizations.",
    },
    "Python": {
        "hours": 12,
        "practice": "Implement clean data-processing scripts using functions, type hints, list/dict comprehensions, and unit tests with pytest.",
        "project": "Create a CLI data cleaning and CSV summary utility with automated test coverage.",
    },
    "Pandas": {
        "hours": 8,
        "practice": "Clean missing values, reshape datasets with melt/pivot_table, and benchmark vectorized group aggregations.",
        "project": "Publish an Exploratory Data Analysis notebook investigating public housing or transit trends.",
    },
    "NumPy": {
        "hours": 6,
        "practice": "Practice array broadcasting, boolean masking, linear algebra operations, and Monte Carlo simulations.",
        "project": "Implement a simulation model for inventory stockout risk using NumPy arrays.",
    },
    "Statistics": {
        "hours": 10,
        "practice": "Work through sampling distributions, confidence intervals, t-tests, chi-square tests, and A/B test power calculations.",
        "project": "Analyze a simulated product A/B experiment and write a decision memo covering p-values and practical significance.",
    },
    "scikit-learn": {
        "hours": 10,
        "practice": "Build reproducible Pipeline + ColumnTransformer workflows with cross-validation and hyperparameter tuning.",
        "project": "Train and evaluate a customer churn classifier comparing Logistic Regression and Random Forest with ROC-AUC.",
    },
    "Machine Learning": {
        "hours": 14,
        "practice": "Compare bias-variance tradeoffs, regularization (L1/L2), precision/recall curves, and error analysis across 3 datasets.",
        "project": "End-to-end predictive modeling project with leakage-free validation and clear feature importance interpretation.",
    },
    "Data Visualization": {
        "hours": 6,
        "practice": "Design 5 chart types (bar, line, scatter, distribution, heatmap) focusing on clear titles, annotations, and accessibility.",
        "project": "Create an executive insight deck translating raw KPI trends into visual takeaways.",
    },
    "Tableau": {
        "hours": 8,
        "practice": "Build calculated fields, parameters, LOD expressions, and interactive dashboard filter actions.",
        "project": "Design an interactive SaaS Revenue & Regional Performance dashboard.",
    },
    "Power BI": {
        "hours": 8,
        "practice": "Model a star schema in Power Query and write core DAX measures (CALCULATE, SAMEPERIODLASTYEAR).",
        "project": "Build a Finance & Operations KPI report with drill-through pages.",
    },
    "Excel": {
        "hours": 6,
        "practice": "Master XLOOKUP, INDEX/MATCH, PivotTables, conditional formatting, and data validation.",
        "project": "Create a dynamic financial or operational budget variance tracker.",
    },
    "ETL & Data Pipelines": {
        "hours": 12,
        "practice": "Design an idempotent extract-transform-load pipeline with schema validation, logging, and incremental loads.",
        "project": "Build a scheduled local Python/SQL pipeline ingesting CSV/API snapshots into normalized tables.",
    },
    "Data Warehousing": {
        "hours": 10,
        "practice": "Design a star schema (fact and dimension tables) and compare slowly changing dimension (SCD Type 1 vs Type 2) strategies.",
        "project": "Model a retail analytics warehouse schema with documented grain and primary/foreign keys.",
    },
    "Apache Spark": {
        "hours": 12,
        "practice": "Practice PySpark DataFrame transformations, partitioning, joins, and avoiding expensive shuffles.",
        "project": "Process a multi-million-row synthetic event log using PySpark and output partitioned Parquet summaries.",
    },
    "PyTorch": {
        "hours": 14,
        "practice": "Implement custom Dataset/DataLoader classes, training loops, gradient clipping, and validation checkpoints.",
        "project": "Train a text or tabular neural model in PyTorch with reproducible experiment tracking.",
    },
    "MLOps": {
        "hours": 10,
        "practice": "Package a trained model behind a FastAPI inference endpoint with input validation, health checks, and model versioning.",
        "project": "Containerize a scikit-learn prediction service with Docker and automated smoke tests.",
    },
    "Docker": {
        "hours": 6,
        "practice": "Write multi-stage Dockerfiles, manage environment variables safely, and compose app + PostgreSQL services.",
        "project": "Containerize a full-stack API + database development environment.",
    },
    "FastAPI": {
        "hours": 8,
        "practice": "Build typed REST endpoints with Pydantic validation, dependency injection, and pytest TestClient coverage.",
        "project": "Create a documented REST microservice backed by SQLAlchemy and PostgreSQL.",
    },
    "React": {
        "hours": 12,
        "practice": "Build reusable accessible components, custom hooks, form validation, and async state handling.",
        "project": "Develop a responsive analytics frontend consuming a typed REST API.",
    },
    "TypeScript": {
        "hours": 8,
        "practice": "Practice strict interfaces, discriminated unions, generics, and typed API client wrappers.",
        "project": "Refactor a JavaScript UI module into strict TypeScript with zero `any` types.",
    },
    "Automated Testing": {
        "hours": 6,
        "practice": "Write unit, integration, and edge-case tests using fixtures and mocking.",
        "project": "Achieve >85% test coverage on core business logic modules.",
    },
    "System Design": {
        "hours": 10,
        "practice": "Diagram caching, indexing, rate limiting, and asynchronous worker tradeoffs for realistic web workloads.",
        "project": "Write an Architecture Decision Record (ADR) for a scalable analytics service.",
    },
    "Cloud Platforms (AWS/GCP/Azure)": {
        "hours": 10,
        "practice": "Learn IAM least privilege, object storage, managed relational databases, and container hosting fundamentals.",
        "project": "Design a low-cost cloud deployment blueprint with budget alerts and secrets management.",
    },
    "Git": {
        "hours": 4,
        "practice": "Practice feature branching, interactive rebasing, resolving merge conflicts, and clean commit messages.",
        "project": "Maintain a clean repository history with pull request templates and checks.",
    },
    "Business Analysis": {
        "hours": 8,
        "practice": "Draft clear problem statements, KPI trees, user stories, and stakeholder tradeoff matrices.",
        "project": "Write a complete Business Requirements Document for a checkout conversion initiative.",
    },
}


def generate_personalized_roadmap(
    target_role: str,
    skill_gap_items: Sequence[dict],
    weekly_hours: int = 8,
) -> dict:
    """Create ordered weekly milestones from missing and developing skills."""
    # Prioritize Missing first (ordered by importance weight), then Developing
    prioritized = [
        item for item in skill_gap_items if item["status"] in ("Missing", "Developing")
    ]
    prioritized.sort(
        key=lambda x: (
            0 if x["status"] == "Missing" else 1,
            -float(x.get("importance_weight", 1.0)),
            float(x.get("user_coverage", 0.0)),
        )
    )

    if not prioritized:
        # Even if user is strong across all listed skills, offer capstone & interview prep
        prioritized = [
            {
                "skill_name": item["skill_name"],
                "status": "Developing",
                "importance": item.get("importance", "Important"),
                "importance_weight": item.get("importance_weight", 1.0),
            }
            for item in list(skill_gap_items)[:3]
        ]

    tasks: List[dict] = []
    current_week = 1
    hours_in_week = 0
    total_hours = 0

    for idx, item in enumerate(prioritized[:10], start=1):
        skill_name = item["skill_name"]
        blueprint = SKILL_LEARNING_BLUEPRINTS.get(
            skill_name,
            {
                "hours": 8,
                "practice": f"Complete structured hands-on exercises applying {skill_name} to realistic domain scenarios and document key takeaways.",
                "project": f"Build a focused mini-project demonstrating {skill_name} for your {target_role} portfolio.",
            },
        )
        est_hours = int(blueprint["hours"])
        if hours_in_week > 0 and (hours_in_week + est_hours) > weekly_hours:
            current_week += 1
            hours_in_week = 0

        hours_in_week += est_hours
        total_hours += est_hours

        priority = (
            "Critical"
            if item["status"] == "Missing" and item.get("importance") == "Core"
            else ("High" if item["status"] == "Missing" else "Medium")
        )

        action_prefix = "Build Foundation in" if item["status"] == "Missing" else "Strengthen & Apply"
        tasks.append(
            {
                "order_index": idx,
                "week_number": current_week,
                "skill_name": skill_name,
                "priority": priority,
                "title": f"{action_prefix} {skill_name}",
                "description": (
                    f"Targeted {item['status'].lower()} skill for {target_role} "
                    f"({item.get('importance', 'Important')} requirement)."
                ),
                "estimated_hours": est_hours,
                "practice_task": blueprint["practice"],
                "project_idea": blueprint["project"],
            }
        )

    total_weeks = max((t["week_number"] for t in tasks), default=1)
    summary = (
        f"Self-paced {total_weeks}-week roadmap ({total_hours} estimated hours at ~{weekly_hours} hrs/week) "
        f"prioritizing your highest-impact skill gaps for {target_role}. "
        "Note: Milestones suggest self-directed practice tasks and portfolio projects without unverified external links."
    )

    return {
        "target_role": target_role,
        "title": f"{target_role} Personalized Roadmap",
        "summary": summary,
        "total_weeks": total_weeks,
        "total_estimated_hours": total_hours,
        "tasks": tasks,
    }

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
    "Financial Modeling & Valuation": {
        "hours": 14,
        "practice": "Build an integrated 3-statement model (Income, Balance Sheet, Cash Flow) and run a 2D WACC/Terminal Growth sensitivity table.",
        "project": "Publish a DCF & comparable-company valuation workbook for a public retail business.",
    },
    "Accounting & GAAP": {
        "hours": 10,
        "practice": "Practice accrual vs cash journal entries, prepaid/deferred revenue schedules, and month-end bank reconciliations.",
        "project": "Create a month-end close checklist and GAAP reconciliation pack for a sample SMB.",
    },
    "Budgeting & Variance Analysis": {
        "hours": 8,
        "practice": "Decompose revenue and OPEX misses into price/rate vs volume variances using waterfall charts.",
        "project": "Build an interactive annual operating budget & variance tracker in Excel.",
    },
    "Risk & Compliance": {
        "hours": 8,
        "practice": "Document segregation-of-duties matrices and design sample internal control tests.",
        "project": "Draft a SOX-style internal controls walkthrough and exception log.",
    },
    "SEO & Search Marketing": {
        "hours": 8,
        "practice": "Perform keyword intent clustering, on-page title/meta optimization, and technical canonical/crawl audits.",
        "project": "Create an SEO growth audit and 5-article organic content brief for a SaaS or e-commerce brand.",
    },
    "Content & Copywriting": {
        "hours": 6,
        "practice": "Write value-driven landing page hero variants, objection-handling FAQs, and 5-step onboarding emails.",
        "project": "Build a conversion copywriting swipe file and landing page wireframe.",
    },
    "Paid Media & Social Campaigns": {
        "hours": 8,
        "practice": "Model funnel economics (CTR, CPC, CPA, ROAS, CAC payback) across search and paid social ad sets.",
        "project": "Design a multi-channel paid acquisition test plan with budget allocation rules.",
    },
    "CRM & Lifecycle Automation": {
        "hours": 8,
        "practice": "Map lead scoring rules, lifecycle stages, and triggered retention/win-back flows.",
        "project": "Document a segmented CRM onboarding & renewal automation blueprint.",
    },
    "Product Management": {
        "hours": 12,
        "practice": "Write a crisp PRD with problem statement, non-goals, user stories, and RICE prioritization.",
        "project": "Publish a full product teardown and quarterly roadmap proposal with North Star metrics.",
    },
    "UX Research & Prototyping": {
        "hours": 8,
        "practice": "Write unbiased behavioral interview scripts and run 3 moderated usability test sessions.",
        "project": "Synthesize user interview insights into low-fidelity wireframes and key design fixes.",
    },
    "Project Management": {
        "hours": 6,
        "practice": "Build a Work Breakdown Structure (WBS), critical-path timeline, and RAID risk register.",
        "project": "Create a cross-functional launch plan with milestone owners and contingency triggers.",
    },
    "Talent Acquisition & Recruiting": {
        "hours": 8,
        "practice": "Design Boolean sourcing strings, structured behavioral scorecards, and funnel conversion tracking.",
        "project": "Build a complete hiring playbook and bias-reduced interview rubric for a core role.",
    },
    "HRIS & People Analytics": {
        "hours": 8,
        "practice": "Analyze headcount plans, attrition cohorts, offer acceptance rates, and time-to-fill metrics.",
        "project": "Create an HR retention & recruiting funnel dashboard in Excel or Power BI.",
    },
    "Employee Relations & HR Compliance": {
        "hours": 8,
        "practice": "Review 30-60-90 day onboarding checklists, performance review rubrics, and documentation standards.",
        "project": "Draft a 90-day employee onboarding playbook and manager coaching guide.",
    },
    "Supply Chain & Logistics": {
        "hours": 10,
        "practice": "Calculate Economic Order Quantity (EOQ), reorder points, safety stock, and ABC SKU tiers.",
        "project": "Build an inventory replenishment & lead-time risk model in Excel.",
    },
    "Lean & Six Sigma": {
        "hours": 8,
        "practice": "Map a multi-step fulfillment process (value stream) and run a 5-Whys / Fishbone root-cause analysis.",
        "project": "Document a DMAIC cycle-time reduction case study for a fulfillment or service workflow.",
    },
    "Vendor & Contract Management": {
        "hours": 6,
        "practice": "Build a weighted vendor RFP scorecard comparing unit cost, lead time, and SLA penalties.",
        "project": "Create a quarterly supplier performance scorecard and SLA review template.",
    },
    "B2B Sales & Pipeline Management": {
        "hours": 8,
        "practice": "Practice MEDDIC/BANT discovery questions, multi-threading, and pipeline stage conversion math.",
        "project": "Build a cold-outreach sequence and discovery call playbook for a B2B product.",
    },
    "Customer Success & Retention": {
        "hours": 8,
        "practice": "Design a customer health-score rubric combining usage, support tickets, and executive sponsorship.",
        "project": "Create an executive QBR deck template and churn-risk intervention playbook.",
    },
    "CAD & Mechanical Design": {
        "hours": 14,
        "practice": "Model parametric multi-part assemblies with mates, interference checks, and GD&T tolerance callouts.",
        "project": "Deliver a complete CAD assembly package with 2D manufacturing drawings and BOM.",
    },
    "Manufacturing & Quality Engineering": {
        "hours": 10,
        "practice": "Conduct a Design-for-Manufacturability (DFM) review and score failure modes using FMEA (Severity x Occurrence x Detection).",
        "project": "Publish a part DFM cost-reduction & FMEA quality validation report.",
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

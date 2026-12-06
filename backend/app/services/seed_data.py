import csv
import json
from pathlib import Path
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.models.models import (
    AssessmentCategory,
    AssessmentAttempt,
    CareerRole,
    JobDescription,
    JobMatch,
    LearningRoadmap,
    MarketInsightSnapshot,
    QuizQuestion,
    Resume,
    ResumeSkill,
    RoadmapTask,
    SkillTaxonomy,
    User,
    UserProfile,
)
from app.services.matching_engine import analyze_job_match, compute_skill_gap
from app.services.progress_service import sync_user_progress
from app.services.resume_parser import analyze_resume_text
from app.services.roadmap_generator import generate_personalized_roadmap

settings = get_settings()

CAREER_ROLES_SEED = [
    {
        "slug": "data-analyst",
        "title": "Data Analyst",
        "category": "Analytics & BI",
        "description": "Transforms raw operational and product data into reliable metrics, dashboards, and clear recommendations for business stakeholders.",
        "prerequisites": [
            "Comfort with tabular spreadsheets and basic algebra",
            "Foundational understanding of descriptive statistics",
            "Curiosity for turning ambiguous questions into measurable queries",
        ],
        "core_skills": [
            {"name": "SQL", "category": "Data & Databases", "importance": "Core", "weight": 1.6},
            {"name": "Excel", "category": "Analytics & BI", "importance": "Core", "weight": 1.3},
            {"name": "Python", "category": "Programming", "importance": "Important", "weight": 1.2},
            {"name": "Pandas", "category": "Data Science", "importance": "Important", "weight": 1.2},
            {"name": "Data Visualization", "category": "Analytics & BI", "importance": "Core", "weight": 1.4},
            {"name": "Tableau", "category": "Analytics & BI", "importance": "Important", "weight": 1.1},
            {"name": "Power BI", "category": "Analytics & BI", "importance": "Important", "weight": 1.1},
            {"name": "Statistics", "category": "Mathematics & Analytics", "importance": "Core", "weight": 1.3},
            {"name": "Data Cleaning", "category": "Data Science", "importance": "Core", "weight": 1.3},
            {"name": "Communication & Storytelling", "category": "Professional Skills", "importance": "Core", "weight": 1.3},
        ],
        "recommended_projects": [
            "E-commerce funnel & customer retention cohort analysis in SQL + Tableau",
            "Public transit or housing affordability exploratory analysis using Python & Pandas",
            "Automated weekly executive KPI dashboard with anomaly callouts",
        ],
        "progression_next": ["Senior Data Analyst", "Analytics Engineer", "Data Scientist", "Product Analyst"],
        "typical_entry_level": "Entry-Level / New Grad Friendly",
        "salary_note": "Sample US benchmark: $68,000 - $108,000 (varies by region and seniority)",
    },
    {
        "slug": "data-scientist",
        "title": "Data Scientist",
        "category": "Data Science & ML",
        "description": "Applies statistical inference, experimentation, and machine learning to forecast outcomes, personalize products, and solve complex analytical problems.",
        "prerequisites": [
            "Strong fluency in Python and SQL data workflows",
            "Probability, hypothesis testing, and linear algebra foundations",
            "Ability to frame business problems as measurable experiments or models",
        ],
        "core_skills": [
            {"name": "Python", "category": "Programming", "importance": "Core", "weight": 1.6},
            {"name": "SQL", "category": "Data & Databases", "importance": "Core", "weight": 1.4},
            {"name": "Machine Learning", "category": "Machine Learning", "importance": "Core", "weight": 1.6},
            {"name": "Statistics", "category": "Mathematics & Analytics", "importance": "Core", "weight": 1.6},
            {"name": "Pandas", "category": "Data Science", "importance": "Core", "weight": 1.3},
            {"name": "NumPy", "category": "Data Science", "importance": "Important", "weight": 1.2},
            {"name": "scikit-learn", "category": "Machine Learning", "importance": "Core", "weight": 1.4},
            {"name": "Feature Engineering", "category": "Machine Learning", "importance": "Important", "weight": 1.3},
            {"name": "Data Visualization", "category": "Analytics & BI", "importance": "Important", "weight": 1.1},
            {"name": "Communication & Storytelling", "category": "Professional Skills", "importance": "Important", "weight": 1.2},
        ],
        "recommended_projects": [
            "Customer churn prediction with cost-sensitive threshold tuning and SHAP-style explanations",
            "End-to-end A/B test power calculator and simulated experiment readout",
            "Demand forecasting pipeline comparing baseline ARIMA/regression against gradient boosting",
        ],
        "progression_next": ["Senior Data Scientist", "ML Engineer", "Applied Scientist", "Data Science Manager"],
        "typical_entry_level": "Junior to Mid-Level",
        "salary_note": "Sample US benchmark: $105,000 - $162,000 (varies by region and seniority)",
    },
    {
        "slug": "ml-engineer",
        "title": "ML Engineer",
        "category": "Machine Learning & AI",
        "description": "Designs, trains, optimizes, and productionizes machine learning systems at scale with strong software engineering and MLOps rigor.",
        "prerequisites": [
            "Production Python software engineering habits (testing, packaging, Git)",
            "Solid understanding of ML training, evaluation, and data leakage",
            "Comfort with Linux, APIs, and containerized services",
        ],
        "core_skills": [
            {"name": "Python", "category": "Programming", "importance": "Core", "weight": 1.6},
            {"name": "Machine Learning", "category": "Machine Learning", "importance": "Core", "weight": 1.6},
            {"name": "PyTorch", "category": "Machine Learning", "importance": "Core", "weight": 1.4},
            {"name": "scikit-learn", "category": "Machine Learning", "importance": "Important", "weight": 1.3},
            {"name": "MLOps", "category": "Machine Learning", "importance": "Core", "weight": 1.5},
            {"name": "Docker", "category": "Cloud & DevOps", "importance": "Core", "weight": 1.4},
            {"name": "FastAPI", "category": "Backend & APIs", "importance": "Important", "weight": 1.3},
            {"name": "Cloud Platforms (AWS/GCP/Azure)", "category": "Cloud & DevOps", "importance": "Core", "weight": 1.4},
            {"name": "Automated Testing", "category": "Software Engineering", "importance": "Important", "weight": 1.2},
            {"name": "Git", "category": "Software Engineering", "importance": "Core", "weight": 1.1},
        ],
        "recommended_projects": [
            "Containerized FastAPI model-serving API with latency benchmarks and automated tests",
            "Fine-tuned NLP text classification pipeline with experiment versioning and drift checks",
            "Batch + real-time feature pipeline deployed with Docker Compose",
        ],
        "progression_next": ["Senior ML Engineer", "Staff AI Systems Architect", "MLOps Lead"],
        "typical_entry_level": "Mid-Level (or SWE/DS transition)",
        "salary_note": "Sample US benchmark: $125,000 - $190,000 (varies by region and seniority)",
    },
    {
        "slug": "business-analyst",
        "title": "Business Analyst",
        "category": "Business & Product",
        "description": "Bridges business strategy and technical teams by eliciting requirements, defining KPIs, analyzing operational workflows, and guiding decisions.",
        "prerequisites": [
            "Clear written and verbal communication skills",
            "Fluency in spreadsheets and structured problem decomposition",
            "Basic familiarity with relational data and KPI reporting",
        ],
        "core_skills": [
            {"name": "Business Analysis", "category": "Business & Product", "importance": "Core", "weight": 1.6},
            {"name": "Excel", "category": "Analytics & BI", "importance": "Core", "weight": 1.5},
            {"name": "SQL", "category": "Data & Databases", "importance": "Core", "weight": 1.4},
            {"name": "Power BI", "category": "Analytics & BI", "importance": "Important", "weight": 1.2},
            {"name": "Tableau", "category": "Analytics & BI", "importance": "Important", "weight": 1.1},
            {"name": "Communication & Storytelling", "category": "Professional Skills", "importance": "Core", "weight": 1.5},
            {"name": "Product Analytics", "category": "Analytics & BI", "importance": "Important", "weight": 1.2},
            {"name": "Data Visualization", "category": "Analytics & BI", "importance": "Important", "weight": 1.2},
        ],
        "recommended_projects": [
            "SaaS onboarding conversion teardown with KPI tree and stakeholder action plan",
            "Supply-chain cost variance workbook in Excel + Power BI",
            "Product requirements & ROI case study for a checkout improvement",
        ],
        "progression_next": ["Senior Business Analyst", "Product Manager", "Strategy & Operations Lead"],
        "typical_entry_level": "Entry-Level / New Grad Friendly",
        "salary_note": "Sample US benchmark: $65,000 - $102,000 (varies by region and seniority)",
    },
    {
        "slug": "data-engineer",
        "title": "Data Engineer",
        "category": "Data Engineering",
        "description": "Builds dependable ingestion pipelines, cloud data warehouses, and distributed data transformations that power analytics and ML teams.",
        "prerequisites": [
            "Strong SQL and Python scripting skills",
            "Understanding of relational schemas, indexing, and file formats",
            "Familiarity with command-line workflows and version control",
        ],
        "core_skills": [
            {"name": "SQL", "category": "Data & Databases", "importance": "Core", "weight": 1.6},
            {"name": "Python", "category": "Programming", "importance": "Core", "weight": 1.5},
            {"name": "ETL & Data Pipelines", "category": "Data Engineering", "importance": "Core", "weight": 1.6},
            {"name": "Data Warehousing", "category": "Data Engineering", "importance": "Core", "weight": 1.5},
            {"name": "PostgreSQL", "category": "Data & Databases", "importance": "Important", "weight": 1.3},
            {"name": "Apache Spark", "category": "Data Engineering", "importance": "Important", "weight": 1.3},
            {"name": "Cloud Platforms (AWS/GCP/Azure)", "category": "Cloud & DevOps", "importance": "Core", "weight": 1.4},
            {"name": "Docker", "category": "Cloud & DevOps", "importance": "Important", "weight": 1.2},
            {"name": "Git", "category": "Software Engineering", "importance": "Core", "weight": 1.1},
        ],
        "recommended_projects": [
            "Incremental ELT pipeline loading public API data into a star-schema PostgreSQL warehouse",
            "PySpark log aggregation benchmark comparing partitioning strategies",
            "Data quality validation suite checking null rates, freshness, and schema drift",
        ],
        "progression_next": ["Senior Data Engineer", "Data Platform Architect", "Analytics Engineering Lead"],
        "typical_entry_level": "Junior to Mid-Level",
        "salary_note": "Sample US benchmark: $110,000 - $168,000 (varies by region and seniority)",
    },
    {
        "slug": "software-developer",
        "title": "Software Developer",
        "category": "Software Engineering",
        "description": "Architects, builds, tests, and maintains reliable web applications, backend APIs, and distributed software products.",
        "prerequisites": [
            "Proficiency in at least one programming language",
            "Foundational data structures, algorithms, and debugging habits",
            "Understanding of HTTP, databases, and Git version control",
        ],
        "core_skills": [
            {"name": "Python", "category": "Programming", "importance": "Important", "weight": 1.3},
            {"name": "TypeScript", "category": "Programming", "importance": "Core", "weight": 1.5},
            {"name": "React", "category": "Frontend", "importance": "Core", "weight": 1.4},
            {"name": "FastAPI", "category": "Backend & APIs", "importance": "Important", "weight": 1.3},
            {"name": "SQL", "category": "Data & Databases", "importance": "Important", "weight": 1.3},
            {"name": "Git", "category": "Software Engineering", "importance": "Core", "weight": 1.3},
            {"name": "Automated Testing", "category": "Software Engineering", "importance": "Core", "weight": 1.4},
            {"name": "System Design", "category": "Software Engineering", "importance": "Important", "weight": 1.3},
            {"name": "Data Structures & Algorithms", "category": "Software Engineering", "importance": "Core", "weight": 1.4},
            {"name": "Docker", "category": "Cloud & DevOps", "importance": "Beneficial", "weight": 1.1},
        ],
        "recommended_projects": [
            "Full-stack SaaS task & analytics app with authentication, PostgreSQL, and automated tests",
            "REST API service with rate limiting, schema validation, and Docker Compose setup",
            "Accessible React + TypeScript dashboard with interactive state and error boundaries",
        ],
        "progression_next": ["Senior Software Engineer", "Tech Lead", "Staff Engineer", "Solutions Architect"],
        "typical_entry_level": "Entry-Level / New Grad Friendly",
        "salary_note": "Sample US benchmark: $95,000 - $158,000 (varies by region and seniority)",
    },
    {
        "slug": "analytics-engineer",
        "title": "Analytics Engineer",
        "category": "Data Engineering & BI",
        "description": "Applies software engineering best practices—version control, testing, and modular SQL modeling—to transform raw warehouse data into trusted analytics datasets.",
        "prerequisites": [
            "Strong SQL modeling skills (CTEs, window functions, joins)",
            "Familiarity with Git workflows and data testing",
            "Understanding of how business teams consume BI metrics",
        ],
        "core_skills": [
            {"name": "SQL", "category": "Data & Databases", "importance": "Core", "weight": 1.7},
            {"name": "Data Warehousing", "category": "Data Engineering", "importance": "Core", "weight": 1.6},
            {"name": "ETL & Data Pipelines", "category": "Data Engineering", "importance": "Core", "weight": 1.5},
            {"name": "Git", "category": "Software Engineering", "importance": "Core", "weight": 1.3},
            {"name": "Python", "category": "Programming", "importance": "Important", "weight": 1.2},
            {"name": "Data Visualization", "category": "Analytics & BI", "importance": "Important", "weight": 1.1},
            {"name": "CI/CD", "category": "Cloud & DevOps", "importance": "Important", "weight": 1.1},
            {"name": "Communication & Storytelling", "category": "Professional Skills", "importance": "Important", "weight": 1.1},
        ],
        "recommended_projects": [
            "Modular SQL staging-to-mart warehouse layer with automated uniqueness and not-null tests",
            "Metric semantic layer documentation for core SaaS ARR, churn, and cohort definitions",
            "CI check pipeline validating SQL style and schema contracts on pull requests",
        ],
        "progression_next": ["Senior Analytics Engineer", "Data Engineer", "Head of Data"],
        "typical_entry_level": "Junior to Mid-Level",
        "salary_note": "Sample US benchmark: $102,000 - $152,000 (varies by region and seniority)",
    },
]

ASSESSMENTS_SEED = [
    {
        "slug": "data-analytics",
        "name": "Data Analytics",
        "description": "Evaluate practical knowledge of KPI design, data cleaning, cohort analysis, and BI storytelling.",
        "difficulty_level": "Foundational to Intermediate",
        "questions": [
            {
                "prompt": "When analyzing skewed customer order values (many small orders, a few huge enterprise orders), which metric best represents the 'typical' order?",
                "options": ["Arithmetic mean", "Median", "Range", "Standard deviation"],
                "correct_index": 1,
                "explanation": "The median is robust to extreme right-tail outliers, whereas the arithmetic mean is pulled upward by a small number of very large orders.",
                "difficulty": "Easy",
            },
            {
                "prompt": "What is the primary purpose of a cohort retention analysis?",
                "options": [
                    "To measure server CPU utilization over time",
                    "To track how groups of users acquired in the same period behave over subsequent periods",
                    "To normalize database foreign keys",
                    "To eliminate seasonality from quarterly revenue",
                ],
                "correct_index": 1,
                "explanation": "Cohort analysis groups users by a shared starting event (such as signup month) and measures retention or engagement across elapsed periods.",
                "difficulty": "Easy",
            },
            {
                "prompt": "A dashboard shows daily active users rose 15%, yet total revenue fell 8%. Which next step is most disciplined?",
                "options": [
                    "Report only the 15% DAU growth to leadership",
                    "Segment DAU and revenue by acquisition channel, user tier, and conversion rate",
                    "Delete the revenue chart to avoid confusion",
                    "Assume the database lost transactions without checking",
                ],
                "correct_index": 1,
                "explanation": "Segmentation isolates whether new low-monetizing users diluted average revenue per user or if paying users experienced friction.",
                "difficulty": "Medium",
            },
            {
                "prompt": "Which chart type is most appropriate for comparing a metric across 6 discrete product categories?",
                "options": ["Horizontal bar chart", "Pie chart with 3D tilt", "Connected scatter plot", "Stacked area chart"],
                "correct_index": 0,
                "explanation": "Bar charts allow accurate visual comparison along a common baseline and keep category labels readable.",
                "difficulty": "Easy",
            },
            {
                "prompt": "Before calculating conversion rate (purchases / sessions), you notice duplicate tracking events for 4% of sessions. What should you do?",
                "options": [
                    "Multiply all rates by 0.96",
                    "Deduplicate events at the session or transaction grain before aggregating",
                    "Drop all sessions from mobile devices",
                    "Use the maximum event timestamp only for purchases",
                ],
                "correct_index": 1,
                "explanation": "Cleaning and deduplicating at the exact unit of analysis prevents inflated numerators or denominators.",
                "difficulty": "Medium",
            },
            {
                "prompt": "What distinguishes a leading indicator from a lagging indicator?",
                "options": [
                    "Leading indicators are always percentages; lagging indicators are dollar amounts",
                    "Leading indicators signal likely future outcomes (e.g., trial activation) while lagging indicators measure realized results (e.g., quarterly churn)",
                    "Lagging indicators are updated daily; leading indicators are updated yearly",
                    "There is no practical difference",
                ],
                "correct_index": 1,
                "explanation": "Leading indicators reflect early behaviors that predict downstream outcomes, enabling faster intervention.",
                "difficulty": "Medium",
            },
            {
                "prompt": "When joining a `users` table to an `orders` table to compute average spend per registered user (including users with 0 orders), which join is required?",
                "options": ["INNER JOIN", "LEFT JOIN from users to orders", "CROSS JOIN", "SELF JOIN"],
                "correct_index": 1,
                "explanation": "A LEFT JOIN retains registered users who have zero orders so they are properly included in the denominator.",
                "difficulty": "Medium",
            },
            {
                "prompt": "Why should metric definitions (such as 'Active User') be documented in a shared semantic layer or glossary?",
                "options": [
                    "To prevent different teams from reporting conflicting numbers for the same KPI",
                    "To increase SQL query execution latency",
                    "To avoid writing unit tests",
                    "To hide data limitations from stakeholders",
                ],
                "correct_index": 0,
                "explanation": "Consistent, documented metric definitions ensure cross-team alignment and trust in analytics reporting.",
                "difficulty": "Easy",
            },
        ],
    },
    {
        "slug": "python",
        "name": "Python",
        "description": "Test core Python syntax, data structures, Pandas workflows, error handling, and clean coding practices.",
        "difficulty_level": "Foundational to Intermediate",
        "questions": [
            {
                "prompt": "Which Python built-in data structure provides O(1) average-time membership checks (`x in container`)?",
                "options": ["list", "tuple", "set", "deque"],
                "correct_index": 2,
                "explanation": "Sets (and dict keys) use hash tables, giving O(1) average lookup time compared to O(n) linear scan for lists and tuples.",
                "difficulty": "Easy",
            },
            {
                "prompt": "What is a common pitfall of using a mutable default argument like `def add_item(item, items=[])`?",
                "options": [
                    "It raises a SyntaxError in Python 3",
                    "The same list object is shared across all calls that omit `items`",
                    "The list is converted to a tuple automatically",
                    "It forces garbage collection on every call",
                ],
                "correct_index": 1,
                "explanation": "Default argument values are evaluated once at function definition time. Use `items=None` and initialize `items = []` inside the function.",
                "difficulty": "Medium",
            },
            {
                "prompt": "In Pandas, what does `df.groupby('department')['salary'].transform('mean')` return?",
                "options": [
                    "A Series aggregated to one row per department",
                    "A Series aligned to the original DataFrame index with each row's department mean",
                    "A dictionary of department averages",
                    "A boolean mask of missing salaries",
                ],
                "correct_index": 1,
                "explanation": "`transform` broadcasts the group-level aggregate back to the original index shape, making row-vs-group comparisons easy.",
                "difficulty": "Medium",
            },
            {
                "prompt": "Which statement best describes a Python generator function using `yield`?",
                "options": [
                    "It loads the entire sequence into RAM immediately",
                    "It produces values lazily one at a time, conserving memory for large streams",
                    "It automatically runs across multiple CPU cores",
                    "It cannot be iterated in a `for` loop",
                ],
                "correct_index": 1,
                "explanation": "Generators evaluate lazily and pause state between `yield` calls, ideal for large files or streaming pipelines.",
                "difficulty": "Medium",
            },
            {
                "prompt": "What does `with open('data.csv', 'r', encoding='utf-8') as f:` guarantee?",
                "options": [
                    "The file is parsed into JSON automatically",
                    "The file descriptor is closed reliably even if an exception occurs inside the block",
                    "The file is locked for exclusive OS-wide access",
                    "UTF-8 errors are silently ignored",
                ],
                "correct_index": 1,
                "explanation": "Context managers (`with`) invoke `__exit__` to clean up resources regardless of exceptions.",
                "difficulty": "Easy",
            },
            {
                "prompt": "In NumPy, why are vectorized operations faster than Python `for` loops over lists?",
                "options": [
                    "NumPy executes contiguous typed array loops in compiled C without per-element Python bytecode dispatch",
                    "NumPy skips floating-point precision checks",
                    "Python `for` loops always write temporary files to disk",
                    "NumPy runs exclusively on GPUs",
                ],
                "correct_index": 0,
                "explanation": "Homogeneous memory layout and C-level loops eliminate Python object boxing and interpreter loop overhead.",
                "difficulty": "Medium",
            },
            {
                "prompt": "Which expression safely retrieves key `'role'` from dictionary `profile` with a fallback `'Unassigned'`?",
                "options": [
                    "profile['role'] or 'Unassigned'",
                    "profile.get('role', 'Unassigned')",
                    "profile.pop('role')",
                    "profile.find('role', 'Unassigned')",
                ],
                "correct_index": 1,
                "explanation": "`dict.get(key, default)` avoids raising a `KeyError` when the key is absent and does not mutate the dictionary.",
                "difficulty": "Easy",
            },
            {
                "prompt": "Why is `if __name__ == '__main__':` used in Python modules?",
                "options": [
                    "To allow importing functions/classes from the file without automatically executing CLI/script entrypoints",
                    "To speed up import resolution",
                    "To declare private variables",
                    "To enable type checking at runtime",
                ],
                "correct_index": 0,
                "explanation": "When imported, `__name__` equals the module name; only direct execution sets `__name__ == '__main__'`.",
                "difficulty": "Easy",
            },
        ],
    },
    {
        "slug": "sql",
        "name": "SQL",
        "description": "Assess SQL querying skills including joins, filtering, window functions, aggregations, and query correctness.",
        "difficulty_level": "Foundational to Intermediate",
        "questions": [
            {
                "prompt": "What is the key difference between `WHERE` and `HAVING` in SQL?",
                "options": [
                    "`WHERE` filters individual rows before grouping; `HAVING` filters grouped rows after `GROUP BY`",
                    "`HAVING` is faster than `WHERE` on indexed columns",
                    "`WHERE` only works with numeric columns",
                    "They are interchangeable aliases",
                ],
                "correct_index": 0,
                "explanation": "Logical SQL execution evaluates `WHERE` before `GROUP BY`, and `HAVING` after aggregate groups are formed.",
                "difficulty": "Easy",
            },
            {
                "prompt": "Which window function assigns consecutive ranks without gaps when ties occur (e.g., 1, 1, 2)?",
                "options": ["ROW_NUMBER()", "RANK()", "DENSE_RANK()", "NTILE(4)"],
                "correct_index": 2,
                "explanation": "`DENSE_RANK()` gives tied rows the same rank and increments by 1 for the next distinct value (1, 1, 2), whereas `RANK()` skips to 3.",
                "difficulty": "Medium",
            },
            {
                "prompt": "What happens if you place a filter on the right-hand table (`AND o.status = 'paid'`) in the `WHERE` clause of a `LEFT JOIN` instead of the `ON` clause?",
                "options": [
                    "It keeps unmatched left-table rows with NULLs",
                    "It silently turns the `LEFT JOIN` into an `INNER JOIN` behavior by filtering out NULL rows",
                    "It raises a syntax error in PostgreSQL",
                    "It duplicates left-table rows",
                ],
                "correct_index": 1,
                "explanation": "Unmatched left rows have `o.status IS NULL`, so `WHERE o.status = 'paid'` drops them. Put right-table conditions in `ON` to preserve left rows.",
                "difficulty": "Hard",
            },
            {
                "prompt": "Which aggregate ignores `NULL` values when counting non-null entries in column `email`?",
                "options": ["COUNT(*)", "COUNT(email)", "COUNT(1)", "SUM(email)"],
                "correct_index": 1,
                "explanation": "`COUNT(*)` counts all rows including NULLs, whereas `COUNT(column)` counts only rows where `column IS NOT NULL`.",
                "difficulty": "Easy",
            },
            {
                "prompt": "Why are Common Table Expressions (CTEs, `WITH ... AS (...)`) favored in analytics SQL?",
                "options": [
                    "They break complex multi-step logic into readable, modular named blocks",
                    "They automatically add primary keys to temporary tables",
                    "They bypass database permissions",
                    "They replace the need for `SELECT`",
                ],
                "correct_index": 0,
                "explanation": "CTEs improve maintainability and step-by-step clarity when chaining aggregations and window functions.",
                "difficulty": "Easy",
            },
            {
                "prompt": "What is the difference between `UNION` and `UNION ALL`?",
                "options": [
                    "`UNION` removes duplicate rows (requiring a sort/hash); `UNION ALL` preserves all rows",
                    "`UNION ALL` joins columns horizontally",
                    "`UNION` requires different column counts",
                    "`UNION ALL` removes NULL values automatically",
                ],
                "correct_index": 0,
                "explanation": "`UNION ALL` avoids deduplication overhead and preserves every row when duplicates are expected or impossible.",
                "difficulty": "Medium",
            },
            {
                "prompt": "How do you safely handle `NULL` values when replacing missing discounts with `0` in SQL?",
                "options": ["discount = 0", "COALESCE(discount, 0)", "IFNULL_ZERO(discount)", "NULLIF(discount, 0)"],
                "correct_index": 1,
                "explanation": "`COALESCE(expr, fallback)` is standard ANSI SQL and returns the first non-null argument.",
                "difficulty": "Easy",
            },
            {
                "prompt": "Which window clause computes a 7-day rolling sum ordered by `order_date`?",
                "options": [
                    "SUM(amount) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)",
                    "SUM(amount) GROUP BY order_date LIMIT 7",
                    "LAG(amount, 7) OVER (ORDER BY order_date)",
                    "AVG(amount) OVER ()",
                ],
                "correct_index": 0,
                "explanation": "A frame specification of `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` sums the current row plus the prior 6 rows.",
                "difficulty": "Hard",
            },
        ],
    },
    {
        "slug": "statistics",
        "name": "Statistics",
        "description": "Check core probability, distributions, hypothesis testing, confidence intervals, and experimental design concepts.",
        "difficulty_level": "Foundational to Intermediate",
        "questions": [
            {
                "prompt": "What does a p-value of 0.03 represent in a hypothesis test?",
                "options": [
                    "There is a 3% probability that the null hypothesis is true",
                    "Assuming the null hypothesis is true, there is a 3% probability of observing a test statistic at least as extreme as the sample result",
                    "The alternative hypothesis has 97% practical business impact",
                    "97% of individual users improved",
                ],
                "correct_index": 1,
                "explanation": "A p-value is P(data as extreme or more extreme | H0 true); it is not the probability that H0 itself is true.",
                "difficulty": "Medium",
            },
            {
                "prompt": "Why does running 20 independent A/B tests at alpha = 0.05 inflate false positives?",
                "options": [
                    "Because each test has a 5% Type I error chance, the family-wise chance of at least one false positive rises to ~64%",
                    "Because sample sizes shrink automatically",
                    "Because variance becomes negative",
                    "It does not affect false positive rates",
                ],
                "correct_index": 0,
                "explanation": "Multiple testing increases the probability of spurious significant results (`1 - 0.95^20 ≈ 0.64`) unless corrected (e.g., Bonferroni/FDR).",
                "difficulty": "Hard",
            },
            {
                "prompt": "According to the Central Limit Theorem, as sample size `n` grows sufficiently large, the sampling distribution of the sample mean approaches:",
                "options": [
                    "A uniform distribution",
                    "A normal distribution regardless of the population's original shape (given finite variance)",
                    "A Poisson distribution",
                    "An exponential distribution",
                ],
                "correct_index": 1,
                "explanation": "The CLT underpins normal-based confidence intervals and z/t tests for sample means when `n` is large.",
                "difficulty": "Easy",
            },
            {
                "prompt": "What is statistical power (1 - beta) in experiment design?",
                "options": [
                    "The probability of correctly rejecting the null hypothesis when a true effect of specified size exists",
                    "The probability of accepting a false positive",
                    "The ratio of mean to standard deviation",
                    "The width of a 99% confidence interval",
                ],
                "correct_index": 0,
                "explanation": "High power (commonly targeted at 80%+) reduces the risk of missing a real effect (Type II error).",
                "difficulty": "Medium",
            },
            {
                "prompt": "Which statement about correlation (`r = 0.85`) and causation is accurate?",
                "options": [
                    "Correlation above 0.8 proves causation",
                    "High correlation indicates linear association, which could still be driven by a confounding variable or reverse causality",
                    "Correlation only measures categorical variables",
                    "Negative correlation means zero relationship",
                ],
                "correct_index": 1,
                "explanation": "Observational correlation cannot rule out confounders without randomization or causal identification strategies.",
                "difficulty": "Easy",
            },
            {
                "prompt": "If you increase sample size by 4x while keeping standard deviation constant, how does the standard error of the mean change?",
                "options": ["It doubles", "It is cut in half (1/sqrt(4))", "It drops by 4x", "It stays unchanged"],
                "correct_index": 1,
                "explanation": "Standard error is `sigma / sqrt(n)`, so quadrupling `n` halves the standard error.",
                "difficulty": "Medium",
            },
            {
                "prompt": "What is Simpson's Paradox?",
                "options": [
                    "A trend that appears in aggregated data reverses or disappears when data is split into subgroups",
                    "When mean equals median in a normal curve",
                    "Overfitting a linear regression with two features",
                    "Sampling without replacement from a finite set",
                ],
                "correct_index": 0,
                "explanation": "Confounding group sizes can reverse overall ratios relative to subgroup rates—making stratified analysis essential.",
                "difficulty": "Medium",
            },
            {
                "prompt": "Which test is most appropriate for comparing conversion proportions between Control (A) and Variant (B) with binary outcomes?",
                "options": [
                    "Two-proportion z-test (or chi-square test of independence)",
                    "Linear regression slope test",
                    "Kruskal-Wallis paired rank test",
                    "Shapiro-Wilk normality test",
                ],
                "correct_index": 0,
                "explanation": "Binary conversion counts across two independent groups are naturally evaluated with a two-proportion z-test or 2x2 chi-square test.",
                "difficulty": "Medium",
            },
        ],
    },
    {
        "slug": "machine-learning",
        "name": "Machine Learning",
        "description": "Evaluate supervised/unsupervised modeling, validation hygiene, metrics, and scikit-learn best practices.",
        "difficulty_level": "Intermediate",
        "questions": [
            {
                "prompt": "Why must scalers (`StandardScaler`) and imputers be fit ONLY on the training fold inside cross-validation?",
                "options": [
                    "Fitting on the entire dataset leaks validation distribution statistics into training, yielding overly optimistic evaluation scores",
                    "scikit-learn raises a MemoryError otherwise",
                    "Test sets do not contain numeric features",
                    "Scaling only works on integer columns",
                ],
                "correct_index": 0,
                "explanation": "Using a `scikit-learn` `Pipeline` prevents data leakage by fitting transformers strictly on each training split.",
                "difficulty": "Medium",
            },
            {
                "prompt": "For a fraud detection dataset where only 0.5% of transactions are fraudulent, why is plain accuracy misleading?",
                "options": [
                    "A trivial model predicting 'not fraud' for every row achieves 99.5% accuracy while catching 0% of fraud",
                    "Accuracy cannot be computed for binary targets",
                    "Accuracy requires balanced feature variances",
                    "Fraud models must always use unsupervised clustering",
                ],
                "correct_index": 0,
                "explanation": "On heavily imbalanced classes, Precision-Recall (PR-AUC), F1, recall at fixed precision, or cost-weighted metrics are far more informative.",
                "difficulty": "Easy",
            },
            {
                "prompt": "What is the primary effect of increasing L1 (Lasso) regularization strength in linear models?",
                "options": [
                    "It drives less informative feature coefficients exactly to zero, performing implicit feature selection",
                    "It increases model variance and overfitting",
                    "It converts linear regression into k-nearest neighbors",
                    "It duplicates collinear features",
                ],
                "correct_index": 0,
                "explanation": "L1 penalty constrains the sum of absolute weights, producing sparse solutions.",
                "difficulty": "Medium",
            },
            {
                "prompt": "In a model showing 99% training accuracy and 68% validation accuracy, what is happening and what helps?",
                "options": [
                    "Underfitting; remove regularization and add more polynomial features",
                    "Overfitting (high variance); gather more data, simplify the model, or increase regularization",
                    "Perfect generalization; deploy immediately",
                    "Class label encoding error only",
                ],
                "correct_index": 1,
                "explanation": "A large train-validation gap signals overfitting. Regularization, simpler models, pruning, or more training examples reduce variance.",
                "difficulty": "Easy",
            },
            {
                "prompt": "How does Random Forest reduce variance compared to a single deep Decision Tree?",
                "options": [
                    "It averages predictions across many trees trained on bootstrap samples with random feature subsets at each split",
                    "It forces all trees to share identical splits",
                    "It uses gradient ascent on residuals",
                    "It removes all categorical variables",
                ],
                "correct_index": 0,
                "explanation": "Bagging plus feature subsampling decorrelates trees, substantially lowering prediction variance.",
                "difficulty": "Medium",
            },
            {
                "prompt": "When evaluating a time-series forecasting model, why is random K-fold cross-validation inappropriate?",
                "options": [
                    "Random folds allow future observations to leak into predicting earlier timestamps",
                    "Time-series targets cannot be numeric",
                    "K-fold only supports classification",
                    "Random folds double the dataset size",
                ],
                "correct_index": 0,
                "explanation": "Temporal ordering must be respected using walk-forward / `TimeSeriesSplit` validation.",
                "difficulty": "Medium",
            },
            {
                "prompt": "What does TF-IDF (`TfidfVectorizer`) capture when comparing text documents?",
                "options": [
                    "Term frequency weighted down by how common the term is across the corpus, highlighting distinctive terms",
                    "Exact word order syntax trees",
                    "Audio pronunciation similarity",
                    "Database foreign key integrity",
                ],
                "correct_index": 0,
                "explanation": "TF-IDF elevates terms frequent in a document but rare across other documents, enabling interpretable cosine similarity.",
                "difficulty": "Easy",
            },
            {
                "prompt": "Before applying K-Means clustering on features with vastly different scales (e.g. age 18-65 vs income 30k-200k), what should you do?",
                "options": [
                    "Standardize or normalize features so Euclidean distances are not dominated by the largest-scale column",
                    "Multiply age by 1,000",
                    "Remove all numeric columns",
                    "Set k equal to the number of rows",
                ],
                "correct_index": 0,
                "explanation": "K-Means relies on Euclidean distance; unscaled features skew cluster centroids toward high-magnitude variables.",
                "difficulty": "Medium",
            },
        ],
    },
]


def seed_all(db: Session) -> None:
    """Idempotently populate reference taxonomy, roles, assessments, sample market data, and demo account."""
    # 1. Skill Taxonomy
    taxonomy_file = settings.data_dir / "skill_taxonomy.json"
    if taxonomy_file.exists():
        with taxonomy_file.open("r", encoding="utf-8") as f:
            taxonomy_items = json.load(f)
        for item in taxonomy_items:
            exists = (
                db.query(SkillTaxonomy)
                .filter(SkillTaxonomy.canonical_name == item["canonical_name"])
                .first()
            )
            if not exists:
                db.add(
                    SkillTaxonomy(
                        canonical_name=item["canonical_name"],
                        category=item["category"],
                        aliases=item.get("aliases", []),
                        description=item.get("description", ""),
                        difficulty_weight=float(item.get("difficulty_weight", 1.0)),
                    )
                )
        db.flush()

    # 2. Career Roles
    for role in CAREER_ROLES_SEED:
        exists = db.query(CareerRole).filter(CareerRole.slug == role["slug"]).first()
        if not exists:
            db.add(CareerRole(**role))
    db.flush()

    # 3. Assessment Categories & Quiz Questions
    for cat_data in ASSESSMENTS_SEED:
        cat = db.query(AssessmentCategory).filter(AssessmentCategory.slug == cat_data["slug"]).first()
        if not cat:
            cat = AssessmentCategory(
                slug=cat_data["slug"],
                name=cat_data["name"],
                description=cat_data["description"],
                difficulty_level=cat_data["difficulty_level"],
            )
            db.add(cat)
            db.flush()

        if len(cat.questions) == 0:
            for q in cat_data["questions"]:
                db.add(
                    QuizQuestion(
                        category_id=cat.id,
                        prompt=q["prompt"],
                        options=q["options"],
                        correct_index=q["correct_index"],
                        explanation=q["explanation"],
                        difficulty=q["difficulty"],
                    )
                )
    db.flush()

    # 4. Labelled Sample Market Intelligence Data
    market_csv = settings.data_dir / "sample_market_data.csv"
    if market_csv.exists() and db.query(MarketInsightSnapshot).count() == 0:
        with market_csv.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                db.add(
                    MarketInsightSnapshot(
                        role_title=row["role_title"],
                        skill_name=row["skill_name"],
                        demand_index=int(row["demand_index"]),
                        trend_pct=float(row["trend_pct"]),
                        salary_min_usd=int(row["salary_min_usd"]),
                        salary_max_usd=int(row["salary_max_usd"]),
                        region=row["region"],
                        source_label=row["source_label"],
                        dataset_date=row["dataset_date"],
                        limitations_note=row["limitations_note"],
                        is_sample_data=True,
                    )
                )
        db.flush()

    # 5. Demo User Account (clearly marked is_demo=True, separate from real user accounts)
    demo_email = "demo@careeriq.local"
    demo_user = db.query(User).filter(User.email == demo_email).first()
    if not demo_user:
        demo_user = User(
            email=demo_email,
            full_name="Jordan Patel (Demo)",
            password_hash=hash_password("DemoCareerIQ2026!"),
            is_active=True,
            is_demo=True,
            subscription_tier="free",
        )
        db.add(demo_user)
        db.flush()

        profile = UserProfile(
            user_id=demo_user.id,
            headline="Final-Year CS Student targeting Data Analyst & Analytics roles",
            education_level="B.S. in Computer Science",
            institution="State University",
            graduation_year=2026,
            years_of_experience=0.5,
            current_role="Data Analytics Intern",
            target_role="Data Analyst",
            interests=["Product Analytics", "Data Visualization", "SQL Modeling"],
            self_reported_skills=["Python", "SQL", "Pandas", "Tableau", "Excel"],
            career_goals="Transition from internship experience into a full-time Data Analyst role focusing on retention and KPI analytics.",
            location="Austin, TX",
        )
        db.add(profile)
        db.flush()

        sample_resume_path: Path = settings.data_dir / "sample_resumes" / "sample_data_analyst_resume.txt"
        sample_text = (
            sample_resume_path.read_text(encoding="utf-8")
            if sample_resume_path.exists()
            else "JORDAN PATEL\nSUMMARY\nCS graduate skilled in Python, SQL, Pandas, Excel, Tableau, Statistics.\nEDUCATION\nB.S. Computer Science\nEXPERIENCE\nData Analytics Intern built SQL queries and KPI dashboards.\nPROJECTS\nCustomer churn analysis with scikit-learn.\nSKILLS\nPython, SQL, Pandas, NumPy, Excel, Tableau, Statistics, Git"
        )
        analysis, extracted_skills = analyze_resume_text(sample_text, db=db, target_role="Data Analyst")
        demo_resume = Resume(
            user_id=demo_user.id,
            original_filename="Jordan_Patel_Sample_Resume.pdf",
            stored_filename="demo_sample_placeholder.txt",
            file_type="pdf",
            file_size_bytes=len(sample_text.encode("utf-8")),
            extracted_text=sample_text,
            word_count=analysis["word_count"],
            completeness_score=analysis["completeness_score"],
            detected_sections=analysis["detected_sections"],
            missing_sections=analysis["missing_sections"],
            keyword_suggestions=analysis["keyword_suggestions"],
            quality_feedback=analysis["quality_feedback"],
        )
        db.add(demo_resume)
        db.flush()

        skill_dicts = []
        for sk in extracted_skills:
            db.add(
                ResumeSkill(
                    resume_id=demo_resume.id,
                    skill_name=sk.skill_name,
                    category=sk.category,
                    confidence=sk.confidence,
                    mention_count=sk.mention_count,
                    matched_alias=sk.matched_alias,
                )
            )
            skill_dicts.append(
                {
                    "skill_name": sk.skill_name,
                    "category": sk.category,
                    "confidence": sk.confidence,
                    "mention_count": sk.mention_count,
                }
            )
        db.flush()

        # Sample Job Match
        jd_text = (
            "We are hiring an Entry-Level Data Analyst to partner with Product and Finance teams. "
            "Required skills: strong SQL (joins, CTEs, window functions), Python and Pandas for data cleaning, "
            "Power BI or Tableau for executive dashboards, Statistics and A/B testing fundamentals, and clear "
            "stakeholder communication."
        )
        match_result = analyze_job_match(sample_text, skill_dicts, jd_text, db=db)
        demo_jd = JobDescription(
            user_id=demo_user.id,
            title="Junior Data Analyst (Sample Posting)",
            company="BrightMetric Analytics (Sample)",
            raw_text=jd_text,
            extracted_skills=match_result["jd_extracted_skills"],
        )
        db.add(demo_jd)
        db.flush()

        db.add(
            JobMatch(
                user_id=demo_user.id,
                resume_id=demo_resume.id,
                job_description_id=demo_jd.id,
                overall_score=match_result["overall_score"],
                skill_coverage_score=match_result["skill_coverage_score"],
                tfidf_similarity_score=match_result["tfidf_similarity_score"],
                matched_skills=match_result["matched_skills"],
                missing_skills=match_result["missing_skills"],
                relevant_experience=match_result["relevant_experience"],
                suggestions=match_result["suggestions"],
                methodology_note=match_result["methodology_note"],
            )
        )

        # Sample Learning Roadmap
        role = db.query(CareerRole).filter(CareerRole.slug == "data-analyst").first()
        if role:
            gap = compute_skill_gap(
                role_slug=role.slug,
                role_title=role.title,
                role_core_skills=role.core_skills,
                resume_skills=skill_dicts,
                profile_skills=profile.self_reported_skills,
                db=db,
            )
            rm_data = generate_personalized_roadmap("Data Analyst", gap["skills"], weekly_hours=8)
            roadmap = LearningRoadmap(
                user_id=demo_user.id,
                target_role=rm_data["target_role"],
                title=rm_data["title"],
                summary=rm_data["summary"],
                total_weeks=rm_data["total_weeks"],
                total_estimated_hours=rm_data["total_estimated_hours"],
            )
            db.add(roadmap)
            db.flush()
            for idx, task in enumerate(rm_data["tasks"]):
                db.add(
                    RoadmapTask(
                        roadmap_id=roadmap.id,
                        order_index=task["order_index"],
                        week_number=task["week_number"],
                        skill_name=task["skill_name"],
                        priority=task["priority"],
                        title=task["title"],
                        description=task["description"],
                        estimated_hours=task["estimated_hours"],
                        practice_task=task["practice_task"],
                        project_idea=task["project_idea"],
                        is_completed=(idx == 0),
                    )
                )

        # Sample Assessment Attempt
        sql_cat = db.query(AssessmentCategory).filter(AssessmentCategory.slug == "sql").first()
        if sql_cat and sql_cat.questions:
            total_q = len(sql_cat.questions)
            correct_q = total_q - 1
            db.add(
                AssessmentAttempt(
                    user_id=demo_user.id,
                    category_id=sql_cat.id,
                    score_pct=round((correct_q / total_q) * 100.0, 1),
                    correct_count=correct_q,
                    total_questions=total_q,
                    answers_detail=[],
                )
            )
        db.commit()
        sync_user_progress(db, demo_user.id)
    else:
        db.commit()

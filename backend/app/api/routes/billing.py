from fastapi import APIRouter

router = APIRouter(prefix="/api/plans", tags=["Plans & Monetization Readiness"])


@router.get("")
def list_plans():
    """Expose transparent plan architecture without fake payment processing."""
    return {
        "billing_enabled": False,
        "ads_enabled": False,
        "note": "All core CareerIQ features are free during the initial release. No payment processing or ads are active.",
        "tiers": [
            {
                "id": "free",
                "name": "CareerIQ Core",
                "price_label": "$0 / Free",
                "status": "Active",
                "features": [
                    "PDF & DOCX Resume Analyzer",
                    "Transparent Job Match & TF-IDF Estimator",
                    "Skill Gap Analysis & Personalized Roadmaps",
                    "Career Path Explorer & Practice Assessments",
                    "Sample Job Market Intelligence Dashboard",
                ],
            },
            {
                "id": "pro_future",
                "name": "CareerIQ Pro (Planned)",
                "price_label": "Future Release",
                "status": "Roadmap",
                "features": [
                    "Multi-job side-by-side comparison exports (PDF/CSV)",
                    "Historical market trend snapshots when live feeds are connected",
                    "Cohort & university career center analytics",
                ],
            },
        ],
    }

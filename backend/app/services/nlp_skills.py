import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from sqlalchemy.orm import Session

from app.core.config import get_settings

settings = get_settings()

# Optional spaCy enrichment if installed and language model is present
try:
    import spacy  # type: ignore

    try:
        _SPACY_NLP = spacy.load("en_core_web_sm")
    except Exception:
        _SPACY_NLP = None
except Exception:
    _SPACY_NLP = None


@dataclass
class ExtractedSkillMatch:
    skill_name: str
    category: str
    confidence: float
    mention_count: int
    matched_alias: str


@lru_cache
def load_fallback_taxonomy() -> List[dict]:
    taxonomy_path: Path = settings.data_dir / "skill_taxonomy.json"
    if taxonomy_path.exists():
        with taxonomy_path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return []


def get_taxonomy_entries(db: Optional[Session] = None) -> List[dict]:
    if db is not None:
        from app.models.models import SkillTaxonomy

        rows = db.query(SkillTaxonomy).all()
        if rows:
            return [
                {
                    "canonical_name": r.canonical_name,
                    "category": r.category,
                    "aliases": r.aliases or [],
                    "description": r.description,
                    "difficulty_weight": r.difficulty_weight,
                }
                for r in rows
            ]
    return load_fallback_taxonomy()


def _compile_term_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term.strip().lower())
    # Allow flexible whitespace for multi-word aliases
    escaped = escaped.replace(r"\ ", r"\s+")
    return re.compile(rf"(?<![a-z0-9_]){escaped}(?![a-z0-9_])", re.IGNORECASE)


def _extract_spacy_lemmas(text: str) -> str:
    if _SPACY_NLP is None or not text:
        return ""
    doc = _SPACY_NLP(text[:25000])
    return " ".join(token.lemma_.lower() for token in doc if not token.is_space)


def extract_skills_from_text(
    text: str,
    db: Optional[Session] = None,
    taxonomy_override: Optional[Sequence[dict]] = None,
) -> List[ExtractedSkillMatch]:
    """Extract and normalize skills from text using taxonomy aliases and boundary matching."""
    if not text or not text.strip():
        return []

    taxonomy = list(taxonomy_override) if taxonomy_override is not None else get_taxonomy_entries(db)
    lowered = text.lower()
    lemmatized = _extract_spacy_lemmas(text)

    matches: List[ExtractedSkillMatch] = []
    for entry in taxonomy:
        canonical = entry["canonical_name"]
        category = entry["category"]
        aliases = entry.get("aliases", [])
        candidates = [canonical] + [a for a in aliases if a.lower() != canonical.lower()]

        total_mentions = 0
        best_alias = ""
        is_exact_canonical = False

        for idx, term in enumerate(candidates):
            if not term or len(term.strip()) < 2:
                continue
            pattern = _compile_term_pattern(term)
            found = pattern.findall(lowered)
            if not found and lemmatized:
                found = pattern.findall(lemmatized)
            if found:
                total_mentions += len(found)
                if not best_alias:
                    best_alias = term
                if idx == 0:
                    is_exact_canonical = True

        if total_mentions > 0:
            # Confidence reflects canonical vs alias match and repeated evidence
            base_conf = 0.88 if is_exact_canonical else 0.78
            freq_bonus = min(0.11, (total_mentions - 1) * 0.03)
            confidence = round(min(0.99, base_conf + freq_bonus), 2)
            matches.append(
                ExtractedSkillMatch(
                    skill_name=canonical,
                    category=category,
                    confidence=confidence,
                    mention_count=total_mentions,
                    matched_alias=best_alias,
                )
            )

    matches.sort(key=lambda m: (-m.confidence, -m.mention_count, m.skill_name))
    return matches


def normalize_skill_name(raw_skill: str, db: Optional[Session] = None) -> str:
    """Normalize a single user-entered or parsed skill name against the taxonomy."""
    cleaned = raw_skill.strip()
    if not cleaned:
        return ""
    lowered = cleaned.lower()
    for entry in get_taxonomy_entries(db):
        if entry["canonical_name"].lower() == lowered:
            return entry["canonical_name"]
        for alias in entry.get("aliases", []):
            if alias.lower() == lowered:
                return entry["canonical_name"]
    return cleaned


def build_alias_lookup(db: Optional[Session] = None) -> Dict[str, str]:
    lookup: Dict[str, str] = {}
    for entry in get_taxonomy_entries(db):
        canonical = entry["canonical_name"]
        lookup[canonical.lower()] = canonical
        for alias in entry.get("aliases", []):
            lookup[alias.lower()] = canonical
    return lookup

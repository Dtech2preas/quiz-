"""Auto-discovery catalog registry for D-TECH parametric question generators.

Walks ``generators/grade<N>/<subject>/generate_*.py`` at startup so adding new
grades, subjects, or topic generators requires dropping files in place with zero
registry code edits (unless a single script emits multiple distinct topic outputs).
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Tuple


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GENERATORS_DIR = os.path.join(BASE_DIR, "generators")

SUBJECT_LABELS: Dict[str, str] = {
    "mathematics": "Mathematics",
    "physical_sciences": "Physical Sciences",
    "life_sciences": "Life Sciences",
    "mathematical_literacy": "Mathematical Literacy",
    "agricultural_sciences": "Agricultural Sciences",
    "accounting": "Accounting",
    "technical_mathematics": "Technical Mathematics",
    "technical_sciences": "Technical Sciences",
    "natural_sciences": "Natural Sciences",
    "natural_sciences_and_technology": "Natural Sciences and Technology",
}

# Ordered longest-first so prefixes strip cleanly without leaving fragments.
_TOPIC_PREFIXES: Tuple[str, ...] = (
    "physci11_",
    "physci12_",
    "physci10_",
    "physci_",
    "lifesci11_",
    "lifesci12_",
    "lifesci10_",
    "lifesci_",
    "mathlit11_",
    "mathlit12_",
    "mathlit10_",
    "mathlit_",
    "agrisci11_",
    "agrisci12_",
    "agrisci10_",
    "agrisci_",
    "techmath_",
    "techsci_",
    "math11_",
    "math12_",
    "math10_",
    "math_",
    "acc10_",
    "acc_",
)

_LABEL_LOWER_WORDS = {"and", "or", "of", "in", "the", "to", "on", "with", "vs"}

# Single scripts that emit multiple topic JSONs simultaneously.
MULTI_OUTPUT_SCRIPTS: Dict[Tuple[str, str, str], List[Dict[str, object]]] = {
    ("12", "life_sciences", "generate_meiosis.py"): [
        {
            "id": "meiosis_p1",
            "label": "Meiosis (Paper 1)",
            "paper": 1,
            "target_output": "paper1_life_meiosis.json",
        },
        {
            "id": "meiosis_p2",
            "label": "Meiosis (Paper 2)",
            "paper": 2,
            "target_output": "paper2_life_meiosis.json",
        },
    ]
}

_PAPER_RE = re.compile(r"paper(\d+)_[a-zA-Z0-9_]+\.json")


@dataclass(frozen=True)
class TopicSpec:
    grade: str
    subject: str
    subject_label: str
    id: str
    label: str
    paper: Optional[int]
    script_path: str
    target_output: Optional[str] = None

    def to_public_dict(self) -> Dict[str, object]:
        return {
            "id": self.id,
            "label": self.label,
            "paper": self.paper,
            "type": "parametric",
        }


def normalize_grade(raw_grade: Optional[str]) -> Optional[str]:
    if raw_grade is None:
        return None
    g = str(raw_grade).strip().lower()
    if g.startswith("grade"):
        g = g[5:]
    return g or None


def normalize_subject(raw_subject: Optional[str]) -> Optional[str]:
    if raw_subject is None:
        return None
    s = str(raw_subject).strip().lower().replace("-", "_").replace(" ", "_")
    return s or None


def _derive_topic_slug(filename: str) -> str:
    stem = os.path.splitext(filename)[0]
    if stem.startswith("generate_"):
        stem = stem[len("generate_") :]
    for prefix in _TOPIC_PREFIXES:
        if stem.startswith(prefix):
            stem = stem[len(prefix) :]
            break
    return stem


def _format_label(slug: str) -> str:
    acronyms = {
        "dna": "DNA",
        "atp": "ATP",
        "p1": "(Paper 1)",
        "p2": "(Paper 2)",
        "vs": "vs",
    }
    parts = [p for p in slug.split("_") if p]
    words: List[str] = []
    for i, part in enumerate(parts):
        low = part.lower()
        if low in acronyms:
            words.append(acronyms[low])
        elif i > 0 and low in _LABEL_LOWER_WORDS:
            words.append(low)
        else:
            words.append(part.capitalize())
    return " ".join(words)


def _infer_paper(script_path: str) -> Optional[int]:
    try:
        with open(script_path, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read()
        matches = _PAPER_RE.findall(txt)
        if matches:
            return int(matches[0])
    except OSError:
        pass
    return None


@lru_cache(maxsize=1)
def _load_registry() -> Dict[str, Dict[str, Dict[str, TopicSpec]]]:
    """Return nested map: grade -> subject -> topic_id -> TopicSpec."""
    registry: Dict[str, Dict[str, Dict[str, TopicSpec]]] = {}
    if not os.path.isdir(GENERATORS_DIR):
        return registry

    grade_dirs = sorted(
        d
        for d in os.listdir(GENERATORS_DIR)
        if d.startswith("grade") and os.path.isdir(os.path.join(GENERATORS_DIR, d))
    )

    for g_dir in grade_dirs:
        grade = normalize_grade(g_dir)
        if not grade:
            continue
        g_path = os.path.join(GENERATORS_DIR, g_dir)
        subj_dirs = sorted(
            d for d in os.listdir(g_path) if os.path.isdir(os.path.join(g_path, d))
        )
        for s_dir in subj_dirs:
            subject = normalize_subject(s_dir)
            if not subject:
                continue
            subject_label = SUBJECT_LABELS.get(subject, _format_label(subject))
            s_path = os.path.join(g_path, s_dir)
            scripts = sorted(
                fn
                for fn in os.listdir(s_path)
                if fn.startswith("generate_") and fn.endswith(".py")
            )
            for fn in scripts:
                script_path = os.path.join(s_path, fn)
                multi = MULTI_OUTPUT_SCRIPTS.get((grade, subject, fn))
                if multi:
                    for entry in multi:
                        spec = TopicSpec(
                            grade=grade,
                            subject=subject,
                            subject_label=subject_label,
                            id=str(entry["id"]),
                            label=str(entry["label"]),
                            paper=entry.get("paper"),  # type: ignore[arg-type]
                            script_path=script_path,
                            target_output=str(entry["target_output"]),
                        )
                        registry.setdefault(grade, {}).setdefault(subject, {})[
                            spec.id
                        ] = spec
                else:
                    slug = _derive_topic_slug(fn)
                    paper = _infer_paper(script_path)
                    spec = TopicSpec(
                        grade=grade,
                        subject=subject,
                        subject_label=subject_label,
                        id=slug,
                        label=_format_label(slug),
                        paper=paper,
                        script_path=script_path,
                        target_output=None,
                    )
                    registry.setdefault(grade, {}).setdefault(subject, {})[
                        spec.id
                    ] = spec

    return registry


# Grades / (grade, subject) pairs hidden from public endpoints while still accessible
# inside the Admin In-Dev Curriculum Lab (via internal X-Dtech-Indev: 1 header).
INDEV_GRADES = frozenset()
INDEV_GRADE_SUBJECTS = frozenset({
    ("10", "accounting"),
    ("10", "agricultural_sciences"),
    ("10", "life_sciences"),
    ("10", "mathematical_literacy"),
    ("10", "physical_sciences"),
})


def is_indev(grade: Optional[str], subject: Optional[str] = None) -> bool:
    """Return True if the requested grade (or grade+subject) is staged as in-dev."""
    g = normalize_grade(grade)
    if not g:
        return False
    if g in INDEV_GRADES:
        return True
    if subject is not None:
        s = normalize_subject(subject)
        if s and (g, s) in INDEV_GRADE_SUBJECTS:
            return True
    return False


def get_grades(include_indev: bool = False) -> List[str]:
    reg = _load_registry()
    grades = [g for g in reg.keys() if include_indev or not is_indev(g)]
    return sorted(grades, key=lambda g: (int(g) if g.isdigit() else 999, g))


def get_subjects(grade: str, include_indev: bool = False) -> List[str]:
    g = normalize_grade(grade)
    reg = _load_registry()
    if not g or g not in reg or (not include_indev and is_indev(g)):
        return []
    return sorted(s for s in reg[g].keys() if include_indev or not is_indev(g, s))


def get_topics(grade: str, subject: str, include_indev: bool = False) -> List[TopicSpec]:
    g = normalize_grade(grade)
    s = normalize_subject(subject)
    reg = _load_registry()
    if not g or not s or g not in reg or s not in reg[g]:
        return []
    if not include_indev and is_indev(g, s):
        return []
    return list(reg[g][s].values())


def resolve_topics(
    grade: str,
    subject: str,
    topic: Optional[str] = "all",
    include_indev: bool = False,
) -> Tuple[List[TopicSpec], Optional[str]]:
    """Resolve requested grade, subject, and topic selector ('all', single, or CSV).

    Returns ``(specs, error_message)``.
    """
    g = normalize_grade(grade)
    s = normalize_subject(subject)
    reg = _load_registry()

    if not g or g not in reg or (not include_indev and is_indev(g)):
        return (
            [],
            f"Unsupported grade '{grade}'. Available grades: {get_grades(include_indev=include_indev)}",
        )
    if not s or s not in reg[g] or (not include_indev and is_indev(g, s)):
        return (
            [],
            f"Unsupported subject '{subject}' for grade {g}. "
            f"Available subjects: {get_subjects(g, include_indev=include_indev)}",
        )

    topic_map = reg[g][s]
    raw_topic = (topic or "all").strip().lower()
    if not raw_topic or raw_topic == "all":
        return list(topic_map.values()), None

    requested = [t.strip() for t in raw_topic.split(",") if t.strip()]
    resolved: List[TopicSpec] = []
    missing: List[str] = []
    for item in requested:
        spec = topic_map.get(item)
        if spec is None:
            missing.append(item)
        elif spec not in resolved:
            resolved.append(spec)

    if missing:
        return (
            [],
            f"Unknown topic(s) {missing} for grade {g} {s}. "
            f"Available topics: {sorted(topic_map.keys())}",
        )
    return resolved, None


def get_catalog(
    grade: Optional[str] = None,
    subject: Optional[str] = None,
    include_indev: bool = False,
) -> Dict[str, object]:
    """Return structured JSON-serializable catalog, optionally filtered."""
    reg = _load_registry()
    g_filter = normalize_grade(grade)
    s_filter = normalize_subject(subject)

    grades_out: Dict[str, object] = {}
    total_topics = 0

    for g in get_grades(include_indev=include_indev):
        if g_filter and g != g_filter:
            continue
        subj_out: Dict[str, object] = {}
        for s in get_subjects(g, include_indev=include_indev):
            if s_filter and s != s_filter:
                continue
            specs = list(reg[g][s].values())
            total_topics += len(specs)
            subj_entry: Dict[str, object] = {
                "label": SUBJECT_LABELS.get(s, _format_label(s)),
                "topic_count": len(specs),
                "topics": [sp.to_public_dict() for sp in specs],
            }
            if include_indev:
                subj_entry["in_dev"] = is_indev(g, s)
            subj_out[s] = subj_entry
        if not subj_out:
            continue
        grade_entry: Dict[str, object] = {
            "label": f"Grade {g}",
            "subject_count": len(subj_out),
            "subjects": subj_out,
        }
        if include_indev:
            grade_entry["in_dev"] = is_indev(g)
        grades_out[g] = grade_entry

    return {
        "total_grades": len(grades_out),
        "total_topics": total_topics,
        "grades": grades_out,
    }

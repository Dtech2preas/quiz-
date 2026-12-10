"""Framework-agnostic HTTP handlers shared by FastAPI (main.py) and dev_server.py."""

from __future__ import annotations

import hmac
import os
from typing import Any, Dict, Optional, Tuple

from engine import DEFAULT_COUNT, generate_questions
from registry import get_catalog
from svg_renderer import is_available as svg_available


API_VERSION = "1.0.0"

FORBIDDEN_ORIGIN_RESPONSE: Tuple[int, Dict[str, Any]] = (
    403,
    {
        "error": "Direct origin access forbidden. Use https://qapi.dtech-services.co.za",
        "error_code": "forbidden_origin_access",
    },
)


def verify_gateway_secret(header_value: Optional[str]) -> bool:
    """Validate X-Gateway-Secret when GATEWAY_SECRET env var is configured."""
    expected = os.environ.get("GATEWAY_SECRET", "").strip()
    if not expected:
        return True
    provided = (header_value or "").strip()
    return hmac.compare_digest(provided, expected)


def _parse_int(val: Any, name: str, default: Optional[int] = None) -> Tuple[Optional[int], Optional[str]]:
    if val is None or val == "":
        return default, None
    try:
        return int(val), None
    except (TypeError, ValueError):
        return None, f"Parameter '{name}' must be an integer (got '{val}')."


def _parse_bool(val: Any, default: bool = False) -> bool:
    if val is None or val == "":
        return default
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ("1", "true", "yes", "y", "on")


def handle_root() -> Tuple[int, Dict[str, Any]]:
    catalog = get_catalog()
    return 200, {
        "service": "D-TECH CAPS Question Generation API",
        "version": API_VERSION,
        "origin_lockdown": bool(os.environ.get("GATEWAY_SECRET", "").strip()),
        "svg_renderer_available": svg_available(),
        "total_grades": catalog["total_grades"],
        "total_topics": catalog["total_topics"],
        "endpoints": {
            "health": "GET /health",
            "catalog": "GET /v1/catalog?grade=12&subject=mathematics",
            "questions_get": "GET /v1/questions?grade=12&subject=mathematics&topic=calculus&difficulty=hard&count=20",
            "questions_post": "POST /v1/questions",
        },
    }


def handle_health() -> Tuple[int, Dict[str, Any]]:
    catalog = get_catalog()
    return 200, {
        "status": "ok",
        "version": API_VERSION,
        "svg_renderer": svg_available(),
        "grades": list(catalog["grades"].keys()),
        "total_topics": catalog["total_topics"],
    }


def handle_catalog(
    grade: Optional[str] = None,
    subject: Optional[str] = None,
    include_indev: bool = False,
) -> Tuple[int, Dict[str, Any]]:
    catalog = get_catalog(grade=grade, subject=subject, include_indev=include_indev)
    if grade and catalog["total_grades"] == 0:
        full = get_catalog(include_indev=include_indev)
        return 404, {
            "error": f"Unsupported grade '{grade}'. Available grades: {list(full['grades'].keys())}"
        }
    if subject and catalog["total_topics"] == 0:
        return 404, {
            "error": f"No topics found for grade='{grade or '*'}', subject='{subject}'."
        }
    return 200, catalog


def handle_questions(
    params: Dict[str, Any],
    include_indev: bool = False,
) -> Tuple[int, Dict[str, Any]]:
    grade = params.get("grade")
    subject = params.get("subject")
    if not grade or not subject:
        return 400, {
            "error": "Both 'grade' and 'subject' parameters are required. See GET /v1/catalog for valid values."
        }

    count, err = _parse_int(params.get("count"), "count", default=DEFAULT_COUNT)
    if err or count is None:
        return 400, {"error": err or "Invalid count"}

    seed, err = _parse_int(params.get("seed"), "seed", default=None)
    if err:
        return 400, {"error": err}

    fresh = _parse_bool(params.get("fresh"), default=False)
    topic = params.get("topic") or "all"
    difficulty = params.get("difficulty") or "mixed"
    subtopic = params.get("subtopic") or None
    diagrams = params.get("diagrams") or "none"
    mode = params.get("mode") or "mcq"

    payload, gen_err = generate_questions(
        grade=str(grade),
        subject=str(subject),
        topic=str(topic),
        difficulty=str(difficulty),
        count=count,
        subtopic=str(subtopic) if subtopic else None,
        seed=seed,
        fresh=fresh,
        diagrams=str(diagrams),
        mode=str(mode),
        include_indev=include_indev,
    )
    if gen_err is not None:
        status, msg = gen_err
        return status, {"error": msg}

    assert payload is not None
    return 200, payload

"""In-memory parametric question execution, caching, and response shaping engine."""

from __future__ import annotations

import builtins
import contextlib
import copy
import io
import json
import os
import random
import re
import runpy
import secrets
import sys
import threading
import time
from collections import OrderedDict
from typing import Any, Dict, List, Optional, Tuple

from registry import GENERATORS_DIR, TopicSpec, resolve_topics
from sanitizer import sanitize_pool
from svg_renderer import render_diagrams_batch


MAX_COUNT = 500
DEFAULT_COUNT = 20
DEFAULT_SEED = 2026
_CACHE_MAX_ENTRIES = 128
_MAX_TOPUP_PASSES = 3

DIFFICULTY_ALIASES = {
    "easy": "easy",
    "medium": "medium",
    "middle": "medium",
    "med": "medium",
    "hard": "hard",
    "mixed": "mixed",
    "all": "mixed",
}

_EXEC_LOCK = threading.Lock()
_POOL_CACHE: "OrderedDict[Tuple[str, str, str], List[Dict[str, Any]]]" = OrderedDict()


class _VirtualJsonFile:
    """In-memory stand-in for JSON write file handles so generators never touch disk."""

    def __init__(self, path: str, captured: Dict[str, Any]) -> None:
        self.name = path
        self._captured = captured
        self._buf: List[str] = []
        self._closed = False

    def __enter__(self) -> "_VirtualJsonFile":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        self.close()
        return False

    def write(self, data: str) -> int:
        self._buf.append(data)
        return len(data)

    def writelines(self, lines: Any) -> None:
        for line in lines:
            self._buf.append(line)

    def flush(self) -> None:
        return None

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        basename = os.path.basename(self.name)
        if basename not in self._captured and self._buf:
            raw = "".join(self._buf).strip()
            if raw:
                try:
                    self._captured[basename] = json.loads(raw)
                except json.JSONDecodeError:
                    pass


def _cleanup_generator_helper_modules() -> None:
    """Unload any helper modules loaded from inside ``generators/``."""
    gen_prefix = os.path.abspath(GENERATORS_DIR) + os.sep
    to_remove = []
    for mod_name, mod in list(sys.modules.items()):
        mod_file = getattr(mod, "__file__", None)
        if mod_file and os.path.abspath(mod_file).startswith(gen_prefix):
            to_remove.append(mod_name)
    for mod_name in to_remove:
        sys.modules.pop(mod_name, None)


def _execute_script_once(
    spec: TopicSpec,
    override_seed: Optional[int],
    target_count: Optional[int] = None,
    target_difficulty: Optional[str] = None,
) -> Dict[str, List[Dict[str, Any]]]:
    """Run generator script cleanly in RAM and return captured ``{basename: questions}``."""
    script_dir = os.path.dirname(spec.script_path)
    captured: Dict[str, Any] = {}

    orig_open = builtins.open
    orig_json_dump = json.dump
    orig_makedirs = os.makedirs
    orig_seed = random.seed

    def patched_open(file: Any, mode: str = "r", *args: Any, **kwargs: Any) -> Any:
        is_write = any(ch in mode for ch in ("w", "a", "x", "+"))
        path_str = os.fspath(file) if hasattr(file, "__fspath__") else str(file)
        if is_write and path_str.endswith(".json"):
            return _VirtualJsonFile(path_str, captured)
        return orig_open(file, mode, *args, **kwargs)

    def patched_json_dump(obj: Any, fp: Any, *args: Any, **kwargs: Any) -> None:
        if isinstance(fp, _VirtualJsonFile):
            captured[os.path.basename(fp.name)] = obj
            return None
        return orig_json_dump(obj, fp, *args, **kwargs)

    def patched_makedirs(*args: Any, **kwargs: Any) -> None:
        return None

    with _EXEC_LOCK:
        _cleanup_generator_helper_modules()
        sys.path.insert(0, script_dir)
        builtins.open = patched_open  # type: ignore[assignment]
        json.dump = patched_json_dump  # type: ignore[assignment]
        os.makedirs = patched_makedirs  # type: ignore[assignment]
        prev_target_count = os.environ.get("DTECH_TARGET_COUNT")
        prev_target_diff = os.environ.get("DTECH_TARGET_DIFFICULTY")
        if target_count is not None:
            os.environ["DTECH_TARGET_COUNT"] = str(int(target_count))
            os.environ["DTECH_TARGET_DIFFICULTY"] = str(target_difficulty or "mixed")
        else:
            os.environ.pop("DTECH_TARGET_COUNT", None)
            os.environ.pop("DTECH_TARGET_DIFFICULTY", None)
        if override_seed is not None:
            orig_seed(override_seed)
            random.seed = lambda *a, **k: None  # type: ignore[assignment]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(spec.script_path, run_name="__main__")
        finally:
            if prev_target_count is None:
                os.environ.pop("DTECH_TARGET_COUNT", None)
            else:
                os.environ["DTECH_TARGET_COUNT"] = prev_target_count
            if prev_target_diff is None:
                os.environ.pop("DTECH_TARGET_DIFFICULTY", None)
            else:
                os.environ["DTECH_TARGET_DIFFICULTY"] = prev_target_diff
            random.seed = orig_seed  # type: ignore[assignment]
            os.makedirs = orig_makedirs  # type: ignore[assignment]
            json.dump = orig_json_dump  # type: ignore[assignment]
            builtins.open = orig_open  # type: ignore[assignment]
            try:
                sys.path.remove(script_dir)
            except ValueError:
                pass
            _cleanup_generator_helper_modules()

    out: Dict[str, List[Dict[str, Any]]] = {}
    for k, v in captured.items():
        if isinstance(v, list):
            out[k] = v
        elif isinstance(v, dict) and isinstance(v.get("questions"), list):
            out[k] = v["questions"]
    return out


def _extract_topic_questions(
    spec: TopicSpec, captured: Dict[str, List[Dict[str, Any]]]
) -> List[Dict[str, Any]]:
    if spec.target_output and spec.target_output in captured:
        return captured[spec.target_output]
    if len(captured) == 1:
        return next(iter(captured.values()))
    if captured:
        return next(iter(captured.values()))
    raise RuntimeError(f"Generator '{os.path.basename(spec.script_path)}' emitted no questions")


def _norm_q_key(q: Dict[str, Any]) -> str:
    return re.sub(r"\s+", " ", str(q.get("question", "")).strip()).lower()


def _dedupe_questions(questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    unique: List[Dict[str, Any]] = []
    for q in questions:
        k = _norm_q_key(q)
        if k and k not in seen:
            seen.add(k)
            unique.append(q)
    return unique


def _interleave_questions(
    questions: List[Dict[str, Any]], rng: random.Random
) -> List[Dict[str, Any]]:
    """Round-robin interleave template buckets so identical forms don't repeat back-to-back."""
    if len(questions) <= 2:
        return list(questions)

    buckets: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for q in questions:
        sub = str((q.get("tags") or {}).get("subtopic", ""))
        sig = re.sub(r"\d+(?:\.\d+)?", "#", str(q.get("question", "")))[:60]
        buckets.setdefault((sub, sig), []).append(q)

    bucket_list = list(buckets.values())
    for b in bucket_list:
        rng.shuffle(b)
    rng.shuffle(bucket_list)

    interleaved: List[Dict[str, Any]] = []
    idx = 0
    while len(interleaved) < len(questions):
        added_round = False
        for b in bucket_list:
            if idx < len(b):
                interleaved.append(b[idx])
                added_round = True
        if not added_round:
            break
        idx += 1
    return interleaved


def _run_topic_pool(
    spec: TopicSpec,
    seed: Optional[int],
    target_count: Optional[int] = None,
    target_difficulty: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Run generator with custom seed, safely falling back to native seed if needed."""
    effective_seed = seed if seed is not None else secrets.randbits(31)
    try:
        captured = _execute_script_once(
            spec,
            override_seed=effective_seed,
            target_count=target_count,
            target_difficulty=target_difficulty,
        )
        qs = _extract_topic_questions(spec, captured)
        if qs:
            return _dedupe_questions(sanitize_pool(qs, seed=effective_seed))
    except Exception:
        if seed is None:
            # Retry with generator's built-in seed if tightly bounded assertions failed.
            captured = _execute_script_once(spec, override_seed=None, target_count=None)
            return _dedupe_questions(
                sanitize_pool(_extract_topic_questions(spec, captured), seed=effective_seed)
            )
        raise

    captured = _execute_script_once(spec, override_seed=None, target_count=None)
    return _dedupe_questions(
        sanitize_pool(_extract_topic_questions(spec, captured), seed=effective_seed)
    )


def _get_pool(spec: TopicSpec, seed: Optional[int], fresh: bool) -> Tuple[List[Dict[str, Any]], bool]:
    """Return ``(pool, from_cache)`` for a single topic."""
    cache_key = (spec.grade, spec.subject, spec.id)
    if not fresh and seed is None and cache_key in _POOL_CACHE:
        _POOL_CACHE.move_to_end(cache_key)
        return _POOL_CACHE[cache_key], True

    pool = _run_topic_pool(spec, seed=seed)
    if seed is None:
        _POOL_CACHE[cache_key] = pool
        _POOL_CACHE.move_to_end(cache_key)
        while len(_POOL_CACHE) > _CACHE_MAX_ENTRIES:
            _POOL_CACHE.popitem(last=False)
    return pool, False


def _filter_pool(
    pool: List[Dict[str, Any]],
    difficulty: str,
    subtopic_filter: Optional[str],
) -> List[Dict[str, Any]]:
    out = pool
    if difficulty != "mixed":
        out = [q for q in out if str(q.get("difficulty", "")).lower() == difficulty]
    if subtopic_filter:
        needle = subtopic_filter.strip().lower()
        out = [
            q
            for q in out
            if needle in str((q.get("tags") or {}).get("subtopic", "")).lower()
        ]
    return out


def _sample_single_topic(
    spec: TopicSpec,
    target_count: int,
    difficulty: str,
    subtopic_filter: Optional[str],
    seed: Optional[int],
    fresh: bool,
    rng: random.Random,
) -> Tuple[List[Dict[str, Any]], bool]:
    if (seed is not None or fresh) and subtopic_filter is None:
        lazy_target = min(1000, max(target_count * 2, 40))
        pool = _run_topic_pool(
            spec,
            seed=seed,
            target_count=lazy_target,
            target_difficulty=difficulty,
        )
        from_cache = False
        filtered = _filter_pool(pool, difficulty, subtopic_filter)
        if len(filtered) < target_count:
            pool = _run_topic_pool(spec, seed=seed)
            filtered = _filter_pool(pool, difficulty, subtopic_filter)
    else:
        pool, from_cache = _get_pool(spec, seed=seed, fresh=fresh)
        filtered = _filter_pool(pool, difficulty, subtopic_filter)

    # Top up with extra fresh parametric passes only if requested > 1-run filtered size.
    if len(filtered) < target_count and seed is None and subtopic_filter is None:
        seen_q = {str(q.get("question", "")) for q in filtered}
        for _ in range(_MAX_TOPUP_PASSES - 1):
            extra_pool = _run_topic_pool(spec, seed=secrets.randbits(31))
            extra_filtered = _filter_pool(extra_pool, difficulty, subtopic_filter)
            added = 0
            for q in extra_filtered:
                qt = str(q.get("question", ""))
                if qt not in seen_q:
                    seen_q.add(qt)
                    filtered.append(q)
                    added += 1
            if len(filtered) >= target_count or added == 0:
                break

    if len(filtered) <= target_count:
        return _interleave_questions(filtered, rng), from_cache

    chosen = rng.sample(filtered, target_count)
    return _interleave_questions(chosen, rng), from_cache


def _format_question(
    raw_q: Dict[str, Any], mode: str, diagrams: str
) -> Dict[str, Any]:
    q = copy.deepcopy(raw_q)
    if mode == "exam":
        q.pop("wrong_answers_pool", None)
    if diagrams == "none":
        q.pop("diagram", None)
    return q


def generate_questions(
    grade: str,
    subject: str,
    topic: Optional[str] = "all",
    difficulty: str = "mixed",
    count: int = DEFAULT_COUNT,
    subtopic: Optional[str] = None,
    seed: Optional[int] = None,
    fresh: bool = False,
    diagrams: str = "config",
    mode: str = "mcq",
) -> Tuple[Optional[Dict[str, Any]], Optional[Tuple[int, str]]]:
    """Generate formatted Grade 11/12 CAPS questions.

    Returns ``(payload, None)`` on success or ``(None, (http_status, error_msg))``.
    """
    t0 = time.perf_counter()

    specs, err = resolve_topics(grade, subject, topic)
    if err:
        return None, (404, err)

    diff_key = DIFFICULTY_ALIASES.get(str(difficulty or "mixed").strip().lower())
    if not diff_key:
        return (
            None,
            (
                400,
                f"Invalid difficulty '{difficulty}'. Use easy, medium (or middle), hard, or mixed.",
            ),
        )

    diagrams_mode = str(diagrams or "config").strip().lower()
    if diagrams_mode not in ("config", "svg", "none"):
        return (
            None,
            (400, f"Invalid diagrams='{diagrams}'. Use config, svg, or none."),
        )

    quiz_mode = str(mode or "mcq").strip().lower()
    if quiz_mode not in ("mcq", "exam"):
        return None, (400, f"Invalid mode='{mode}'. Use mcq or exam.")

    if count < 1 or count > MAX_COUNT:
        return (
            None,
            (400, f"Parameter 'count' must be between 1 and {MAX_COUNT} (got {count})."),
        )

    effective_seed = seed if seed is not None else secrets.randbits(31)
    rng = random.Random(effective_seed)

    selected_raw: List[Dict[str, Any]] = []
    any_cached = False

    if len(specs) == 1:
        selected_raw, from_cache = _sample_single_topic(
            specs[0],
            target_count=count,
            difficulty=diff_key,
            subtopic_filter=subtopic,
            seed=seed,
            fresh=fresh,
            rng=rng,
        )
        any_cached = from_cache
    else:
        # Multi-topic / "all": distribute quotas evenly across topics cleanly.
        topic_list = list(specs)
        rng.shuffle(topic_list)
        base_q = count // len(topic_list)
        rem = count % len(topic_list)
        leftover_pools: List[Dict[str, Any]] = []
        selected_keys = set()

        for idx, sp in enumerate(topic_list):
            want = base_q + (1 if idx < rem else 0)
            if want <= 0:
                continue
            sub_seed = (seed + idx) if seed is not None else None
            if (seed is not None or fresh) and subtopic is None:
                lazy_target = min(1000, max(want * 2, 24))
                pool = _run_topic_pool(
                    sp,
                    seed=sub_seed,
                    target_count=lazy_target,
                    target_difficulty=diff_key,
                )
                filtered = _filter_pool(pool, diff_key, subtopic)
                if len(filtered) < want:
                    pool = _run_topic_pool(sp, seed=sub_seed)
                    filtered = _filter_pool(pool, diff_key, subtopic)
            else:
                pool, from_cache = _get_pool(sp, seed=sub_seed, fresh=fresh)
                if from_cache:
                    any_cached = True
                filtered = _filter_pool(pool, diff_key, subtopic)
            rng.shuffle(filtered)
            take = filtered[:want]
            for q in take:
                selected_raw.append(q)
                selected_keys.add(str(q.get("question", "")))
            if len(filtered) > want:
                leftover_pools.extend(filtered[want:])

        if len(selected_raw) < count:
            # Top up from unused topics (where want == 0) before leftovers if needed
            for idx, sp in enumerate(topic_list):
                if len(selected_raw) >= count:
                    break
                want = base_q + (1 if idx < rem else 0)
                if want > 0:
                    continue
                sub_seed = (seed + idx) if seed is not None else None
                pool, from_cache = _get_pool(sp, seed=sub_seed, fresh=fresh)
                if from_cache:
                    any_cached = True
                filtered = _filter_pool(pool, diff_key, subtopic)
                rng.shuffle(filtered)
                for q in filtered:
                    qt = str(q.get("question", ""))
                    if qt not in selected_keys:
                        selected_keys.add(qt)
                        selected_raw.append(q)
                        if len(selected_raw) >= count:
                            break

        if len(selected_raw) < count and leftover_pools:
            rng.shuffle(leftover_pools)
            for q in leftover_pools:
                qt = str(q.get("question", ""))
                if qt not in selected_keys:
                    selected_keys.add(qt)
                    selected_raw.append(q)
                    if len(selected_raw) >= count:
                        break
        selected_raw = _interleave_questions(_dedupe_questions(selected_raw), rng)

    formatted = [_format_question(q, quiz_mode, diagrams_mode) for q in selected_raw[:count]]

    if diagrams_mode == "svg":
        diag_configs = [q.get("diagram") for q in formatted]
        if any(c is not None for c in diag_configs):
            svgs = render_diagrams_batch(diag_configs)
            for q, svg in zip(formatted, svgs):
                if q.get("diagram") is not None and svg:
                    q["diagram_svg"] = svg

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    spec0 = specs[0]
    topic_out = spec0.id if len(specs) == 1 else (topic or "all")

    payload: Dict[str, Any] = {
        "meta": {
            "grade": spec0.grade,
            "subject": spec0.subject,
            "subject_label": spec0.subject_label,
            "topic": topic_out,
            "topics_included": [sp.id for sp in specs],
            "difficulty": diff_key,
            "mode": quiz_mode,
            "diagrams": diagrams_mode,
            "seed": effective_seed,
            "requested_count": count,
            "count": len(formatted),
            "cached_pool": any_cached,
            "generation_ms": elapsed_ms,
        },
        "questions": formatted,
    }
    return payload, None

"""In-memory parametric question execution, caching, and response shaping engine."""

from __future__ import annotations

import builtins
import contextlib
import copy
import hashlib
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
from typing import Any, Dict, List, Optional, Set, Tuple

from registry import GENERATORS_DIR, TopicSpec, resolve_topics
from sanitizer import sanitize_pool
from svg_renderer import render_diagrams_batch


MAX_COUNT = 1000
DEFAULT_COUNT = 20
DEFAULT_SEED = 2026
_CACHE_MAX_ENTRIES = 128
_MAX_TOPUP_PASSES = 3
_POOL_TTL_SECONDS = 1800.0
_POOL_ROTATE_RATIO = 0.75
_POOL_PREFETCH_RATIO = 0.60
_POOL_PREFETCH_TTL_SECONDS = 1500.0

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
_CACHE_LOCK = threading.Lock()
_TOPIC_REFRESH_LOCKS_GUARD = threading.Lock()
_TOPIC_REFRESH_LOCKS: Dict[Tuple[str, str, str], threading.Lock] = {}
_REFRESHING_KEYS: Set[Tuple[str, str, str]] = set()
_EXAM_MCQ_PHRASE_RE = re.compile(
    r"\b(which of the following|choose the correct|select the correct|which statement below|which option)\b",
    re.IGNORECASE,
)


def _get_topic_refresh_lock(cache_key: Tuple[str, str, str]) -> threading.Lock:
    with _TOPIC_REFRESH_LOCKS_GUARD:
        lock = _TOPIC_REFRESH_LOCKS.get(cache_key)
        if lock is None:
            lock = threading.Lock()
            _TOPIC_REFRESH_LOCKS[cache_key] = lock
        return lock


class _PoolDeck:
    """Rotating deck wrapper around a cached topic pool."""

    def __init__(self, pool: List[Dict[str, Any]]) -> None:
        self.pool: List[Dict[str, Any]] = pool
        self.created_at: float = time.monotonic()
        self.used_indices: Set[int] = set()
        self.recent_templates: Dict[Tuple[str, str, str], int] = {}
        self.total_dealt: int = 0


_POOL_CACHE: "OrderedDict[Tuple[str, str, str], _PoolDeck]" = OrderedDict()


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
        orig_sys_path = list(sys.path)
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
            sys.path[:] = orig_sys_path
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


_FP_RAND_RE = re.compile(r"\bR\s*\d[\d\s,]*(?:\.\d+)?")
_FP_NUM_RE = re.compile(r"\d+(?:[\s,]\d{3})*(?:\.\d+)?")
_FP_SIGNED_RE = re.compile(r"[+\-−]\s*#")
_FP_ORG_RE = re.compile(
    r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}\s+"
    r"(?:\(Pty\)\s*Ltd|Ltd|Traders|Stores|Suppliers|Motors|Manufacturers|Wholesalers|Hardware|Furnishers|Enterprises|Boutique|Bakery|Farm|CC)\b"
)
_FP_NAME_RE = re.compile(
    r"\b(?:Thabo|Nomsa|Sipho|Lerato|Bongani|Zanele|Kagiso|Annelize|Pieter|Fatima|Tshepo|Karabo|"
    r"Mpho|Naledi|Johan|Precious|Amina|Ayanda|Bandile|Buhle|Chantal|Dlamini|Dumisani|Gugu|"
    r"Hendrik|Imraan|Jabu|Kabelo|Khanyi|Lindiwe|Lunga|Mandla|Mbali|Musa|Nandi|Neo|Nkosi|"
    r"Nomvula|Phumzile|Palesa|Riaan|Sandile|Sibusiso|Sizwe|Tebogo|Themba|Thandi|Vusi|Willem|Xolani|Zinhle)\b"
)
_FP_TOWN_RE = re.compile(
    r"\b(?:Polokwane|Bloemfontein|Gqeberha|Pietermaritzburg|Mbombela|Kimberley|Rustenburg|"
    r"Mahikeng|George|Stellenbosch|East London|Paarl|Mthatha|Tzaneen|Ladysmith|Upington|"
    r"Johannesburg|Pretoria|Cape Town|Durban|Soweto|Nelspruit|Port Elizabeth|Knysna|"
    r"Mossel Bay|Worcester|Witbank|Emalahleni|Klerksdorp|Potchefstroom|Vereeniging)\b"
)
_FP_MONTH_RE = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b"
)
_FP_DAY_RE = re.compile(
    r"\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b"
)
_FP_PRON_SUBJ_RE = re.compile(r"\b(?:he|she)\b", re.IGNORECASE)
_FP_PRON_POSS_RE = re.compile(r"\b(?:his|her)\b", re.IGNORECASE)
_FP_PRON_OBJ_RE = re.compile(r"\bhim\b", re.IGNORECASE)
_FP_WS_RE = re.compile(r"\s+")


def _norm_q_key(q: Dict[str, Any]) -> str:
    return re.sub(r"\s+", " ", str(q.get("question", "")).strip()).lower()


def _get_subtopic(q: Dict[str, Any]) -> str:
    return str(q.get("subtopic") or (q.get("tags") or {}).get("subtopic", "") or "").strip()


def _template_fingerprint(q: Dict[str, Any]) -> Tuple[str, str, str]:
    """Compute a structural fingerprint (difficulty, subtopic, skeleton) for template bucketing."""
    diff = str(q.get("difficulty", "")).strip().lower()
    sub = _get_subtopic(q).lower()
    tid = q.get("template_id") or (q.get("tags") or {}).get("template_id")
    if tid:
        return (diff, sub, f"tid:{tid}")

    s = str(q.get("question", ""))
    s = _FP_RAND_RE.sub("R#", s)
    s = _FP_NUM_RE.sub("#", s)
    s = _FP_SIGNED_RE.sub("±#", s)
    s = _FP_ORG_RE.sub("<ORG>", s)
    s = _FP_NAME_RE.sub("<NAME>", s)
    s = _FP_TOWN_RE.sub("<TOWN>", s)
    s = _FP_MONTH_RE.sub("<MONTH>", s)
    s = _FP_DAY_RE.sub("<DAY>", s)
    s = _FP_PRON_SUBJ_RE.sub("they", s)
    s = _FP_PRON_POSS_RE.sub("their", s)
    s = _FP_PRON_OBJ_RE.sub("them", s)
    norm = _FP_WS_RE.sub(" ", s.lower()).strip()
    skel = (norm[:80] + "|" + norm[-40:]) if len(norm) > 120 else norm
    return (diff, sub, skel)


def _dedupe_questions(questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    unique: List[Dict[str, Any]] = []
    for q in questions:
        k = _norm_q_key(q)
        if k and k not in seen:
            seen.add(k)
            unique.append(q)
    return unique


def _order_anti_adjacent(
    questions: List[Dict[str, Any]], rng: random.Random
) -> List[Dict[str, Any]]:
    """Order questions cleanly, avoiding back-to-back identical subtopics and templates."""
    if len(questions) <= 1:
        return list(questions)

    buckets: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = {}
    for q in questions:
        buckets.setdefault(_template_fingerprint(q), []).append(q)

    for b in buckets.values():
        rng.shuffle(b)

    bucket_items = list(buckets.items())
    interleaved: List[Dict[str, Any]] = []
    last_fp: Optional[Tuple[str, str, str]] = None
    last_sub: Optional[str] = None

    while len(interleaved) < len(questions):
        active = [(fp, b) for fp, b in bucket_items if b]
        if not active:
            break
        rng.shuffle(active)
        # Prefer largest remaining subtopic buckets first with sub != last_sub so identical subtopics never bunch.
        diff_sub = [(fp, b) for fp, b in active if fp[1] != last_sub]
        if diff_sub:
            diff_sub.sort(key=lambda it: -len(it[1]))
            fp, b = diff_sub[0]
        else:
            diff_fp = [(fp, b) for fp, b in active if fp != last_fp]
            pool = diff_fp if diff_fp else active
            fp, b = pool[0]
        q_pick = b.pop()
        interleaved.append(q_pick)
        last_fp = fp
        last_sub = fp[1]
    return interleaved


def _interleave_questions(
    questions: List[Dict[str, Any]], rng: random.Random
) -> List[Dict[str, Any]]:
    """Round-robin interleave template buckets so identical forms don't repeat back-to-back."""
    return _order_anti_adjacent(questions, rng)


def _pick_stratified_indices(
    items: List[Tuple[int, Dict[str, Any]]],
    need: int,
    rng: random.Random,
    usage: Dict[Tuple[str, str, str], int],
) -> List[Tuple[int, Dict[str, Any]]]:
    """Select up to ``need`` ``(idx, q)`` pairs cycling through distinct subtopics first, then least-used templates."""
    if need <= 0 or not items:
        return []
    if len(items) <= need:
        return list(items)

    sub_buckets: Dict[str, Dict[Tuple[str, str, str], List[Tuple[int, Dict[str, Any]]]]] = {}
    for pair in items:
        fp = _template_fingerprint(pair[1])
        sub_key = fp[1] or f"__diff_{fp[0]}"
        sub_buckets.setdefault(sub_key, {}).setdefault(fp, []).append(pair)

    for fp_map in sub_buckets.values():
        for b in fp_map.values():
            rng.shuffle(b)

    sub_keys = list(sub_buckets.keys())
    sub_min_usage = {
        sk: min(usage.get(fp, 0) for fp in fp_map) for sk, fp_map in sub_buckets.items()
    }
    rng.shuffle(sub_keys)
    sub_keys.sort(key=lambda sk: sub_min_usage[sk])

    chosen: List[Tuple[int, Dict[str, Any]]] = []
    first_round = True
    while len(chosen) < need:
        active_subs = [sk for sk in sub_keys if any(sub_buckets[sk].values())]
        if not active_subs:
            break
        if not first_round:
            rng.shuffle(active_subs)
        first_round = False
        for sk in active_subs:
            fp_map = sub_buckets[sk]
            active_fps = [fp for fp, b in fp_map.items() if b]
            if not active_fps:
                continue
            rng.shuffle(active_fps)
            active_fps.sort(key=lambda fp: usage.get(fp, 0))
            picked_fp = active_fps[0]
            chosen.append(fp_map[picked_fp].pop())
            if len(chosen) >= need:
                break
    return chosen


def _sample_stratified(
    questions: List[Dict[str, Any]],
    target_count: int,
    rng: random.Random,
    template_usage: Optional[Dict[Tuple[str, str, str], int]] = None,
) -> List[Dict[str, Any]]:
    """Sample ``target_count`` questions evenly across templates with randomized order."""
    if len(questions) <= target_count:
        return _order_anti_adjacent(questions, rng)
    picked = _pick_stratified_indices(
        list(enumerate(questions)),
        target_count,
        rng,
        template_usage or {},
    )
    return _order_anti_adjacent([q for _, q in picked], rng)


def _assign_stable_id(q: Dict[str, Any]) -> Dict[str, Any]:
    """Assign a deterministic content-hashed ID so identical questions share IDs across seeds."""
    raw_id = str(q.get("id") or "DTECH_Q").strip()
    prefix = re.sub(r"_\d+$", "", raw_id) or raw_id
    payload = f"{q.get('question', '')}|{q.get('correct_answer', '')}".encode("utf-8")
    digest = hashlib.sha1(payload).hexdigest()[:8]
    q["id"] = f"{prefix}_{digest}"
    return q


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
            return _dedupe_questions(
                [_assign_stable_id(q) for q in sanitize_pool(qs, seed=effective_seed)]
            )
    except Exception:
        if seed is None:
            # Retry with generator's built-in seed if tightly bounded assertions failed.
            captured = _execute_script_once(spec, override_seed=None, target_count=None)
            return _dedupe_questions(
                [
                    _assign_stable_id(q)
                    for q in sanitize_pool(_extract_topic_questions(spec, captured), seed=effective_seed)
                ]
            )
        raise

    captured = _execute_script_once(spec, override_seed=None, target_count=None)
    return _dedupe_questions(
        [
            _assign_stable_id(q)
            for q in sanitize_pool(_extract_topic_questions(spec, captured), seed=effective_seed)
        ]
    )


def _matches_filter(
    q: Dict[str, Any],
    difficulty: str,
    subtopic_needle: Optional[str],
    exclude_diagrams: bool = False,
    exclude_mcq_phrasing: bool = False,
) -> bool:
    if difficulty != "mixed" and str(q.get("difficulty", "")).lower() != difficulty:
        return False
    if subtopic_needle and subtopic_needle not in _get_subtopic(q).lower():
        return False
    if exclude_diagrams and q.get("diagram") is not None:
        return False
    if exclude_mcq_phrasing and _EXAM_MCQ_PHRASE_RE.search(str(q.get("question") or "")):
        return False
    return True


def _filter_pool(
    pool: List[Dict[str, Any]],
    difficulty: str,
    subtopic_filter: Optional[str],
    exclude_diagrams: bool = False,
    exclude_mcq_phrasing: bool = False,
) -> List[Dict[str, Any]]:
    needle = subtopic_filter.strip().lower() if subtopic_filter else None
    if difficulty == "mixed" and not needle and not exclude_diagrams and not exclude_mcq_phrasing:
        return list(pool)
    filtered = [
        q
        for q in pool
        if _matches_filter(q, difficulty, needle, exclude_diagrams, exclude_mcq_phrasing)
    ]
    if not filtered and exclude_mcq_phrasing:
        filtered = [
            q for q in pool if _matches_filter(q, difficulty, needle, exclude_diagrams, False)
        ]
    if not filtered and exclude_diagrams:
        # Diagram-heavy topics fall back gracefully so diagrams=none never yields 0 questions.
        filtered = [
            q for q in pool if _matches_filter(q, difficulty, needle, False, exclude_mcq_phrasing)
        ]
        if not filtered and exclude_mcq_phrasing:
            filtered = [q for q in pool if _matches_filter(q, difficulty, needle, False, False)]
    return filtered


def _spawn_background_refresh(
    spec: TopicSpec, cache_key: Tuple[str, str, str]
) -> None:
    """Refresh a nearing-exhaustion pool off-thread so live requests stay <10ms."""

    def _refresh_worker() -> None:
        try:
            fresh_pool = _run_topic_pool(spec, seed=None)
            fresh_deck = _PoolDeck(fresh_pool)
            with _CACHE_LOCK:
                _POOL_CACHE[cache_key] = fresh_deck
                _POOL_CACHE.move_to_end(cache_key)
                while len(_POOL_CACHE) > _CACHE_MAX_ENTRIES:
                    _POOL_CACHE.popitem(last=False)
        except Exception:
            pass
        finally:
            with _CACHE_LOCK:
                _REFRESHING_KEYS.discard(cache_key)

    threading.Thread(
        target=_refresh_worker,
        name=f"pool-refresh-{spec.id}",
        daemon=True,
    ).start()


def _deal_from_deck(
    spec: TopicSpec,
    target_count: int,
    difficulty: str,
    subtopic_filter: Optional[str],
    rng: random.Random,
    exclude_diagrams: bool = False,
    exclude_mcq_phrasing: bool = False,
) -> Tuple[List[Dict[str, Any]], bool]:
    """Deal a stratified, non-repeating batch from a rotating cached topic deck."""
    cache_key = (spec.grade, spec.subject, spec.id)
    needle = subtopic_filter.strip().lower() if subtopic_filter else None

    def _deck_needs_refresh(cur_deck: Optional[_PoolDeck], cur_now: float) -> bool:
        if cur_deck is None:
            return True
        if cur_now - cur_deck.created_at > _POOL_TTL_SECONDS:
            return True
        if len(cur_deck.pool) > 0 and len(cur_deck.used_indices) >= int(len(cur_deck.pool) * _POOL_ROTATE_RATIO):
            return True
        if needle is None:
            matching_count = 0
            fresh_count = 0
            for idx, q in enumerate(cur_deck.pool):
                if _matches_filter(q, difficulty, None, exclude_diagrams, exclude_mcq_phrasing):
                    matching_count += 1
                    if idx not in cur_deck.used_indices:
                        fresh_count += 1
            if matching_count >= target_count and fresh_count < target_count:
                return True
        return False

    now = time.monotonic()
    with _CACHE_LOCK:
        deck = _POOL_CACHE.get(cache_key)
        needs_refresh = _deck_needs_refresh(deck, now)

    from_cache = True
    if needs_refresh:
        refresh_lock = _get_topic_refresh_lock(cache_key)
        with refresh_lock:
            now = time.monotonic()
            with _CACHE_LOCK:
                deck = _POOL_CACHE.get(cache_key)
                still_needs = _deck_needs_refresh(deck, now)
            if still_needs:
                new_pool = _run_topic_pool(spec, seed=None)
                new_deck = _PoolDeck(new_pool)
                with _CACHE_LOCK:
                    _POOL_CACHE[cache_key] = new_deck
                    _POOL_CACHE.move_to_end(cache_key)
                    while len(_POOL_CACHE) > _CACHE_MAX_ENTRIES:
                        _POOL_CACHE.popitem(last=False)
                    deck = new_deck
                from_cache = False

    should_prefetch = False
    with _CACHE_LOCK:
        # Refresh reference under lock in case another worker replaced or evicted it cleanly.
        deck = _POOL_CACHE.get(cache_key, deck)
        assert deck is not None
        if cache_key in _POOL_CACHE:
            _POOL_CACHE.move_to_end(cache_key)

        fresh_items: List[Tuple[int, Dict[str, Any]]] = []
        used_items: List[Tuple[int, Dict[str, Any]]] = []
        for idx, q in enumerate(deck.pool):
            if _matches_filter(q, difficulty, needle, exclude_diagrams, exclude_mcq_phrasing):
                if idx in deck.used_indices:
                    used_items.append((idx, q))
                else:
                    fresh_items.append((idx, q))

        if not fresh_items and not used_items and exclude_mcq_phrasing:
            for idx, q in enumerate(deck.pool):
                if _matches_filter(q, difficulty, needle, exclude_diagrams, False):
                    if idx in deck.used_indices:
                        used_items.append((idx, q))
                    else:
                        fresh_items.append((idx, q))

        if not fresh_items and not used_items and exclude_diagrams:
            for idx, q in enumerate(deck.pool):
                if _matches_filter(q, difficulty, needle, False, exclude_mcq_phrasing):
                    if idx in deck.used_indices:
                        used_items.append((idx, q))
                    else:
                        fresh_items.append((idx, q))

        picked = _pick_stratified_indices(
            fresh_items, target_count, rng, deck.recent_templates
        )
        if len(picked) < target_count and used_items:
            picked.extend(
                _pick_stratified_indices(
                    used_items,
                    target_count - len(picked),
                    rng,
                    deck.recent_templates,
                )
            )

        for idx, q in picked:
            deck.used_indices.add(idx)
            fp = _template_fingerprint(q)
            deck.recent_templates[fp] = deck.recent_templates.get(fp, 0) + 1
        deck.total_dealt += len(picked)

        if cache_key not in _REFRESHING_KEYS and len(deck.pool) > 0:
            near_exhaustion = len(deck.used_indices) >= int(len(deck.pool) * _POOL_PREFETCH_RATIO)
            near_ttl = (now - deck.created_at) >= _POOL_PREFETCH_TTL_SECONDS
            if near_exhaustion or near_ttl:
                _REFRESHING_KEYS.add(cache_key)
                should_prefetch = True

    if should_prefetch:
        _spawn_background_refresh(spec, cache_key)

    return _order_anti_adjacent([q for _, q in picked], rng), from_cache


def _sample_single_topic(
    spec: TopicSpec,
    target_count: int,
    difficulty: str,
    subtopic_filter: Optional[str],
    seed: Optional[int],
    fresh: bool,
    rng: random.Random,
    exclude_diagrams: bool = False,
    exclude_mcq_phrasing: bool = False,
) -> Tuple[List[Dict[str, Any]], bool]:
    if seed is not None or fresh:
        if subtopic_filter is None:
            lazy_target = min(1000, max(target_count * 2, 40))
            pool = _run_topic_pool(
                spec,
                seed=seed,
                target_count=lazy_target,
                target_difficulty=difficulty,
            )
            filtered = _filter_pool(
                pool, difficulty, subtopic_filter, exclude_diagrams, exclude_mcq_phrasing
            )
            if len(filtered) < target_count:
                pool = _run_topic_pool(spec, seed=seed)
                filtered = _filter_pool(
                    pool, difficulty, subtopic_filter, exclude_diagrams, exclude_mcq_phrasing
                )
        else:
            pool = _run_topic_pool(spec, seed=seed)
            filtered = _filter_pool(
                pool, difficulty, subtopic_filter, exclude_diagrams, exclude_mcq_phrasing
            )
        return _sample_stratified(filtered, target_count, rng), False

    dealt, from_cache = _deal_from_deck(
        spec,
        target_count,
        difficulty,
        subtopic_filter,
        rng,
        exclude_diagrams=exclude_diagrams,
        exclude_mcq_phrasing=exclude_mcq_phrasing,
    )
    if len(dealt) < target_count and subtopic_filter is None:
        seen_q = {_norm_q_key(q) for q in dealt}
        max_passes = 6 if target_count > 300 else _MAX_TOPUP_PASSES
        for _ in range(max_passes - 1):
            extra_pool = _run_topic_pool(spec, seed=secrets.randbits(31))
            extra_filtered = _filter_pool(
                extra_pool, difficulty, subtopic_filter, exclude_diagrams, exclude_mcq_phrasing
            )
            added = 0
            for q in extra_filtered:
                qk = _norm_q_key(q)
                if qk and qk not in seen_q:
                    seen_q.add(qk)
                    dealt.append(q)
                    added += 1
            if len(dealt) >= target_count or added == 0:
                break
        return _sample_stratified(dealt, target_count, rng), from_cache

    return dealt, from_cache


_SVG_SUB_MAP = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _normalize_svg_text_subscripts(svg: str) -> str:
    def _sub_node(m: re.Match[str]) -> str:
        open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
        fixed = re.sub(r"([A-Za-z\)])_\{?(\d+)\}?", lambda sm: sm.group(1) + sm.group(2).translate(_SVG_SUB_MAP), inner)
        return open_tag + fixed + close_tag
    return re.sub(r"(<text\b[^>]*>)(.*?)(</text>)", _sub_node, svg, flags=re.DOTALL)


def _format_question(
    raw_q: Dict[str, Any],
    mode: str,
    diagrams: str,
    fallback_spec: Optional[TopicSpec] = None,
) -> Dict[str, Any]:
    q = copy.deepcopy(raw_q)
    if mode == "exam":
        q.pop("wrong_answers_pool", None)
    if diagrams == "none":
        q.pop("diagram", None)
        q.pop("diagram_svg", None)
        if isinstance(q.get("question"), str):
            qt = q["question"]
            qt = re.sub(r"\s*\(shown on the [^)]+\)", "", qt, flags=re.IGNORECASE)
            qt = re.sub(r"\s*\(see diagram[^)]*\)", "", qt, flags=re.IGNORECASE)
            qt = re.sub(r"^(?:Study|Refer to) the [^.]*diagram\.\s*", "", qt, flags=re.IGNORECASE)
            qt = re.sub(r"While inspecting the soil profile diagram and a field pit,\s*", "While inspecting a field pit, ", qt, flags=re.IGNORECASE)
            q["question"] = qt.strip()
    if not isinstance(q.get("tags"), dict) and fallback_spec is not None:
        q["tags"] = {
            "subject": fallback_spec.subject_label,
            "grade": fallback_spec.grade,
            "paper": str(q.get("paper") or fallback_spec.paper),
            "topic": str(q.get("topic") or fallback_spec.label),
            "subtopic": str(q.get("subtopic") or ""),
            "cognitive_level": str(q.get("cognitive_level") or ""),
        }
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
    diagrams: str = "none",
    mode: str = "mcq",
    include_indev: bool = False,
) -> Tuple[Optional[Dict[str, Any]], Optional[Tuple[int, str]]]:
    """Generate formatted CAPS questions.

    Returns ``(payload, None)`` on success or ``(None, (http_status, error_msg))``.
    """
    t0 = time.perf_counter()

    specs, err = resolve_topics(grade, subject, topic, include_indev=include_indev)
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

    diagrams_mode = str(diagrams or "none").strip().lower()
    if diagrams_mode not in ("config", "svg", "none"):
        return (
            None,
            (400, f"Invalid diagrams='{diagrams}'. Use none, config, or svg."),
        )
    exclude_diagrams = diagrams_mode == "none"

    quiz_mode = str(mode or "mcq").strip().lower()
    if quiz_mode not in ("mcq", "exam"):
        return None, (400, f"Invalid mode='{mode}'. Use mcq or exam.")

    if count < 1 or count > MAX_COUNT:
        return (
            None,
            (400, f"Parameter 'count' must be between 1 and {MAX_COUNT} (got {count})."),
        )
    if diagrams_mode == "svg" and count > 100:
        return (
            None,
            (
                400,
                "Inline 'diagrams=svg' is limited to 100 questions per request. "
                "Use 'diagrams=config' or 'diagrams=none' for larger batches (up to 1000).",
            ),
        )
    exclude_mcq_phrasing = quiz_mode == "exam"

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
            exclude_diagrams=exclude_diagrams,
            exclude_mcq_phrasing=exclude_mcq_phrasing,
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
            if seed is not None or fresh:
                if subtopic is None:
                    lazy_target = min(1000, max(want * 2, 24))
                    pool = _run_topic_pool(
                        sp,
                        seed=sub_seed,
                        target_count=lazy_target,
                        target_difficulty=diff_key,
                    )
                    filtered = _filter_pool(
                        pool, diff_key, subtopic, exclude_diagrams, exclude_mcq_phrasing
                    )
                    if len(filtered) < want:
                        pool = _run_topic_pool(sp, seed=sub_seed)
                        filtered = _filter_pool(
                            pool, diff_key, subtopic, exclude_diagrams, exclude_mcq_phrasing
                        )
                else:
                    pool = _run_topic_pool(sp, seed=sub_seed)
                    filtered = _filter_pool(
                        pool, diff_key, subtopic, exclude_diagrams, exclude_mcq_phrasing
                    )
                take = _sample_stratified(filtered, want, rng)
                chosen_ids = {id(q) for q in take}
                for q in take:
                    qk = _norm_q_key(q)
                    if qk and qk not in selected_keys:
                        selected_raw.append(q)
                        selected_keys.add(qk)
                leftover_pools.extend(q for q in filtered if id(q) not in chosen_ids)
            else:
                take, from_cache = _deal_from_deck(
                    sp,
                    want,
                    diff_key,
                    subtopic,
                    rng,
                    exclude_diagrams=exclude_diagrams,
                    exclude_mcq_phrasing=exclude_mcq_phrasing,
                )
                if from_cache:
                    any_cached = True
                for q in take:
                    qk = _norm_q_key(q)
                    if qk and qk not in selected_keys:
                        selected_raw.append(q)
                        selected_keys.add(qk)

        if len(selected_raw) < count:
            if seed is not None or fresh:
                # Top up from unused topics (where want == 0) before leftovers if needed
                for idx, sp in enumerate(topic_list):
                    if len(selected_raw) >= count:
                        break
                    want = base_q + (1 if idx < rem else 0)
                    if want > 0:
                        continue
                    sub_seed = (seed + idx) if seed is not None else None
                    pool = _run_topic_pool(sp, seed=sub_seed)
                    filtered = _filter_pool(
                        pool, diff_key, subtopic, exclude_diagrams, exclude_mcq_phrasing
                    )
                    take = _sample_stratified(filtered, count - len(selected_raw), rng)
                    for q in take:
                        qk = _norm_q_key(q)
                        if qk and qk not in selected_keys:
                            selected_keys.add(qk)
                            selected_raw.append(q)
                            if len(selected_raw) >= count:
                                break
                if len(selected_raw) < count and leftover_pools:
                    for q in _sample_stratified(leftover_pools, len(leftover_pools), rng):
                        qk = _norm_q_key(q)
                        if qk and qk not in selected_keys:
                            selected_keys.add(qk)
                            selected_raw.append(q)
                            if len(selected_raw) >= count:
                                break
            else:
                for idx, sp in enumerate(topic_list):
                    if len(selected_raw) >= count:
                        break
                    want = base_q + (1 if idx < rem else 0)
                    if want > 0:
                        continue
                    take, from_cache = _deal_from_deck(
                        sp,
                        count - len(selected_raw),
                        diff_key,
                        subtopic,
                        rng,
                        exclude_diagrams=exclude_diagrams,
                        exclude_mcq_phrasing=exclude_mcq_phrasing,
                    )
                    if from_cache:
                        any_cached = True
                    for q in take:
                        qk = _norm_q_key(q)
                        if qk and qk not in selected_keys:
                            selected_keys.add(qk)
                            selected_raw.append(q)
                            if len(selected_raw) >= count:
                                break
                if len(selected_raw) < count:
                    for sp in topic_list:
                        if len(selected_raw) >= count:
                            break
                        take, from_cache = _deal_from_deck(
                            sp,
                            count - len(selected_raw),
                            diff_key,
                            subtopic,
                            rng,
                            exclude_diagrams=exclude_diagrams,
                            exclude_mcq_phrasing=exclude_mcq_phrasing,
                        )
                        if from_cache:
                            any_cached = True
                        for q in take:
                            qk = _norm_q_key(q)
                            if qk and qk not in selected_keys:
                                selected_keys.add(qk)
                                selected_raw.append(q)
                                if len(selected_raw) >= count:
                                    break
        selected_raw = _order_anti_adjacent(_dedupe_questions(selected_raw), rng)

    spec0 = specs[0]
    formatted = [_format_question(q, quiz_mode, diagrams_mode, fallback_spec=spec0) for q in selected_raw[:count]]

    if diagrams_mode == "svg":
        diag_configs = [q.get("diagram") for q in formatted]
        if any(c is not None for c in diag_configs):
            svgs = render_diagrams_batch(diag_configs)
            for q, svg in zip(formatted, svgs):
                if q.get("diagram") is not None and svg:
                    q["diagram_svg"] = _normalize_svg_text_subscripts(svg)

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
            "diagrams_beta": diagrams_mode == "svg",
            "seed": effective_seed,
            "requested_count": count,
            "count": len(formatted),
            "cached_pool": any_cached,
            "generation_ms": elapsed_ms,
        },
        "questions": formatted,
    }
    return payload, None

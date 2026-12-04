"""Persistent + batched Node.js SVG renderer wrapping ``dtech_diagrams.js``."""

from __future__ import annotations

import atexit
import json
import os
import select
import shutil
import subprocess
import threading
import time
from collections import OrderedDict
from typing import Any, Dict, List, Optional


_HERE = os.path.dirname(os.path.abspath(__file__))
_BRIDGE_JS = os.path.join(_HERE, "render_svg.js")
_RENDER_TIMEOUT_SECONDS = 12.0
_SVG_CACHE_MAX = 512

_SVG_CACHE_LOCK = threading.Lock()
_SVG_CACHE: "OrderedDict[str, str]" = OrderedDict()


def is_available() -> bool:
    return shutil.which("node") is not None and os.path.isfile(_BRIDGE_JS)


class _SvgDaemon:
    """Thread-safe warm Node.js subprocess avoiding repeated VM startups."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._proc: Optional[subprocess.Popen[str]] = None

    def _ensure_started(self) -> Optional[subprocess.Popen[str]]:
        if self._proc is not None and self._proc.poll() is None:
            return self._proc
        if not is_available():
            return None
        self._proc = subprocess.Popen(
            ["node", _BRIDGE_JS, "--server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        return self._proc

    @staticmethod
    def _readline_with_timeout(proc: subprocess.Popen[str], timeout: float) -> Optional[str]:
        if proc.stdout is None:
            return None
        if hasattr(select, "select"):
            ready, _, _ = select.select([proc.stdout], [], [], timeout)
            if not ready:
                return None
        return proc.stdout.readline()

    def close(self) -> None:
        proc = self._proc
        self._proc = None
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=2)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

    def render(self, configs: List[Optional[Dict[str, Any]]]) -> Optional[List[Optional[str]]]:
        payload = json.dumps(configs, separators=(",", ":"), ensure_ascii=False)
        with self._lock:
            for _ in range(2):
                proc = self._ensure_started()
                if proc is None or proc.stdin is None or proc.stdout is None:
                    return None
                try:
                    proc.stdin.write(payload + "\n")
                    proc.stdin.flush()
                    line = self._readline_with_timeout(proc, _RENDER_TIMEOUT_SECONDS)
                    if not line:
                        self.close()
                        continue
                    rendered = json.loads(line)
                    if isinstance(rendered, list) and len(rendered) == len(configs):
                        return [s if isinstance(s, str) else None for s in rendered]
                except (BrokenPipeError, OSError, json.JSONDecodeError, ValueError):
                    self.close()
                    continue
        return None


_DAEMON = _SvgDaemon()
atexit.register(_DAEMON.close)


def _render_uncached(configs: List[Optional[Dict[str, Any]]]) -> List[Optional[str]]:
    warm_result = _DAEMON.render(configs)
    if warm_result is not None:
        return warm_result

    payload = json.dumps(configs, ensure_ascii=False)
    try:
        proc = subprocess.run(
            ["node", _BRIDGE_JS],
            input=payload,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=15,
            check=False,
        )
        if proc.returncode != 0:
            return [None] * len(configs)
        rendered = json.loads(proc.stdout or "[]")
        if isinstance(rendered, list) and len(rendered) == len(configs):
            return [s if isinstance(s, str) else None for s in rendered]
    except (subprocess.SubprocessError, json.JSONDecodeError, OSError):
        pass

    return [None] * len(configs)


def render_diagrams_batch(
    configs: List[Optional[Dict[str, Any]]],
) -> List[Optional[str]]:
    """Render all diagram configs via LRU cache + warm Node daemon (with one-shot fallback)."""
    if not configs or not is_available():
        return [None] * len(configs)

    results: List[Optional[str]] = [None] * len(configs)
    missing_positions: List[int] = []
    missing_keys: List[str] = []
    missing_configs: List[Dict[str, Any]] = []

    with _SVG_CACHE_LOCK:
        for i, cfg in enumerate(configs):
            if not isinstance(cfg, dict):
                continue
            cache_key = json.dumps(cfg, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            cached = _SVG_CACHE.get(cache_key)
            if cached is not None:
                _SVG_CACHE.move_to_end(cache_key)
                results[i] = cached
            else:
                missing_positions.append(i)
                missing_keys.append(cache_key)
                missing_configs.append(cfg)

    if not missing_configs:
        return results

    rendered = _render_uncached(missing_configs)
    with _SVG_CACHE_LOCK:
        for pos, cache_key, svg in zip(missing_positions, missing_keys, rendered):
            results[pos] = svg
            if isinstance(svg, str) and svg:
                _SVG_CACHE[cache_key] = svg
                _SVG_CACHE.move_to_end(cache_key)
                while len(_SVG_CACHE) > _SVG_CACHE_MAX:
                    _SVG_CACHE.popitem(last=False)

    return results

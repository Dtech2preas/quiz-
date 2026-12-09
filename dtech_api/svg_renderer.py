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
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple


_HERE = os.path.dirname(os.path.abspath(__file__))
_BRIDGE_JS = os.path.join(_HERE, "render_svg.js")
_RENDER_TIMEOUT_SECONDS = 12.0
_SVG_CACHE_MAX = 512
_SVG_CHUNK_SIZE = 25

_SVG_CACHE_LOCK = threading.Lock()
_SVG_CACHE: "OrderedDict[str, str]" = OrderedDict()


@lru_cache(maxsize=1)
def is_available() -> bool:
    return shutil.which("node") is not None and os.path.isfile(_BRIDGE_JS)


class _SvgDaemon:
    """Thread-safe warm Node.js subprocess avoiding repeated VM startups."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._proc: Optional[subprocess.Popen[bytes]] = None
        self._buf = bytearray()

    def _ensure_started(self) -> Optional[subprocess.Popen[bytes]]:
        if self._proc is not None and self._proc.poll() is None:
            return self._proc
        if not is_available():
            return None
        self._buf.clear()
        self._proc = subprocess.Popen(
            ["node", _BRIDGE_JS, "--server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0,
        )
        return self._proc

    def _readline_with_timeout(
        self, proc: subprocess.Popen[bytes], timeout: float
    ) -> Tuple[Optional[str], bool]:
        if proc.stdout is None:
            return None, False
        fd = proc.stdout.fileno()
        deadline = time.monotonic() + timeout
        while True:
            nl_idx = self._buf.find(b"\n")
            if nl_idx != -1:
                line_bytes = bytes(self._buf[: nl_idx + 1])
                del self._buf[: nl_idx + 1]
                return line_bytes.decode("utf-8", errors="replace"), False
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None, True
            if hasattr(select, "select"):
                ready, _, _ = select.select([fd], [], [], remaining)
                if not ready:
                    return None, True
            chunk = os.read(fd, 65536)
            if not chunk:
                if self._buf:
                    rem = bytes(self._buf).decode("utf-8", errors="replace")
                    self._buf.clear()
                    return rem, False
                return None, False
            self._buf.extend(chunk)

    def close(self) -> None:
        proc = self._proc
        self._proc = None
        self._buf.clear()
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=2)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass

    def render(
        self, configs: List[Optional[Dict[str, Any]]]
    ) -> Tuple[Optional[List[Optional[str]]], bool]:
        payload_bytes = (
            json.dumps(configs, separators=(",", ":"), ensure_ascii=False) + "\n"
        ).encode("utf-8")
        with self._lock:
            for _ in range(2):
                proc = self._ensure_started()
                if proc is None or proc.stdin is None or proc.stdout is None:
                    return None, False
                try:
                    proc.stdin.write(payload_bytes)
                    proc.stdin.flush()
                    line, timed_out = self._readline_with_timeout(proc, _RENDER_TIMEOUT_SECONDS)
                    if timed_out:
                        self.close()
                        return None, True
                    if not line:
                        self.close()
                        continue
                    rendered = json.loads(line)
                    if isinstance(rendered, list) and len(rendered) == len(configs):
                        return [s if isinstance(s, str) else None for s in rendered], False
                except (BrokenPipeError, OSError, json.JSONDecodeError, ValueError):
                    self.close()
                    continue
        return None, False


_DAEMON = _SvgDaemon()
atexit.register(_DAEMON.close)


def _render_uncached(configs: List[Optional[Dict[str, Any]]]) -> List[Optional[str]]:
    warm_result, timed_out = _DAEMON.render(configs)
    if warm_result is not None:
        return warm_result
    if timed_out:
        return [None] * len(configs)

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
    """Render all diagram configs via LRU cache + deduplicated chunked warm Node daemon."""
    if not configs or not is_available():
        return [None] * len(configs)

    results: List[Optional[str]] = [None] * len(configs)
    positions_by_key: Dict[str, List[int]] = {}
    unique_keys: List[str] = []
    unique_configs: List[Dict[str, Any]] = []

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
                if cache_key not in positions_by_key:
                    positions_by_key[cache_key] = []
                    unique_keys.append(cache_key)
                    unique_configs.append(cfg)
                positions_by_key[cache_key].append(i)

    if not unique_configs:
        return results

    rendered_unique: List[Optional[str]] = []
    for start in range(0, len(unique_configs), _SVG_CHUNK_SIZE):
        chunk = unique_configs[start : start + _SVG_CHUNK_SIZE]
        rendered_unique.extend(_render_uncached(chunk))

    with _SVG_CACHE_LOCK:
        for cache_key, svg in zip(unique_keys, rendered_unique):
            for pos in positions_by_key.get(cache_key, ()):
                results[pos] = svg
            if isinstance(svg, str) and svg:
                _SVG_CACHE[cache_key] = svg
                _SVG_CACHE.move_to_end(cache_key)
                while len(_SVG_CACHE) > _SVG_CACHE_MAX:
                    _SVG_CACHE.popitem(last=False)

    return results

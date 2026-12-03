"""Persistent + batched Node.js SVG renderer wrapping ``dtech_diagrams.js``."""

from __future__ import annotations

import atexit
import json
import os
import shutil
import subprocess
import threading
from typing import Any, Dict, List, Optional


_HERE = os.path.dirname(os.path.abspath(__file__))
_BRIDGE_JS = os.path.join(_HERE, "render_svg.js")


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
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        return self._proc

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
                    line = proc.stdout.readline()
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


def render_diagrams_batch(
    configs: List[Optional[Dict[str, Any]]],
) -> List[Optional[str]]:
    """Render all diagram configs via warm Node daemon (with one-shot fallback)."""
    if not configs or not is_available():
        return [None] * len(configs)

    warm_result = _DAEMON.render(configs)
    if warm_result is not None:
        return warm_result

    payload = json.dumps(configs, ensure_ascii=False)
    try:
        proc = subprocess.run(
            ["node", _BRIDGE_JS],
            input=payload,
            text=True,
            capture_output=True,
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

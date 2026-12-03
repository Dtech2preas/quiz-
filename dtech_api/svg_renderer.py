"""Batched Node.js SVG renderer wrapping ``dtech_diagrams.js``."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional


_HERE = os.path.dirname(os.path.abspath(__file__))
_BRIDGE_JS = os.path.join(_HERE, "render_svg.js")


def is_available() -> bool:
    return shutil.which("node") is not None and os.path.isfile(_BRIDGE_JS)


def render_diagrams_batch(
    configs: List[Optional[Dict[str, Any]]],
) -> List[Optional[str]]:
    """Render all diagram configs in one Node.js call, preserving list length."""
    if not configs or not is_available():
        return [None] * len(configs)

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

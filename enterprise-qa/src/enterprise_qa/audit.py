from __future__ import annotations

import sys
from typing import Any

_verbose = False


def set_verbose(enabled: bool) -> None:
    global _verbose
    _verbose = enabled


def log_step(step: str, **details: Any) -> None:
    if not _verbose:
        return
    parts = " ".join(f"{k}={v!r}" for k, v in details.items())
    print(f"[audit] {step} {parts}".strip(), file=sys.stderr)

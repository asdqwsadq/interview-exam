from __future__ import annotations

import re

SQL_INJECTION_PATTERNS = [
    re.compile(r"\bSELECT\b", re.I),
    re.compile(r"\bINSERT\b", re.I),
    re.compile(r"\bUPDATE\b", re.I),
    re.compile(r"\bDELETE\b", re.I),
    re.compile(r"\bDROP\b", re.I),
    re.compile(r"\bUNION\b", re.I),
    re.compile(r"';"),
    re.compile(r"--"),
    re.compile(r"\bOR\b\s+['\"]?\d+['\"]?\s*=\s*['\"]?\d+", re.I),
    re.compile(r"['\"]\s*=\s*['\"]"),
]


def is_blocked(question: str) -> bool:
    stripped = question.strip()
    if not stripped:
        return False
    for pattern in SQL_INJECTION_PATTERNS:
        if pattern.search(stripped):
            return True
    return False

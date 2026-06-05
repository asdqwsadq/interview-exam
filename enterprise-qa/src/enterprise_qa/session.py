from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto


class FollowUpKind(Enum):
    PROMOTION = auto()
    EMPLOYEE_ATTR = auto()


@dataclass
class SessionContext:
    last_intent: FollowUpKind | None = None
    last_employee_name: str | None = None
    last_attr: str | None = None


_default_session = SessionContext()


def get_session() -> SessionContext:
    return _default_session


def reset_session() -> None:
    global _default_session
    _default_session = SessionContext()


def apply_follow_up(question: str, session: SessionContext) -> tuple[str, SessionContext] | None:
    if not re_follow_up(question):
        return None
    name = extract_name_from_follow_up(question)
    if not name:
        return None
    if session.last_intent == FollowUpKind.PROMOTION:
        return f"{name}符合 P5 晋升 P6 条件吗？", session
    if session.last_intent == FollowUpKind.EMPLOYEE_ATTR and session.last_attr:
        attr_map = {
            "department": "部门",
            "email": "邮箱",
            "manager": "上级",
        }
        label = attr_map.get(session.last_attr, "部门")
        return f"{name}的{label}是什么？", session
    return None


def re_follow_up(question: str) -> bool:
    import re

    return bool(re.search(r"^(那|那么|另外)", question) or re.search(r"呢[？?]?$", question))


def extract_name_from_follow_up(question: str) -> str | None:
    from enterprise_qa.router import EMPLOYEE_NAMES

    for name in EMPLOYEE_NAMES:
        if name in question:
            return name
    return None

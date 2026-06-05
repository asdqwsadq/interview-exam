from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


@dataclass
class Source:
    kind: Literal["db", "kb"]
    ref: str


@dataclass
class ConditionCheck:
    name: str
    required: str
    actual: str
    passed: bool


@dataclass
class PromotionResult:
    employee_name: str
    from_level: str
    to_level: str
    eligible: bool
    checks: list[ConditionCheck] = field(default_factory=list)


@dataclass
class Answer:
    text: str
    sources: list[Source] = field(default_factory=list)
    blocked: bool = False
    needs_clarification: bool = False

    @property
    def full_text(self) -> str:
        if not self.sources:
            return self.text
        refs = " + ".join(s.ref for s in self.sources)
        return f"{self.text.rstrip()}\n\n> 来源：{refs}"

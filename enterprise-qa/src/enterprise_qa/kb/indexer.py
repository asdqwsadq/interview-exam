from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Chunk:
    file_path: str
    heading: str
    content: str
    priority: int

    @property
    def source_ref(self) -> str:
        if self.heading:
            return f"{self.file_path} §{self.heading}"
        return self.file_path


DOC_PRIORITY: dict[str, int] = {
    "system_faq.md": 12,
    "hr_policies.md": 10,
    "promotion_rules.md": 10,
    "finance_rules.md": 10,
    "tech_docs.md": 8,
    "faq.md": 5,
}


def _priority_for(path: Path, kb_root: Path) -> int:
    rel = path.relative_to(kb_root)
    name = rel.parts[0] if len(rel.parts) == 1 else str(rel)
    if name.startswith("meeting_notes"):
        return 3
    return DOC_PRIORITY.get(path.name, 4)


def _split_chunks(text: str, file_path: str, priority: int) -> list[Chunk]:
    chunks: list[Chunk] = []
    current_heading = ""
    buffer: list[str] = []

    def flush() -> None:
        if buffer and current_heading:
            chunks.append(
                Chunk(
                    file_path=file_path,
                    heading=current_heading,
                    content="\n".join(buffer).strip(),
                    priority=priority,
                )
            )

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            buffer = []
            current_heading = line[3:].strip()
            buffer.append(line)
        elif line.startswith("### "):
            flush()
            sub = line[4:].strip()
            current_heading = f"{current_heading} > {sub}" if current_heading else sub
            buffer = [line]
        else:
            buffer.append(line)
    flush()
    return [c for c in chunks if c.content]


def build_index(kb_root: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    if not kb_root.exists():
        return chunks
    for path in sorted(kb_root.rglob("*.md")):
        rel = path.relative_to(kb_root).as_posix()
        priority = _priority_for(path, kb_root)
        text = path.read_text(encoding="utf-8")
        chunks.extend(_split_chunks(text, rel, priority))
    return chunks


def tokenize(text: str) -> set[str]:
    tokens = set(re.findall(r"[\u4e00-\u9fff]{1,8}|[a-zA-Z0-9_]+", text.lower()))
    bigrams = re.findall(r"[\u4e00-\u9fff]{2}", text)
    tokens.update(bigrams)
    return tokens

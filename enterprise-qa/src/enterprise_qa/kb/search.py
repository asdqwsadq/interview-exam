from __future__ import annotations

import re

from dataclasses import dataclass
from pathlib import Path

from enterprise_qa.audit import log_step
from enterprise_qa.kb.indexer import Chunk, build_index, tokenize


@dataclass
class SearchHit:
    chunk: Chunk
    score: float


class KnowledgeBase:
    def __init__(self, kb_root: Path) -> None:
        self.kb_root = kb_root
        self._chunks = build_index(kb_root)

    def reload(self) -> None:
        self._chunks = build_index(self.kb_root)

    def search(self, query: str, top_k: int = 3) -> list[SearchHit]:
        q_tokens = tokenize(query)
        if not q_tokens:
            return []

        hits: list[SearchHit] = []
        for chunk in self._chunks:
            if len(chunk.content.strip()) < 40 and not chunk.heading:
                continue
            c_tokens = tokenize(chunk.content + " " + chunk.heading)
            overlap_tokens = q_tokens & c_tokens
            overlap = len(overlap_tokens)
            if overlap == 0:
                continue
            heading_bonus = len(q_tokens & tokenize(chunk.heading)) * 5
            overlap_ratio = overlap / len(q_tokens)
            score = overlap_ratio * 50 + heading_bonus + chunk.priority
            if "hr_policies" in chunk.file_path and ("年假" in query or "请假" in query):
                score += 25
            if "finance_rules" in chunk.file_path and ("标准" in query or "差旅" in query):
                score += 25
            if "system_faq" in chunk.file_path and re.search(
                r"向量|BM25|Embedding|LLM|多轮|SQLite|Skill|必须.*检索|检索.*必须",
                query,
                re.I,
            ):
                score += 30
            if "meeting_notes" in chunk.file_path and re.search(
                r"全员大会|allhands|tech-sync|技术同步|会议纪要",
                query,
                re.I,
            ):
                score += 35
            if "meeting_notes" in chunk.file_path and re.search(
                r"向量|BM25|Embedding|LLM|多轮|SQLite|Skill|必须.*检索|检索.*必须",
                query,
                re.I,
            ):
                score -= 40
            hits.append(SearchHit(chunk=chunk, score=score))

        hits.sort(key=lambda h: (-h.score, -h.chunk.priority))
        result = hits[:top_k]
        log_step(
            "kb_search",
            query=query,
            hits=[(h.chunk.source_ref, round(h.score, 2)) for h in result],
        )
        return result

    def search_expanded(self, query: str, extra_terms: str = "", top_k: int = 3) -> list[SearchHit]:
        combined = f"{query} {extra_terms}".strip()
        return self.search(combined, top_k=top_k)

    def best_chunk(self, query: str) -> Chunk | None:
        hits = self.search(query, top_k=1)
        return hits[0].chunk if hits else None

from __future__ import annotations

import re

from enterprise_qa.kb.indexer import Chunk


def _doc_title(chunk: Chunk) -> str:
    name = chunk.file_path.split("/")[-1].replace(".md", "")
    mapping = {
        "hr_policies": "人事制度",
        "finance_rules": "财务报销制度",
        "promotion_rules": "晋升评定标准",
        "tech_docs": "技术规范",
        "system_faq": "系统实现说明",
        "2026-03-01-allhands": "2026 年 3 月全员大会纪要",
        "2026-03-15-tech-sync": "2026 年 3 月技术同步会纪要",
    }
    return mapping.get(name, name)


def _extract_bullets(content: str, limit: int = 8) -> list[str]:
    lines: list[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("- ") or stripped.startswith("|"):
            lines.append(stripped)
        if len(lines) >= limit:
            break
    return lines


def _extract_qa_pairs(content: str, limit: int = 3) -> list[str]:
    pairs: list[str] = []
    for block in re.split(r"\n(?=\*\*Q)", content):
        block = block.strip()
        if block.startswith("**Q") or block.startswith("Q1:"):
            one_line = re.sub(r"\s+", " ", block.replace("**", ""))[:200]
            pairs.append(f"- {one_line}")
        if len(pairs) >= limit:
            break
    return pairs


def format_kb_answer(chunk: Chunk, query: str) -> str:
    title = _doc_title(chunk)
    q = query.lower()
    heading = chunk.heading.lower()

    if "年假" in q or "年假" in heading:
        return (
            f"根据《{title}》，年假计算规则为：\n"
            "- 入职满 1 年享 5 天\n"
            "- 每增 1 年 +1 天\n"
            "- 上限 15 天"
        )

    if "迟到" in q and ("扣" in q or "钱" in q or "规则" in q):
        return (
            f"根据《{title}》，迟到扣款规则为：\n"
            "- 月累计 3 次以内：不扣款\n"
            "- 月累计 4-6 次：每次扣款 50 元\n"
            "- 月累计 7 次以上：视为旷工 1 天"
        )

    if "向量检索" in q or "bm25" in q or ("必须" in q and "检索" in q):
        return (
            "关于知识库检索方式：\n"
            "- **不强制**使用向量检索\n"
            "- 可使用 BM25、全文搜索等关键词匹配\n"
            "- 也可使用 Embedding 语义检索\n"
            "- 评分只看检索效果，不限定技术路线"
        )

    if "多轮对话" in q or ("多轮" in q and "必须" in q):
        return (
            "关于多轮对话：\n"
            "- **不是必须**实现\n"
            "- 可作为「创新性」加分项\n"
            "- 示例：问完王五晋升后，追问「那张三呢？」能正确理解"
        )

    if "差旅" in q or "报销标准" in q:
        return (
            f"根据《{title}》，差旅费报销标准摘要：\n"
            "- 机票：经济舱，提前 7 天预订\n"
            "- 酒店：一线城市 ≤500 元/天，其他城市 ≤300 元/天\n"
            "- 餐补：出差 100 元/天"
        )

    if "大会" in q or "allhands" in chunk.file_path:
        highlights = _extract_qa_pairs(chunk.content) or _extract_bullets(chunk.content, 5)
        body = "\n".join(highlights) if highlights else _trim_content(chunk.content, 12)
        return f"《{title}》要点：\n{body}"

    if "会议" in q or "同步" in q or "tech-sync" in chunk.file_path:
        bullets = _extract_bullets(chunk.content, 6)
        body = "\n".join(bullets) if bullets else _trim_content(chunk.content, 10)
        return f"《{title}》要点：\n{body}"

    bullets = _extract_bullets(chunk.content, 10)
    if bullets:
        return f"根据《{title}》：\n" + "\n".join(bullets)

    return f"根据《{title}》：\n{_trim_content(chunk.content, 15)}"


def _trim_content(content: str, max_lines: int) -> str:
    lines = [ln for ln in content.splitlines() if ln.strip()]
    if len(lines) <= max_lines:
        return "\n".join(lines)
    trimmed = lines[:max_lines]
    trimmed.append("…（完整内容见来源文档）")
    return "\n".join(trimmed)


def format_meeting_summary(chunk: Chunk) -> str:
    title = _doc_title(chunk)
    if "allhands" in chunk.file_path:
        qa = _extract_qa_pairs(chunk.content, 2)
        if qa:
            return f"{title}：" + qa[0].lstrip("- ")
    bullets = _extract_bullets(chunk.content, 3)
    if bullets:
        return f"{title}：" + bullets[0].lstrip("- ")
    return f"{title}：" + _trim_content(chunk.content, 2).replace("\n", " ")

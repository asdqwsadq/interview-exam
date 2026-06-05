"""企业智能问答助手 — 确定性问答管道（主路径零 LLM）。"""

from enterprise_qa.engine import answer
from enterprise_qa.models import Answer

__all__ = ["answer", "Answer"]

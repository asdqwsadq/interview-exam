# Enterprise QA — 企业智能问答助手

笔试题实现：SQLite + Markdown 知识库 + Cursor Skill + Web 测试界面。

## 快速验证（面试官请跑这条）

```bash
bash scripts/verify_submission.sh
```

## 一键启动 Web 测试

```bash
chmod +x start.sh
./start.sh
```

浏览器访问 http://127.0.0.1:8765

## Skill 触发

路径：`.cursor/skills/enterprise-qa/SKILL.md`

```
/enterprise-qa "张三的部门是什么？"
/enterprise-qa "王五符合 P5 晋升 P6 条件吗？"
```

## 目录结构

| 路径 | 说明 |
|------|------|
| `enterprise-qa/` | Python 实现、pytest、Web API |
| `enterprise-qa-data/` | SQLite 数据库 + knowledge/ |
| `.cursor/skills/enterprise-qa/` | Cursor Skill |
| `scripts/` | 验收与启动脚本 |

## 环境要求

- Python 3.10+
- 依赖见 `enterprise-qa/requirements.txt`

## 测试

```bash
cd enterprise-qa
pip install -r requirements.txt
PYTHONPATH=src pytest tests/ -v --cov=src/enterprise_qa --cov-fail-under=88
```

固定上下文日期：**2026-03-27**（Asia/Shanghai）。

## 设计要点

- 主路径零 LLM，事实答案 100% 来自 DB/KB
- Named Query 白名单 + 参数化 SQL
- 知识库章节检索 + 文档优先级
- T01–T12 及追加题自动化测试覆盖

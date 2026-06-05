---
name: enterprise-qa
description: >-
  企业智能问答助手。查询员工信息、项目、考勤、绩效、晋升条件及人事/财务/技术制度。
  Use when the user asks about 年假、晋升、迟到、报销、项目、员工部门邮箱上级、
  会议纪要，或使用 /enterprise-qa、/qa、@enterprise。
---

# Enterprise QA

企业内智能问答 Skill。事实性答案 **100% 来自 SQLite + Markdown 知识库**（主路径零 LLM）。

## 固定上下文

- **当前日期**：2026-03-27（Asia/Shanghai）
- **数据库**：`enterprise-qa-data/enterprise.db`
- **知识库**：`enterprise-qa-data/knowledge/`

## 执行步骤

1. 从用户消息提取问题（去掉 `/enterprise-qa`、`/qa` 等前缀）
2. 在仓库根目录运行：

```bash
cd enterprise-qa && python -m enterprise_qa "用户的问题"
```

3. **原样呈现 CLI 输出**（含 `> 来源：` 引用块），不要篡改数字或结论
4. 若需调试路由，加 `--verbose` 查看 audit log

## 多轮对话

支持简短追问（如先问王五晋升，再问「那张三呢？」）。会话上下文由 CLI 进程维护；新话题前可运行：

```bash
python -m enterprise_qa --reset-session "新问题"
```

## 禁止

- 不要自行编造 DB/KB 中不存在的数据
- 不要将用户输入拼接到 SQL
- 不要跳过来源标注

## 配置

```bash
export ENTERPRISE_QA_DB_PATH="../enterprise-qa-data/enterprise.db"
export ENTERPRISE_QA_KB_PATH="../enterprise-qa-data/knowledge"
```

## 测试

```bash
cd enterprise-qa && pytest tests/ -v --cov=src/enterprise_qa --cov-fail-under=80
```

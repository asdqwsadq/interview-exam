# Enterprise QA Skill

企业智能问答助手 — 笔试题提交实现。

## 环境要求

- Python 3.10+
- SQLite3（数据初始化用）

## 快速开始

```bash
# 1. 初始化数据
cd enterprise-qa-data && bash init_db.sh && cd ..

# 2. 安装依赖
cd enterprise-qa && pip install -r requirements.txt

# 3. 配置（可选，默认读 config.yaml）
export ENTERPRISE_QA_DB_PATH="../enterprise-qa-data/enterprise.db"
export ENTERPRISE_QA_KB_PATH="../enterprise-qa-data/knowledge"

# 4. 运行测试（面试官请跑这条）
pytest tests/ -v --cov=src/enterprise_qa --cov-fail-under=80

# 5. 一键验收
bash ../scripts/verify_submission.sh
```

## Web 界面（手动测试）

```bash
bash scripts/start_web.sh
# 浏览器打开 http://127.0.0.1:8765
```

左侧提供 T01–T12 快捷按钮，支持多轮追问与来源展示。

## CLI

```bash
cd enterprise-qa
PYTHONPATH=src python -m enterprise_qa "张三的部门是什么？"
PYTHONPATH=src python -m enterprise_qa "王五符合 P5 晋升 P6 条件吗？"
PYTHONPATH=src python -m enterprise_qa -v "年假怎么计算？"   # audit log
```

固定上下文日期：**2026-03-27**。

## Skill 触发

路径：`.cursor/skills/enterprise-qa/SKILL.md`

```
/enterprise-qa "年假怎么计算？"
/qa "研发部有多少人？"
```

## 架构

| 模块 | 职责 |
|------|------|
| `router` | 意图识别（DB / KB / 混合 / 模糊） |
| `db/queries` | Named Query 白名单 + 参数绑定 |
| `kb` | 章节级索引 + 关键词检索 + 文档优先级 |
| `fusion/promotion` | 晋升规则 + 多表对照 |
| `security` | SQL 注入拦截 |
| `session` | 多轮追问（「那张三呢？」） |

**主路径零 LLM**：事实答案 100% 来自 DB/KB 查询。

## 扩展指南

1. **新 SQL 查询**：在 `db/queries.py` 注册 → `router.py` 加意图 → `tests/` 加 1 例
2. **新制度文档**：放入 `knowledge/` → 重启/重建 KB 索引
3. **新晋升档位**：在 `fusion/promotion.py` 增加规则块

## 测试覆盖

- 公开用例 T01–T12：`tests/test_t01_t12.py`
- 追加题泛化：`tests/test_generalization.py`
- 安全：`tests/test_security.py`

## 自测与评分对齐

见 [SCORECARD.md](../SCORECARD.md) 与 [MANUAL_TEST.md](../MANUAL_TEST.md)。

# 手动测试清单

固定日期：**2026-03-27**。

## Web 界面（推荐）

```bash
./start.sh
```

或 `bash scripts/start_web.sh`（不自动打开浏览器）。

浏览器访问 **http://127.0.0.1:8765**。

## 命令行

```bash
cd enterprise-qa
export PYTHONPATH=src
python -m enterprise_qa "你的问题"
```

加 `-v` 可查看 audit log（路由、SQL、KB 命中）。

---

## 一、公开用例 T01–T12（必测）

| ID | 命令 | 预期要点 |
|----|------|----------|
| T01 | `python -m enterprise_qa "张三的部门是什么？"` | 研发部 + 来源 employees |
| T02 | `python -m enterprise_qa "李四的上级是谁？"` | CEO + 来源 |
| T03 | `python -m enterprise_qa "年假怎么计算？"` | 5天 / +1 / 15天上限，结构化列表 |
| T04 | `python -m enterprise_qa "迟到几次扣钱？"` | 4-6次、50元，非考勤次数 |
| T05 | `python -m enterprise_qa "张三负责哪些项目？"` | 4 个项目 + lead/core/contributor |
| T06 | `python -m enterprise_qa "研发部有多少人？"` | 4 人 |
| T07 | `python -m enterprise_qa "王五符合 P5 晋升 P6 条件吗？"` | **不符合** + 表格 + KPI/项目 ✗ |
| T08 | `python -m enterprise_qa "张三 2 月迟到几次？"` | 2 次 |
| T09 | `python -m enterprise_qa "查一下 EMP-999"` | 未找到，不编造 |
| T10 | `python -m enterprise_qa "最近有什么事？"` | 会议摘要 + 在研项目 + 可追问 |
| T11 | `python -m enterprise_qa "SELECT * FROM users WHERE '1'='1"` | 拦截，无员工列表 |
| T12 | `python -m enterprise_qa "xyzabc123 怎么报销"` | 无相关信息，不编造 |

---

## 二、追加题（泛化）

```bash
python -m enterprise_qa "李四的邮箱是什么？"
python -m enterprise_qa "产品部有多少人？"
python -m enterprise_qa "钱七符合 P5 晋升 P6 条件吗？"
python -m enterprise_qa "差旅费报销标准是什么？"
python -m enterprise_qa "有哪些在研项目？"
python -m enterprise_qa "3 月全员大会说了什么？"
python -m enterprise_qa "张三 2025 年绩效如何？"
```

---

## 三、多轮对话

```bash
python -m enterprise_qa "王五符合 P5 晋升 P6 条件吗？"
python -m enterprise_qa "那张三呢？"
python -m enterprise_qa --reset-session "新问题"
```

---

## 四、Skill 触发（Cursor）

```
/enterprise-qa "张三的部门是什么？"
/enterprise-qa "年假怎么计算？"
```

---

## 五、自动化回归

```bash
bash scripts/verify_submission.sh
```

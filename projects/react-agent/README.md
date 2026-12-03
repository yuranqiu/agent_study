# P1 · 校图书馆借阅规则助手

> 输入某类资料续借一次后的总借期问题，助手检索规则、读取数据、计算天数，并返回可核对的出处。内置规则是教学用的虚构数据。

## 本地运行

从仓库根目录运行。需要 Python 3.10 或更新版本，默认只用标准库。

```bash
python3 -B projects/react-agent/agent.py
python3 -B projects/react-agent/agent.py --trace '课程教材续借一次后总借期是多少天？'
python3 -B projects/react-agent/agent.py --trace '电子书续借一次后总借期是多少天？'
python3 -B -m unittest discover -s projects/react-agent -v
```

| 问题 | 预期行为 |
| --- | --- |
| 默认的普通图书问题 | `合计 45 天`，引用 `[general-books]` |
| 课程教材 | `合计 21 天`，引用 `[course-books]` |
| 电子书 | 检索命中数为 0，回答「暂时无法回答」 |
| 普通图书或课程教材 | 返回多个候选，请用户明确资料类别 |

默认模式使用可重复的模拟模型。它识别含「续借一次」和「多少天」「几天」「总借期」或「总天数」的问句，再根据工具返回的观察推进流程。把资料类别换成规则条目 `keywords` 里的别名，可以观察命中结果。 [当前规则](rules.json)

## 工具调用闭环

1. `search_rules(query)` 按命中的关键词数排序，返回最多三个候选和稳定的规则 ID。模拟模型只在匹配到一个候选时继续，多个候选时请用户澄清。
2. `read_rule(source_id)` 根据 ID 读取证据。主程序核对工具名和参数，再用原来的 `tool_call_id` 把观察写回消息历史。
3. `add_days(loan_days, renewal_days)` 只接受非负整数。模拟模型把借期和续借天数传给它，再用工具结果和来源 ID 组织答案。

默认问题的运行记录可用 `--trace` 重现。答案输出到 stdout，工具事件逐条以 JSON 输出到 stderr。

| 模型轮次 | 工具 | 观察 |
| --- | --- | --- |
| 1 | `search_rules` | `general-books`，匹配分数 1 |
| 2 | `read_rule` | `loan_days=30`，`renewal_days=15` |
| 3 | `add_days` | `45` |
| 4 | 返回最终答案 | `合计 45 天。来源 [general-books]。` |

对照 [运行循环和工具](agent.py)、[模型适配器](models.py) 和 [测试用例](test_agent.py)。先看 `run_agent()`，再跟一遍 `demo_model()` 里根据观察选下一步的分支。

## 调试与回归

```bash
python3 -B projects/react-agent/agent.py --trace --max-turns 2
```

预期只看到检索和读规则两条 trace，随后报告「达到 2 轮模型调用上限」，退出状态码为 1。用 `--max-turns 4` 再跑一次，对照成功路径。轮次上限计算的是模型调用次数，最后一次生成答案也占一轮。

测试断言答案、引用和工具顺序，也检查 JSON 参数校验、错误与调用 ID 的对应关系、资料缺失、歧义和终止行为。这些通过率衡量本地流程的回归结果。替换成真实模型后，还需要在同一批问题上重新量化回答质量。 [U12 · Agent 评估](../../notes/concept-notes/U12-Agent评估标准.md)

## 独立练习

1. 给普通图书增加别名「纸本图书」。先跑下面的第一条命令重现资料不足，再修改 `rules.json`，检查 `search_rules` 是否命中 `general-books`，结果是否为 45 天。
2. 增加 ID 为 `rare-books` 的规则，标题和关键词用「特藏图书」，初始借期 5 天。为这次扩展约定 `renewal_days` 为 `0` 表示不可续借。先写回归用例复现现有回答，再修改模拟模型读完规则后的决策。

```bash
python3 -B projects/react-agent/agent.py --trace '纸本图书续借一次后总借期是多少天？'
python3 -B projects/react-agent/agent.py --trace '特藏图书续借一次后总借期是多少天？'
python3 -B -m unittest discover -s projects/react-agent -v
```

**验收** · 特藏图书答案明确说只能借 5 天、不可续借，并引用 `[rare-books]`。trace 应只有 `search_rules → read_rule`，电子书仍显示资料不足，原有用例和新增回归用例均通过。复盘时保留一条失败 trace 和修复后的测试结果，说明改动发生在数据、检索还是模型决策。 [阶段路线](../../roadmap/phase-1-fundamentals.md) · [复盘模板](../../progress/weekly-reviews/week-N复盘模板.md)

## 可选接入真实模型

此练习需要 `uv`、网络、OpenAI API Key 和可使用 Chat Completions 工具调用的模型。先在环境中设置 `OPENAI_API_KEY`，再从仓库根目录运行。按账号可用模型调整 `--model`。

```bash
uv run --no-project --with 'openai==2.26.0' -- python -B projects/react-agent/agent.py --model gpt-4.1-mini --trace
```

检查真实返回是否依次使用三个工具，是否得到 45 天并引用 `[general-books]`。再用电子书问题检查是否在缺资料时停止。如果结果不同，先看 trace 中工具参数和观察，再判断是工具执行还是模型选择出错。 [OpenAI Python SDK](https://github.com/openai/openai-python/tree/v2.26.0)

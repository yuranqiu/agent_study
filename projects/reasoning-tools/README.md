# P5 · Reasoning + Tool Use Agent

> 比较两类资料续借后的到期日。先观察模型何时取数，再检查路由和多次采样怎样影响答案、轮次和延迟。

[项目索引](../README.md) · [U24 · Reasoning Model](../../notes/concept-notes/U24-ReasoningModel.md) · [U6 · Tool Use](../../notes/concept-notes/U6-ToolUse与FunctionCalling.md) · [U28 · 推理部署](../../notes/concept-notes/U28-LLMInference.md)

## 本地参考实现

在仓库根目录运行，使用 Python 3.10 或更新版本。[题目](cases.json) 给出允许使用的规则 ID，工具从 [P1 的规则](../react-agent/rules.json) 取数。默认用可复现的模拟模型；题目里的 `demo_offsets` 给样本注入误差。

```bash
python3 -B projects/reasoning-tools/reasoning.py single --trace
python3 -B projects/reasoning-tools/reasoning.py compare --trace
python3 -B projects/reasoning-tools/reasoning.py split --trace
python3 -B projects/reasoning-tools/reasoning.py compare --max-turns 2
python3 -B -m unittest discover -s projects/reasoning-tools -v
```

| 题目 | 路由与预期结果 |
| --- | --- |
| `single` | `fast`，配置 `low`，1 次采样，`course-books` 总借期 21 天 |
| `compare` | `reasoning`，配置 `medium`，3 次采样，工具返回 45 和 21 天。`course-books` 先到期，相差 24 天，票数 `2:1` |
| `split` | 相差 23、24、25 天各一票，`no_consensus`，无 `answer`，退出码 `1` |
| `compare --max-turns 2` | 每个样本用完两轮后还未生成答案，0 张有效票，退出码 `1` |

[实现](reasoning.py) 用题目中规则 ID 的数量选择路由。每个样本从空会话开始，读齐所需规则后才可提交 `source_id` 和 `days`。相同二元组得票超过计划采样数的一半才输出答案。`--trace` 显示工具调用、回填 ID、观察和投票。默认 `compare` 有 9 轮模拟模型调用、6 次工具调用；`elapsed_ms` 来自本次实测，`provider_usage` 为 `null`。 [测试](test_reasoning.py)

## 独立练习

1. 复制 `compare` 为 `wrong-majority`，将 `demo_offsets` 改为 `[1, 1, 0]`。先确认输出会以两票采纳 25 天，而工具证据的差值为 24 天。
2. 给采样增加算术验证，核对备选答案与读到的总借期。加入回归断言，两张错误票无效，一张正确票未过计划采样数的一半，输出 `no_consensus`。再改用三个正确样本，确认可以返回 24 天。
3. 对同一题记录 1 次与 3 次采样的实际调用数、通过率和延迟，说明增加样本在哪种错误分布下有帮助。

## 可选接入真实推理模型

需要 `uv`、网络、`OPENAI_API_KEY` 和支持 `reasoning_effort`、工具调用的 OpenAI 模型。默认单资料使用 `gpt-5-mini`，比较题使用 `gpt-5`。可用 `--fast-model`、`--reasoning-model` 按账号可用模型替换。每个请求最多 1,800 个 completion tokens，每个样本默认最多四轮。

```bash
uv run --no-project --python 3.12 --with 'openai==2.26.0' -- python -B projects/reasoning-tools/reasoning.py single --online --trace
uv run --no-project --python 3.12 --with 'openai==2.26.0' -- python -B projects/reasoning-tools/reasoning.py compare --online --trace
```

对照两条路径的工具观察与答案，记录实际票数、耗时和 `provider_usage`。响应有计量时记录 input、output 和可用的 cached input、reasoning tokens。估算费用时用所选模型费率并按缓存规则计价，reasoning tokens 已计入 output tokens。AIME 正确率和 GPT-4o 成本基线属于完整项目，用独立题集和真实模型同口径评估。 [OpenAI Python SDK](https://github.com/openai/openai-python/tree/v2.26.0) · [U24 · 推理预算与路由](../../notes/concept-notes/U24-ReasoningModel.md)

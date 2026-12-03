# U6 · Tool Use 与 Function Calling

> **核心问题**：模型怎么调用外部工具？
> **预计学时**：5h
> **对应 Phase** · [Phase 1 · 基础夯实](../../roadmap/phase-1-fundamentals.md)
>
> **动手入口** · 用校图书馆借阅规则助手观察工具的注册、调度和结果回填。 [P1 · 校图书馆借阅规则助手](../../projects/react-agent/README.md)

---

## 学习目标（Gate 检验）

1. 能写出符合 OpenAI Function Calling 格式的 Tool Definition
2. 能解释 OpenAI Function Calling 和 Claude Tool Use 的异同
3. 能实现一个多 Tool 调用的完整链路（带依赖处理）
4. 能说出 Tool Choice 策略的适用场景

---

## 1. Tool Definition 格式

### OpenAI Function Calling 格式

```json
{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "查询城市天气，返回温度和天气状况",
    "parameters": {
      "type": "object",
      "properties": {
        "city": {
          "type": "string",
          "description": "城市名称，如'北京'、'上海'"
        },
        "unit": {
          "type": "string",
          "enum": ["celsius", "fahrenheit"],
          "description": "温度单位，默认 celsius"
        }
      },
      "required": ["city"]
    }
  }
}
```

### Claude Tool Use 格式

```json
{
  "name": "get_weather",
  "description": "Queries the weather for a given city",
  "input_schema": {
    "type": "object",
    "properties": {
      "city": {
        "type": "string",
        "description": "City name"
      }
    },
    "required": ["city"]
  }
}
```

上面的 OpenAI 定义用于 Chat Completions。Responses API 使用展开的工具定义和输入项格式。使用哪种 API，就按该 API 的文档传递调用 ID 和回填结果。

### 核心异同

| 方面 | OpenAI | Claude |
|------|--------|--------|
| Schema 格式 | JSON Schema | JSON Schema（相同） |
| 参数包装 | `arguments` 是 JSON 字符串 | `input` 直接是对象 |
| Tool 选择策略 | `tool_choice` 控制强制/自动 | `tool_choice` 同 |
| 多 Tool 调用 | 同时返回多个 | 同时返回多个 |

---

## 2. Tool 执行循环

### 标准流程

```
用户问题 → LLM（带 Tool Definitions）→ 
    ├── 无 tool_call → 直接回答
    └── 有 tool_call → 执行 Tool（获取 Observation）→ 
        → 拼回消息 → LLM 继续推理 → 
            ├── 继续调 Tool
            └── 最终回答
```

### 带依赖的多 Tool 调用

一个 Tool 的输出可以作为另一个 Tool 的输入：

```
Action: search
Action Input: {"query": "北京今日天气"}
Observation: [网页摘要1, 网页摘要2, 网页摘要3]

Action: get_weather
Action Input: {"city": "北京"}
Observation: 晴，22°C
```

顺序依赖由运行循环体现。运行时先回填 `search` 的观察，模型下一轮看到证据后才能选择 `get_weather` 的参数。

---

## 3. Tool Choice 策略

### OpenAI 的 tool_choice

```python
# 方式 1：auto（默认）—— 让模型自己决定
tool_choice = "auto"

# 方式 2：强制使用某个 Tool
tool_choice = {"type": "function", "function": {"name": "get_weather"}}

# 方式 3：强制使用任一 Tool（但不是指定某个）
tool_choice = "required"
```

### 适用场景

| 策略 | 适用场景 |
|------|---------|
| `auto` | 通用场景，模型自由判断 |
| 强制某个 Tool | 已知需要特定 Tool（如确认用户意图时） |
| `required` | 每个回合必须调 Tool（用于强制使用工具的 Agent） |

### Claude 的 tool_choice

Claude 也有完全相同的选项：`auto`、`any`、`tool`，行为语义相同。

---

## 4. 多 Tool 调用策略

### 并行调用

当多个 Tool 之间没有依赖时，可以让 LLM 同时调用：

```python
# 第一次调用：模型选择多个无依赖的 Tool
tool_calls = [
    {"id": "call_1", "function": {"name": "get_weather", "arguments": '{"city": "北京"}'}},
    {"id": "call_2", "function": {"name": "get_weather", "arguments": '{"city": "上海"}'}},
]

# 并行执行（Python asyncio）
results = await asyncio.gather(
    get_weather("北京"),
    get_weather("上海"),
)
```

### 顺序依赖

当 Tool B 需要 Tool A 的输出时，必须等 A 执行完再调用 B。

### 失败处理

| 策略 | 处理方式 |
|------|---------|
| 重试 | Tool 执行失败，自动重试 1~2 次 |
| 返回错误 | Tool 返回错误消息，模型决定是否继续 |
| 降级 | Tool 不可用时，使用备用方案或告知用户 |

---

## 5. 实战：实现多 Tool 链路

在仓库根目录运行下面的命令，观察查找候选、读取规则和计算天数的三次调用。

```bash
python3 -B projects/react-agent/agent.py --trace
```

模型发出 `tool_calls` 后，运行时解析 `function.arguments` 中的 JSON，校验参数，再从注册表找实际执行函数。每个结果需要作为 `role: "tool"` 的消息回填，`tool_call_id` 必须与原调用相同。例如读规则的下一条消息可以是：

```json
{
  "role": "tool",
  "tool_call_id": "call_2",
  "content": "{\"ok\": true, \"data\": {\"id\": \"general-books\", \"loan_days\": 30, \"renewal_days\": 15}}"
}
```

下一轮模型能看到这条消息，才有 `add_days` 的两个参数。试着预测 `--max-turns 2` 会停在哪，再运行验证。在线版使用同一份工具定义和消息历史、经 SDK 发送 Chat Completions 请求。 [运行循环与工具注册](../../projects/react-agent/agent.py) · [可选接入真实模型](../../projects/react-agent/README.md#可选接入真实模型)

---

## 完成 Gate 检验

1. **Q1**：写出天气查询和数学计算两个 Tool 的完整 JSON Schema 定义。
2. **Q2**：OpenAI Function Calling 和 Claude Tool Use 的三个主要异同。
3. **Q3**：什么情况下需要用强制 Tool Choice（`tool_choice = "required"`）？
4. **Q4**：当 Tool B 需要 Tool A 的输出时，怎么实现顺序依赖？

---

## 练习清单

- [ ] 整理本地项目三个工具的 JSON Schema，预测哪类错误参数会被拒绝
- [ ] 运行 `--trace`，核对每次回填的 `tool_call_id` 和下一步输入
- [ ] 观察资料不足时为何只需要检索，无关问题为何可以跳过工具
- [ ] 可选：接入 OpenAI API，再用 `asyncio.gather` 练习调度两个无依赖的工具

---

## 关联资源

- [OpenAI Function Calling 文档](https://platform.openai.com/docs/guides/function-calling)
- [Claude Tool Use 文档](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview)
- [LangChain Tools](https://python.langchain.com/docs/concepts/tools/)

---

## 6. 与本仓库其他单元的关系

|关联单元|关系|
|---|---|
|U1 LLM 基础|Tool Calling 依赖 LLM 的函数调用能力，U1 的模型能力是基础|
|U3 Prompt 工程|Tool Definition 的 description 是 prompt 设计的一部分|
|U5 ReAct 范式|ReAct 的 Action 就是 Tool Call，U6 是 U5 的底层机制|
|U9 Multi-Agent|Multi-Agent 系统依赖 U6 的 Tool 定义和调用|
|U36 MCP 深入|MCP 是 Tool 调用的标准协议，U6 讲原理 U36 讲协议|

## 7. 高级 Tool Use 模式（生产必修）

### 7.1 并行 Tool 调用

当多个 Tool 之间**没有依赖**时，可以让 LLM 一次返回多个 tool_call，并行执行：

```python
import asyncio


# execute_tool 是由调用方传入的同步执行器，负责参数校验与工具调度
async def execute_independent_calls(tool_calls, execute_tool):
    return await asyncio.gather(*(
        asyncio.to_thread(execute_tool, call.function.name, call.function.arguments)
        for call in tool_calls
    ))
```

**适用场景**：同时查多个城市的天气 / 同时搜索多个关键词 / 批量文件操作

### 7.2 Tool 结果缓存

相同的 tool call 参数 + 相同的输入 → 应该返回缓存的结果：

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_weather(city: str, date: str) -> str:
    return get_weather(city, date)
```

**注意**：缓存 TTL 很重要——天气数据会过时，用 `functools.cached_property` + TTL 更安全

### 7.3 Tool 描述优化

Tool 的 `description` 字段直接影响模型的选择准确率：

|写法|问题|改进|
|---|---|---|
|'查询天气'|太泛，模型不知道何时调用|'查询指定城市未来 24 小时的天气，返回温度和天气状况。输入：城市名称（中文）。'|
|'计算'|不明确|'执行数学表达式计算，支持四则运算。输入：表达式字符串，如 "(2+3)*4"'|

**原则**：description 要包含 **when_to_use** + **input_format** + **output_format**
*最后更新：2026-05-26*
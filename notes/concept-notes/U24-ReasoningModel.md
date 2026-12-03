# U24 · Reasoning Model / Test-time Compute（推理模型与测试时计算）

> **核心问题**：为什么 OpenAI o1/o3、DeepSeek R1、Gemini 2.0 Thinking 这类"推理模型"突然改变了 Agent 设计的范式？Agent 工程师该怎么用它们？
> **预计学时**：5h
> **对应 Phase**：Phase 2 / Phase 3
> **状态**：核心前沿（2024-09 OpenAI o1 发布后行业范式转折）

---

## 1. 什么是 Reasoning Model

**Reasoning Model**（推理模型，也叫 Thinking Model）是 2024-09 OpenAI 发布 o1 时正式命名的一类新型 LLM：

> "We trained [o1] to think before it answers. It produces a long internal chain of thought before responding to the user."
> —— OpenAI o1 System Card

**核心特征**：
- 在回答用户之前，先生成一段**长的内部 chain of thought**（推理链）
- 推理时**使用大量 test-time compute**（更多 token，更多思考步骤）
- 在部分数学、代码、科学等基准上取得改进，实际收益随任务、模型和预算变化
- 不同接口可返回答案、推理摘要或推理字段，外部验证应依赖结果和工具证据

代表模型：
- **OpenAI o1 / o3 / o3-mini / o4-mini**
- **DeepSeek R1**（开源，2025-01）
- **Gemini 2.0 Flash Thinking / 2.5 Pro Thinking**
- **Claude 3.7 Sonnet with extended thinking**（Anthropic）
- **Qwen QwQ / Qwen3 系列**
- **Kimi K1.5**

---

## 2. 为什么这是 2025-2026 的范式转折

### 2.1 Test-Time Compute Scaling Law

传统 LLM 优化的两个杠杆：
- **Pre-training compute**（更多训练数据 + 更多参数）
- **Training-time compute**（更多 RLHF / post-training）

Reasoning Model 引入了**第三个杠杆**：
- **Test-time compute**（推理时用更多 token 思考）

o1 报告中的若干基准显示更多推理预算可以提升该配置的总体成绩。单个样本仍可能随着预算增加而变错。评估需同时记录准确率、延迟和费用。 [Learning to Reason with LLMs](https://openai.com/index/learning-to-reason-with-llms/)

### 2.2 对 Agent 设计的影响

可以把复杂决策交给推理预算较高的模型，同时由外部循环继续处理取证、工具观察、权限和停止条件。记录生成和工具的轮次，用 trace 检查增加计算后是否真正减少了无效动作。

### 2.3 实际影响

- 比较代码修复成绩时固定 SWE-bench 子集、harness、工具与预算。
- 数学或科学结果注明基准版本、采样次数、判分方式和分母。
- 在多步任务里检查后续动作是否还有未取到的证据、需补的权限或外部状态。

---

## 3. Reasoning Model 怎么用

### 3.1 OpenAI o1/o3 API 历史示例

这一节的型号、SDK 和配置需要按当前可用版本核对。以下片段用于阅读接口形状。

```python
from openai import OpenAI
client = OpenAI()

# 请求较低推理预算（支持的模型才接受这个设置）
response = client.chat.completions.create(
    model="o3-mini",
    messages=[{"role": "user", "content": "解这道数学题：..."}],
    reasoning_effort="low",  # low / medium / high
)

# 请求较高推理预算，效果通过固定样本对照
response = client.chat.completions.create(
    model="o1",
    messages=[{"role": "user", "content": "..."}],
    reasoning_effort="high",
)
```

`reasoning_effort` 表达供应商特定的推理设置。搜索、重复采样与工具调用也会消耗测试时计算。

### 3.2 DeepSeek R1 实战

```python
# DeepSeek R1 是开源的，可以自部署
import requests

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "model": "deepseek-reasoner",
        "messages": [
            {"role": "user", "content": "用动态规划解这道题..."}
        ],
    },
)
# 返回包含 reasoning_content（思考过程）和 content（最终答案）
result = response.json()
print("思考:", result["choices"][0]["message"]["reasoning_content"])
print("答案:", result["choices"][0]["message"]["content"])
```

### 3.3 Claude 3.7 Extended Thinking

```python
import anthropic
client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-3-7-sonnet-20250219",
    max_tokens=20000,
    thinking={
        "type": "enabled",
        "budget_tokens": 10000,  # 思考 token 上限
    },
    messages=[{"role": "user", "content": "..."}],
)
# 返回包含 thinking（思考）和 text（答案）
```

### 3.4 Anthropic Prompt 缓存 + Extended Thinking

可在支持的接口组合缓存与推理设置。按供应商规则分别统计缓存命中的输入费用、可见输出和推理计量，避免重复计费。

---

## 4. Reasoning Model 的 5 大设计模式

### 4.1 何时用 Reasoning Model vs 标准 LLM

| 任务 | 推荐 | 理由 |
|------|------|------|
| 闲聊 / 简单 QA | 从低预算配置开始 | 测准确率和响应时间 |
| 数学 / 科学 / 编程 | 对比推理预算 | 用独立样本测可靠性 |
| 多步规划 / 决策 | 分层预算、保留动作验证 | 观察遗漏与无效轮次 |
| 实时对话 | 按服务延迟目标实测 | 同时报首 token 与总延迟 |
| Agent 中的"思考者"角色 | Reasoning Model | 见下文 |
| Agent 中的"快执行"角色 | 标准 LLM | 见下文 |

### 4.2 双模型协作：Thinker + Doer

生产级 Agent 系统的常见架构：
- **Thinker（Reasoning Model）**：负责规划、决策、复杂推理、code review
- **Doer（标准 LLM）**：负责简单执行、工具调用结果解析

```python
def agent_loop(task):
    # Thinker 阶段：深度推理 + 拆解
    plan = reasoning_llm.invoke(f"为以下任务制定计划：{task}")
    steps = parse_plan(plan)

    # Doer 阶段：标准 LLM 执行每个 step
    results = []
    for step in steps:
        result = standard_llm.invoke(
            f"执行：{step}\n可用工具：..."
        )
        results.append(result)
    return aggregate(results)
```

### 4.3 Cascade：先快后慢

```python
def smart_solve(question):
    # 1. 先用标准 LLM 快速试解
    quick_answer = standard_llm.invoke(question)

    # 2. 如果置信度低，升级到 Reasoning Model
    if needs_deep_thinking(quick_answer):
        deep_answer = reasoning_llm.invoke(
            f"问题：{question}\n之前的快速答案：{quick_answer}\n"
            f"请深度思考后给出更准确的答案。"
        )
        return deep_answer
    return quick_answer
```

按工具证据缺失、结构错误或核对失败等可观测条件升级。用真实路由比例和两段调用的合计用量计算成本。

### 4.4 推理模型 + RAG

Reasoning Model 配合 RAG：
- 检索阶段先按任务需要选择词项、向量或混合方式。
- 生成阶段比较不同预算对合成质量的影响，另用来源级断言核对引用。

### 4.5 推理模型 + Tool Use

以下模型是历史例子，不是当前供应商能力承诺。是否支持工具、推理预算或流式输出，取决于具体模型、供应商和接口版本。逐轮工具调用可能增加模型与工具等待时间；先按任务依赖设计，再用 trace 核对开销。

---

## 5. Reasoning Model 的局限

| 局限 | 说明 |
|------|------|
| **延迟与成本** | 推理预算、并发、API 费率、工具依赖都会影响结果，需实测任务分组与分位数 |
| **可观察性和流式行为** | 内部推理、摘要、可见答案与工具事件的返回行为不同，按 API 和模型核对；trace 应依赖外部可核验事件 |
| **不能保证正确** | 检查可核对的工具证据；预算增加或多数投票也可能放大同类错误 |
| **提示仍重要** | 固定任务约束与验收，比较提示和推理设置，别用单次结果推断泛化 |

> **关键洞察**：Reasoning Model 不是"更好的 LLM"，是**不同范式的 LLM**。它替代不了一切，需要根据任务选型。

---

## 6. 面试视角

- **Q：什么是 Reasoning Model？它和标准 LLM 有什么区别？**
  → Reasoning Model 在回答前会内部生成长的 chain of thought，使用更多 test-time compute 换取准确率。代表：o1/o3/R1/Gemini Thinking。标准 LLM 直接采样 token，Reasoning Model 内部"思考"。

- **Q：Test-time compute scaling law 是什么意思？**
  → 与 pre-training scaling law 不同，test-time compute scaling 指**推理时用更多计算**（更多思考 token、更多搜索路径、更多 self-consistency）能换来更高准确率。o1 在 AIME、GPQA、Codeforces 等任务上验证了这一点。

- **Q：Agent 怎么用 Reasoning Model？**
  → 可比较双模型分工、验证失败后升级以及带工具的推理过程。用 trace 对照正确性、实际工具等待和轮次。

- **Q：Reasoning Model 有什么局限？**
  → 准确性、工具选择、延迟、费用和流式行为随模型与任务而变。保留同一批独立样本，比较真实结果和计量，再决定是否升级路由。

- **Q：o1 / o3 / R1 / Claude 3.7 Thinking 怎么选？**
  → 先筛掉不满足模态、授权或延迟目标的配置，再用固定验证集比较正确率、拒答、工具行为和单次成本。

- **Q：ReAct 还需要吗？Reasoning Model 是不是替代了 ReAct？**
  → ReAct 处理实际动作和外部观察。推理预算可以影响动作选择；循环仍按观察推进，直到验收、拒绝或耗尽预算。

---

## 7. 必读材料

| 材料 | 为什么读 |
|------|----------|
| [OpenAI o1 System Card](https://openai.com/index/openai-o1-system-card/) | 官方权威定义 test-time compute |
| [OpenAI o3 Blog](https://openai.com/index/openai-o3/) | o3 在 AIME / GPQA / Codeforces 上的成绩 |
| [OpenAI Learning to Reason with LLMs](https://openai.com/index/learning-to-reason-with-llms/) | o1 的训练方法解释（RL + process reward） |
| [DeepSeek R1 Paper](https://arxiv.org/abs/2501.12948) | 开源推理模型的代表，方法完全公开 |
| [Anthropic: Claude 3.7 Sonnet and Claude Code](https://www.anthropic.com/news/claude-3-7-sonnet) | Extended thinking 模式的设计 |
| [Karpathy on o1](https://x.com/karpathy/status/1836503993638502597) | "We are now in the test-time compute scaling era" |
| [Simon Willison: o1 and the test-time compute inflection point](https://simonwillison.net/2024/Sep/12/openai-o1/) | 通俗解释 |
| [Latent Space: Reasoning Models](https://www.latent.space/) | 行业访谈系列 |

---

## 8. 练习

1. **离线基线**：运行 P5 的 `compare` 和 `split`，分别核对 24 天（两票）和 `no_consensus`；把预算改为两轮，检查工具结果出现后仍无最终票。
2. **reasoning_effort 调参**：用 o3-mini 跑同一题，分别设 `reasoning_effort="low"` 和 `"high"`，对比准确率/成本/延迟
3. **Cascade 实现**：实现一个"先 GPT-4o 试，置信度低升级 o1" 的 Cascade Agent
4. **Thinker + Doer**：用 o1 做架构设计，用 GPT-4o-mini 做后续代码生成，对比纯 GPT-4o 的方案
5. **RAG + Reasoning**：用 RAG 检索 5 段文档，让 R1 深度合成并核对引用，验证 R1 在多跳 RAG 上的优势
6. **观察内部思考**：用 DeepSeek R1 的 `reasoning_content` 字段观察模型实际思考过程，理解它什么时候会"卡住"

---

## 9. 与本仓库其他单元的关系

| 关联单元 | 关系 |
|----------|------|
| U1 LLM 基础 | Reasoning Model 是 LLM 发展的新范式，补充 next-token prediction 视角 |
| U3 Prompt Engineering | 固定任务定义、工具约束和验收后比较提示与推理设置 |
| U5 ReAct 范式 | 推理预算影响决策，工具回填与停止仍由外部循环管理 |
| U7 Planning & Reasoning | Reasoning Model 内部自带 planning 能力，可部分替代外部 planner |
| U9 Multi-Agent | 双模型协作（Thinker + Doer）是一种 Multi-Agent 模式 |
| U20 编程 Agent 内部原理 | SWE-bench 排行榜上 Reasoning Model 已经把 coding agent 推到新高度 |
| U22 Context Engineering | Reasoning Model + Extended Thinking + Prompt Caching 是 Context Engineering 的新维度 |
| U28 LLM Inference & Cost（U28） | Reasoning Model 改变了 token economics，详见 U28 |

### 在分层中的位置

```
            ┌───────────────────────────────┐
            │   应用：Agent Loop / RAG      │
            ├───────────────────────────────┤
            │   Reasoning Model (U24) ★     │  ← 新增维度
            │   + Standard LLM              │
            ├───────────────────────────────┤
            │   Context (U22) + Harness (U23)│
            ├───────────────────────────────┤
            │   Inference (U28)             │  ← 详见 U28
            │   KV cache / batching / cost  │
            ├───────────────────────────────┤
            │   Model (U1)                  │
            └───────────────────────────────┘
```

---

*最后更新：2026-06-30 新增 U24（Reasoning Model / Test-time Compute）*
*来源：OpenAI o1/o3 官方文档、DeepSeek R1 论文、Anthropic Claude 3.7 博客、Karpathy 评论*

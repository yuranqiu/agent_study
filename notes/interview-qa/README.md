# Interview QA · 面试题总览

> 先做[Agent / LLM 必会与面试自查](../../course/index.html#home--interview)（[离线单文件](../../course/offline.html#home--interview)）。选一组先口述 30–60 秒，再展开速答和条件变化；做完交互题点「回看正文」，再按卡片的回读链接补一节。自拟题不代表公司真题或频率。

| 先说得出什么 | 站内速答与自测 | 原有资料继续读 |
| --- | --- | --- |
| 输入的 token 预算如何分，训练为何不偷看 | [预算与因果遮罩](../../course/index.html#core-token) · [自测](../../course/index.html#core-token--quiz) | [Agent 核心基础篇](agent-core.md#一基础概念篇)的 tokenization 问 |
| 缓存中间量不是答案，何时检索、何时调整训练 | [KV、SFT/LoRA、RAG](../../course/index.html#core-serving) · [自测](../../course/index.html#core-serving--quiz) | [推理问答](inference-qa.md) §一–二 · [RAG 选型](rag-qa.md#六方案选型) |
| 工具请求不等于执行，改了版本不能沿用批准 | [控制权、记忆状态、权限与恢复](../../course/index.html#core-loop) · [自测](../../course/index.html#core-loop--quiz) | [Agent 核心](agent-core.md) §二–四 · [上下文问答](context-harness-qa.md) §四 |
| 一条错答的第一个故障与一个指标的分母 | [归因、成功率、成本与稳定性](../../course/index.html#core-eval) · [自测](../../course/index.html#core-eval--quiz) | [RAG 失败模式](rag-qa.md#七失败模式与排查) · [评估问答](agent-eval.md) §一–三 |

卡在读代码、日志、SQL 或统计？按[通用基本功五题](../../course/index.html#home--foundations)只补薄弱项。已有[完整面试资料导航](../../course/index.html#resources)可查对应 U 单元。下列历年整理的复习提示来源包括 Navedphysicist/100-Agentic-AI-Interview-Questions 与 SihaoLiu/vibe-agentic-interview-notes，并非招聘方题库；旧供应商接口、示例范围和题数以文件及当前文档为准。

---

## 文件清单

| 文件 | 内容 | 篇幅 |
|------|------|------|
| [agent-core.md](agent-core.md) | Agent 核心概念：基础 / ReAct / Tool Use / Memory / Planning / Multi-Agent / 设计模式 | ~150 题 |
| `frameworks.md` | 框架篇：LangChain / CrewAI / AutoGen / MCP / smolagents / Dify | ~80 题 |
| `coding-agent.md` | Coding Agent 进阶（Claude Code / Codex）：背景知识 / 细节梳理 / 工作流 / 系统设计 / 概念哲学 | ~38 题 |
| `memory-frameworks.md` | Memory 框架：mem0 / Letta / khoj 对比，架构设计题 | 🆕 ~30 题 |
| `agent-eval.md` | Agent 评估：SWE-bench / AgentGym / RAGAS / Trulens / 幻觉检测 | 🆕 ~25 题 |
| `dspy-qa.md` | DSPy：声明式 Prompt / Signature / Teleprompter / 编译器 | 🆕 ~20 题 |
| `prompt-qa.md` | Prompt 工程（U3）：Zero-shot/Few-shot/CoT / System Prompt 4 要素 / Anthropic 12 法则 / XML 标签 / Pydantic Mode / Prompt 注入防御 / Temperature 调参 | 🆕 ~40 题 |
| `rag-qa.md` | RAG 完整篇（U4+U15）：流程/Chunking/Hybrid/Rerank/GraphRAG/CRAG/评估/选型/系统设计 | 🆕 ~20 题 |
| `advanced-rag.md` | 高级 RAG：HyDE / GraphRAG / Reranking / Chunking / 评估 | 🆕 ~35 题 |
| `planning-qa.md` | Planning 与推理（U7）：GSM-SF / ToT / PoT / Plan-and-Solve / LLM Compiler / ADaPT / 子目标缓存 / 状态回溯 / 失败恢复 / 系统设计 | 🆕 ~30 题 |
| `security-red-team.md` | Agent 安全：注入攻击 / 沙箱 / 红队方法论 / 防御设计 | 🆕 ~25 题 |
| `multi-modal-agent.md` | 多模态 Agent：GPT-4V / LLaVA / 视觉架构 / 文档理解 | 🆕 ~25 题 |
| `coding-agent-internals.md` | Coding Agent 内部原理：harness / 权限模型 / 沙箱 / 上下文压缩 | 🆕 ~30 题 |
| `multi-agent-qa.md` | Multi-Agent 系统：协作模式 / 通信协议 / LangGraph State / 拓扑 / Writer-Reviewer Loop / 系统设计 | 🆕 ~27 题 |
| `deploy-ops-qa.md` | Agent 部署与运维：4层架构 / Sandbox / Session / Gateway / CI-CD / 可观测性 / Eval-Driven | 🆕 ~30 题 |
| `safety-permission-qa.md` | Agent 安全 & 权限：注入攻击 / Guardrails / Permission 模式 / HITL / 红队 / 架构设计 | 🆕 ~22 题 |
| `inference-qa.md` | LLM Inference & Cost/Latency：Prefill/Decode / KV Cache / Prompt Caching / TTFT/TPS / vLLM-SGLang-TGI / Batching / Model Routing / Streaming / Cost 优化 / 延迟压到 200ms | 🆕 ~70 题 |
| `context-harness-qa.md` | Context + Harness 工程（U22+U23）：Context Engineering 官方定义 / Context Rot / 5 大组件 / Compaction/Note-taking/Sub-agent / Just-in-time vs Pre-loaded / Harness 11 组件 / H0-H3 四级阶梯 / Claude Code 案例 | 🆕 ~40 题 |
| `reasoning-qa.md` | Reasoning Model（U24）：o1 / R1 / Claude 3.7 Thinking / Test-time Compute / Reasoning Effort / Thinker+Doer / Cascade / 局限 / 选型 / 面试题 | 🆕 ~35 题 |

---

## 使用方法

### 面试前三问

1. **这个知识点背后能讲出什么问题？**（不只是是什么，还要为什么）
2. **能写出最小可运行的代码吗？**（不是背，是理解后能实现）
3. **在真实项目里哪个场景会用到？**（关联自己的项目经验）

### 学习优先级（课程建议，不是出题统计）

1. 先会解释 token、注意力与这轮看到的上下文，以及模型提议、宿主执行、独立验证分别是谁的职责。
2. 再按方向深入：应用看检索和失败归因，模型方向看目标与数据，推理方向看缓存与计时口径。
3. 想读 coding agent 的系统设计，再进入 [Agent Harness 专精](../../course/index.html#harness-runner) 对照具体实现。

---

## 面试追问链路（示例）

```
问：什么是 ReAct？
答：推理 + 行动交替的范式
追问：和 Function Calling 的区别？
答：Function Calling 是模型向宿主建议某项工具的接口，可以用于实现 ReAct；ReAct 是行动和观察影响后续决策的多步范式。
追问：ReAct 在什么场景下比 CoT 好？
答：需要外部知识、避免幻觉的场景
追问：手写一个 ReAct Agent 的核心循环
答：（写出 while 循环 + tool_call 处理逻辑）
```

---

## 按框架索引

| 框架 | 面试题文件 |
|------|-----------|
| LangChain | `frameworks.md` → LangChain 篇 |
| CrewAI | `frameworks.md` → CrewAI 篇 |
| AutoGen | `frameworks.md` → AutoGen 篇 |
| MCP | `frameworks.md` → MCP 篇 |
| ReAct 范式 | `agent-core.md` → ReAct 篇 |
| Tool Use | `agent-core.md` → Tool Use 篇 |
| Memory | `agent-core.md` → Memory 篇 |
| Planning | `agent-core.md` → Planning 篇 |
| Multi-Agent | `agent-core.md` → Multi-Agent 篇 |
| Prompt 工程 | `prompt-qa.md` 全文 |
| RAG 完整篇 | `rag-qa.md` 全文 |
| LLM Inference / Cost | `inference-qa.md` 全文 |
| Agent 安全 & 权限 | `safety-permission-qa.md` 全文 |
| Claude Code / Codex | `coding-agent.md` 全文 |

---

## 综合学习指南

| 资源 | 文件 |
|------|------|
| U42 校招练习与项目证据 | [U42 · 校招面试](../concept-notes/U42-InterviewGuide.md) |
| 项目自测 | [Phase 1 · 从 trace 到项目讲解](../../roadmap/phase-1-fundamentals.md#4-独立扩展并验收) |

---

*最后更新：2026-07-01*

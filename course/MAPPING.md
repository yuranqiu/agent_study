# 课程覆盖映射

由 `course/build.py` 从原 P1–P6 目录及新增 `career.json` 生成。

13 阶段 / 57 节 / 43 个原 U 单元 / 66 个新学习检查点 / 111 题。

[Agent / LLM 必会与面试自查](index.html#home--interview) · [按薄弱项补基本功](index.html#home--foundations) · [Agent Harness 专精](index.html#harness-runner) · [模型新手起点](index.html#tensor-grad) · [原始资料卡](READINGS.md) · [深度审阅与岗位路线](GAPS.md)

## P1 · 基础与工具循环

能用一条 trace 说明证据、调用、回答与终止。 [Python 实操与自测](../projects/react-agent/README.md) · [浏览器实验](index.html#tool-loop--lab)

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [借阅规则助手：第一次工具调用](index.html#tool-loop) | [U6](../notes/concept-notes/U6-ToolUse与FunctionCalling.md)、[U5](../notes/concept-notes/U5-ReAct范式.md) | 无 |
| [LLM 基础：从 token 到上下文](index.html#language-model) | [U1](../notes/concept-notes/U1-LLM基础.md)、[U-DL](../notes/concept-notes/UD-DL深度学习扫盲.md) | [借阅规则助手：第一次工具调用](index.html#tool-loop) |
| [Prompt 与结构化输出：把契约做成检查](index.html#prompting) | [U3](../notes/concept-notes/U3-Prompt工程.md)、[U31](../notes/concept-notes/U31-StructuredOutput.md) | [LLM 基础：从 token 到上下文](index.html#language-model)、[借阅规则助手：第一次工具调用](index.html#tool-loop) |
| [Agent 评估：结果、轨迹和边界分别检查](index.html#eval-basics) | [U10](../notes/concept-notes/U10-Agent评估与安全.md)、[U12](../notes/concept-notes/U12-Agent评估标准.md) | [借阅规则助手：第一次工具调用](index.html#tool-loop) |

## P2 · 检索与上下文

能分别验证搜到的证据、回答和拒答。 [Python 实操与自测](../projects/rag-assistant/README.md) · [浏览器实验](index.html#retrieval--lab)

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [RAG 基础：追踪检索、原文和拒答](index.html#retrieval) | [U2](../notes/concept-notes/U2-Embedding与VectorDB.md)、[U4](../notes/concept-notes/U4-RAG基础.md) | [借阅规则助手：第一次工具调用](index.html#tool-loop)、[Agent 评估：结果、轨迹和边界分别检查](index.html#eval-basics) |
| [检索进阶：先诊断失败，再选索引](index.html#retrieval-scale) | [U15](../notes/concept-notes/U15-RAG进阶.md)、[U16](../notes/concept-notes/U16-Embedding进阶.md)、[U19](../notes/concept-notes/U19-向量数据库深度对比.md) | [RAG 基础：追踪检索、原文和拒答](index.html#retrieval) |
| [Memory：区分偏好、证据与任务状态](index.html#memory) | [U8](../notes/concept-notes/U8-Memory与Reflection.md)、[U11](../notes/concept-notes/U11-Memory框架对比.md) | [LLM 基础：从 token 到上下文](index.html#language-model)、[RAG 基础：追踪检索、原文和拒答](index.html#retrieval) |
| [Context 工程：为这一轮选择信息](index.html#context) | [U22](../notes/concept-notes/U22-ContextEngineering.md)、[U38](../notes/concept-notes/U38-ContextManagement.md) | [Memory：区分偏好、证据与任务状态](index.html#memory)、[Prompt 与结构化输出：把契约做成检查](index.html#prompting) |

## P3 · 多角色协作与协议

能设计可检查的交接，让坏稿返工或停止。 [Python 实操与自测](../projects/multi-agent/README.md) · [浏览器实验](index.html#collaboration--lab)

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [多角色协作：用证据审校公告](index.html#collaboration) | [U9](../notes/concept-notes/U9-MultiAgent系统.md)、[U37](../notes/concept-notes/U37-Subagents.md) | [RAG 基础：追踪检索、原文和拒答](index.html#retrieval)、[Prompt 与结构化输出：把契约做成检查](index.html#prompting) |
| [MCP 与 A2A：分清工具调用和任务交接](index.html#protocols) | [U13](../notes/concept-notes/U13-A2A协议.md)、[U36](../notes/concept-notes/U36-MCPDeep.md) | [借阅规则助手：第一次工具调用](index.html#tool-loop)、[多角色协作：用证据审校公告](index.html#collaboration) |
| [Verification：区分做完了和有证据](index.html#verification) | [U40](../notes/concept-notes/U40-Verification.md) | [Agent 评估：结果、轨迹和边界分别检查](index.html#eval-basics)、[多角色协作：用证据审校公告](index.html#collaboration) |

## P4 · GUI 与受控执行

能在动作前重查观察、目标与确认状态。 [Python 实操与自测](../projects/gui-agent/README.md) · [浏览器实验](index.html#gui--lab)

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [Computer Use：观察视口后再执行坐标](index.html#gui) | [U17](../notes/concept-notes/U17-多模态Agent.md)、[U25](../notes/concept-notes/U25-ComputerUse.md) | [借阅规则助手：第一次工具调用](index.html#tool-loop)、[Verification：区分做完了和有证据](index.html#verification) |
| [Harness：模型之外的执行边界](index.html#runtime) | [U20](../notes/concept-notes/U20-编程Agent内部原理.md)、[U23](../notes/concept-notes/U23-HarnessEngineering.md) | [借阅规则助手：第一次工具调用](index.html#tool-loop)、[Context 工程：为这一轮选择信息](index.html#context)、[Computer Use：观察视口后再执行坐标](index.html#gui) |
| [Skills 与项目约定：说明何时加载知识](index.html#skills) | [U26](../notes/concept-notes/U26-AgentSkills.md) | [Harness：模型之外的执行边界](index.html#runtime) |
| [信任边界与最小权限：谁可以执行什么](index.html#safe-actions) | [U18](../notes/concept-notes/U18-Agent安全与红队.md)、[U34](../notes/concept-notes/U34-Guardrails.md)、[U39](../notes/concept-notes/U39-Permission.md) | [Prompt 与结构化输出：把契约做成检查](index.html#prompting)、[Computer Use：观察视口后再执行坐标](index.html#gui)、[Harness：模型之外的执行边界](index.html#runtime) |

## P5 · 推理与成本

能对照工具证据解释投票、预算和质量。 [Python 实操与自测](../projects/reasoning-tools/README.md) · [浏览器实验](index.html#reasoning--lab)

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [Planning 与推理预算：让证据参与投票](index.html#reasoning) | [U7](../notes/concept-notes/U7-Planning与Reasoning.md)、[U24](../notes/concept-notes/U24-ReasoningModel.md) | [借阅规则助手：第一次工具调用](index.html#tool-loop)、[Agent 评估：结果、轨迹和边界分别检查](index.html#eval-basics) |
| [LLM Inference：计量延迟、缓存和成本](index.html#inference) | [U28](../notes/concept-notes/U28-LLMInference.md) | [LLM 基础：从 token 到上下文](index.html#language-model)、[Planning 与推理预算：让证据参与投票](index.html#reasoning) |
| [DSPy：用指标优化提示流程](index.html#dspy) | [U14](../notes/concept-notes/U14-DSPy.md) | [Prompt 与结构化输出：把契约做成检查](index.html#prompting)、[RAG 基础：追踪检索、原文和拒答](index.html#retrieval)、[Agent 评估：结果、轨迹和边界分别检查](index.html#eval-basics) |
| [后训练与微调：先决定该改变什么](index.html#training) | [U30](../notes/concept-notes/U30-PostTraining.md)、[U32](../notes/concept-notes/U32-FineTuning.md) | [LLM 基础：从 token 到上下文](index.html#language-model)、[Prompt 与结构化输出：把契约做成检查](index.html#prompting)、[RAG 基础：追踪检索、原文和拒答](index.html#retrieval)、[Planning 与推理预算：让证据参与投票](index.html#reasoning) |

## P6 · 长任务与交付

能让任务暂停、获批、恢复并用独立证据验收。 [Python 实操与自测](../projects/long-running/README.md) · [浏览器实验](index.html#long-loop--lab)

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [Loop Engineering：一次触发推进一个状态](index.html#long-loop) | [U21](../notes/concept-notes/U21-LoopEngineering.md) | [多角色协作：用证据审校公告](index.html#collaboration)、[Verification：区分做完了和有证据](index.html#verification)、[信任边界与最小权限：谁可以执行什么](index.html#safe-actions) |
| [Goal Engineering：写出可判定的目标](index.html#goals) | [U27](../notes/concept-notes/U27-GoalEngineering.md) | [Loop Engineering：一次触发推进一个状态](index.html#long-loop)、[Agent 评估：结果、轨迹和边界分别检查](index.html#eval-basics) |
| [Human-in-the-loop：批准某一个版本](index.html#approvals) | [U33](../notes/concept-notes/U33-HumanInTheLoop.md) | [Loop Engineering：一次触发推进一个状态](index.html#long-loop)、[信任边界与最小权限：谁可以执行什么](index.html#safe-actions) |
| [部署与 AgentOps：把回归带到运行环境](index.html#deployment) | [U29](../notes/concept-notes/U29-AgentDeploy.md)、[U35](../notes/concept-notes/U35-AgentOps.md) | [LLM Inference：计量延迟、缓存和成本](index.html#inference)、[Human-in-the-loop：批准某一个版本](index.html#approvals)、[Verification：区分做完了和有证据](index.html#verification) |
| [校招项目：讲清取舍和可复现结果](index.html#portfolio) | [U41](../notes/concept-notes/U41-AgentProjectPath.md)、[U42](../notes/concept-notes/U42-InterviewGuide.md) | [Goal Engineering：写出可判定的目标](index.html#goals)、[部署与 AgentOps：把回归带到运行环境](index.html#deployment) |
| [综合任务：借阅说明从取证到批准归档](index.html#capstone) | 跨阶段综合 | [RAG 基础：追踪检索、原文和拒答](index.html#retrieval)、[多角色协作：用证据审校公告](index.html#collaboration)、[Planning 与推理预算：让证据参与投票](index.html#reasoning)、[Human-in-the-loop：批准某一个版本](index.html#approvals)、[校招项目：讲清取舍和可复现结果](index.html#portfolio) |

## M1 · 从数据到语言模型

从梯度、独立划分和 token 目标走到因果 Transformer 的形状。 读正文与上游导读，无需运行或安装。

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [从一行预测算出梯度](index.html#tensor-grad) | [d2l](index.html#source-d2l)、[autograd](index.html#source-autograd) | 无 |
| [先划分事件，再评价模型](index.html#split-baseline) | [d2l](index.html#source-d2l)、[cs336](index.html#source-cs336) | [从一行预测算出梯度](index.html#tensor-grad) |
| [一个句子怎样变成训练目标](index.html#token-loss) | [bpe](index.html#source-bpe)、[rasbt](index.html#source-rasbt) | [先划分事件，再评价模型](index.html#split-baseline) |
| [实现一个看不到未来的注意力头](index.html#causal-block) | [attention-paper](index.html#source-attention-paper)、[rasbt](index.html#source-rasbt) | [一个句子怎样变成训练目标](index.html#token-loss) |

## M2 · 后训练与推理服务

分清训练目标、可训练参数与推理时的资源预算。 读正文与上游导读，无需运行或安装。

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [微调前先分清目标、权重和内存](index.html#adapt-rank) | [lora-paper](index.html#source-lora-paper)、[peft](index.html#source-peft)、[qlora](index.html#source-qlora) | [一个句子怎样变成训练目标](index.html#token-loss) |
| [偏好对如何改变两个回答的相对概率](index.html#preference-pairs) | [rlhf](index.html#source-rlhf)、[dpo](index.html#source-dpo) | [微调前先分清目标、权重和内存](index.html#adapt-rank) |
| [首 token 为什么慢，缓存怎么算](index.html#serving-budget) | [paged](index.html#source-paged)、[vllm](index.html#source-vllm)、[cs336](index.html#source-cs336) | [实现一个看不到未来的注意力头](index.html#causal-block) |

## M3 · 五份开源项目精读

沿真实上游输入辨认中间对象、设计取舍与证据边界。 读正文与上游导读，无需运行或安装。

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [读 All-in-RAG：候选片段去了哪里](index.html#guide-rag) | [all-in-rag](index.html#source-all-in-rag) | 无 |
| [读 BEIR：同样召回，为什么排序不同](index.html#guide-beir) | [beir-code](index.html#source-beir-code)、[beir-paper](index.html#source-beir-paper) | [读 All-in-RAG：候选片段去了哪里](index.html#guide-rag) |
| [读 LLMs-from-scratch：四个 token 到下一词 logits](index.html#guide-gpt) | [rasbt](index.html#source-rasbt)、[attention-paper](index.html#source-attention-paper)、[cs336](index.html#source-cs336) | [一个句子怎样变成训练目标](index.html#token-loss)、[实现一个看不到未来的注意力头](index.html#causal-block) |
| [读 PEFT：冻结的层仍参与前向](index.html#guide-peft) | [peft](index.html#source-peft)、[lora-paper](index.html#source-lora-paper)、[qlora](index.html#source-qlora) | [微调前先分清目标、权重和内存](index.html#adapt-rank) |
| [选读 vLLM：一次生成为什么要维护块表](index.html#guide-vllm) | [vllm](index.html#source-vllm)、[paged](index.html#source-paged) | [首 token 为什么慢，缓存怎么算](index.html#serving-budget) |

## M4 · 实习与应届求职路线

按岗位选择最短阅读链，给出可复核的个人讲解而不冒认工程成果。 读正文与上游导读，无需运行或安装。

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [应用与 Agent：先能指出证据丢在哪](index.html#track-app) | [job-eval](index.html#source-job-eval)、[all-in-rag](index.html#source-all-in-rag)、[beir-code](index.html#source-beir-code) | 无 |
| [模型算法与微调：先讲通一个训练样本](index.html#track-model) | [job-model](index.html#source-job-model)、[rasbt](index.html#source-rasbt)、[lora-paper](index.html#source-lora-paper)、[peft](index.html#source-peft) | 无 |
| [推理工程：先定义延迟，再谈优化](index.html#track-serving) | [job-serving](index.html#source-job-serving)、[vllm](index.html#source-vllm)、[paged](index.html#source-paged) | 无 |
| [把一次源码阅读讲成可追问的面试回答](index.html#interview-proof) | [beir-code](index.html#source-beir-code)、[rasbt](index.html#source-rasbt)、[peft](index.html#source-peft) | 无 |

## H1 · Agent Harness 专精

沿借阅登记辨认执行、恢复、策略预算和任务裁判；对读两种 coding agent，再沿 SWE-bench 的评分器追一份代码补丁。 读正文与上游导读，无需运行或安装。

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [Agent Harness 专精第一课：谁真正执行了一次登记？](index.html#harness-runner) | [agents-runner](index.html#source-agents-runner) | [借阅规则助手：第一次工具调用](index.html#tool-loop) |
| [LangGraph：回执没落盘，恢复哪一步？](index.html#harness-resume) | [langgraph-resume](index.html#source-langgraph-resume) | [Agent Harness 专精第一课：谁真正执行了一次登记？](index.html#harness-runner) |
| [读 Claude Code：Python 客户端能看见哪半个循环？](index.html#harness-claude-code) | [claude-code-client](index.html#source-claude-code-client) | [借阅规则助手：第一次工具调用](index.html#tool-loop) |
| [读 Pi coding agent：一次 read 如何变成下一轮输入？](index.html#harness-pi) | [pi-coding](index.html#source-pi-coding) | [借阅规则助手：第一次工具调用](index.html#tool-loop) |
| [同一笔续借，什么时候值得改计划？](index.html#harness-planning) | [react-policy](index.html#source-react-policy)、[rewoo-policy](index.html#source-rewoo-policy) | [Planning 与推理预算：让证据参与投票](index.html#reasoning) |
| [τ-bench：什么才算办成一次？](index.html#harness-eval) | [tau-bench](index.html#source-tau-bench) | [Agent 评估：结果、轨迹和边界分别检查](index.html#eval-basics) |
| [SWE-bench：怎样判定编码 Agent 的补丁解决了问题？](index.html#harness-swe-bench) | [swe-bench](index.html#source-swe-bench) | [读 Pi coding agent：一次 read 如何变成下一轮输入？](index.html#harness-pi)、[读 Claude Code：Python 客户端能看见哪半个循环？](index.html#harness-claude-code)、[τ-bench：什么才算办成一次？](index.html#harness-eval) |

## I1 · Agent / LLM 必会与面试自查

先用 30–60 秒口述机制，再手推一个变式；不会的回到旧课对应小节。自拟题，不是企业题库。 读正文与上游导读，无需运行或安装。

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [LLM 必会①：一条消息怎样变成下一词预测？](index.html#core-token) | [bpe](index.html#source-bpe)、[rasbt](index.html#source-rasbt)、[attention-paper](index.html#source-attention-paper) | 无 |
| [LLM 必会②：别把缓存、补资料和训练混为一谈](index.html#core-serving) | [paged](index.html#source-paged)、[lora-paper](index.html#source-lora-paper)、[peft](index.html#source-peft)、[all-in-rag](index.html#source-all-in-rag) | 无 |
| [Agent 必会①：谁决定下一步，谁有权真的执行？](index.html#core-loop) | [agents-runner](index.html#source-agents-runner)、[react-policy](index.html#source-react-policy)、[langgraph-resume](index.html#source-langgraph-resume) | 无 |
| [Agent 必会②：同一个错答，四种不同归因](index.html#core-eval) | [all-in-rag](index.html#source-all-in-rag)、[beir-code](index.html#source-beir-code)、[tau-bench](index.html#source-tau-bench) | 无 |

## F1 · 通用基本功 · 按薄弱项选读

不设 Agent 先修。用预约记录手推读码、调度、系统、SQL 与统计；会换条件诊断就回主线。 读正文与上游导读，无需运行或安装。

| 网页课节 | 原笔记或阅读依据 | 先修（按需补读） |
| --- | --- | --- |
| [Python / TS 读码：调用、等待和取消不是同一件事](index.html#basics-runtime) | [python-async-basics](index.html#source-python-async-basics)、[js-async-basics](index.html#source-js-async-basics) | 无 |
| [数据结构与复杂度：先定键、再定谁可以先做](index.html#basics-structures) | [data-structure-basics](index.html#source-data-structure-basics) | 无 |
| [OS、网络与调试：日志排除了哪一层？](index.html#basics-system) | [process-basics](index.html#source-process-basics)、[http-basics](index.html#source-http-basics)、[git-repro-basics](index.html#source-git-repro-basics) | 无 |
| [数据与 SQL：一行、一次调用和一项任务怎么数？](index.html#basics-sql) | [postgres-basics](index.html#source-postgres-basics) | 无 |
| [概率、统计与 ML：先写分母，再回答赢了多少](index.html#basics-stats) | [classification-basics](index.html#source-classification-basics)、[paired-basics](index.html#source-paired-basics)、[d2l](index.html#source-d2l) | 无 |

## 资源定位

原笔记与工具速查是延伸资料，浏览器不运行其中代码。面试题与工具的单元映射由 `roadmap/_meta.json` 提供。

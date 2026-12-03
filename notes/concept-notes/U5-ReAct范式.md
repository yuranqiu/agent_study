# U5 · ReAct 范式

> **核心问题** · Agent 怎么把推理和行动交替起来？
> **对应 Phase** · [Phase 1 · 基础夯实](../../roadmap/phase-1-fundamentals.md)

## 学习目标（Gate 检验）

1. 能画 ReAct 四步循环图（Thought → Action → Observation → Next Thought）。
2. 能解释 ReAct、纯 CoT、单次 Function Call 的区别。
3. 能手写三个工具互相依赖的循环，并限制运行轮次。
4. 能说清什么情况下需要根据观察动态决定下一步。

## 1. ReAct 是什么

**Re**asoning + **Act**ion = ReAct。Agent 交替进行推理和行动，收到外部反馈后更新下一步决策。

- **Thought（思考）** 分析当前状态，决定下一步做什么。
- **Action（行动）** 执行一个动作，例如调用工具、查数据库。
- **Observation（观察）** 获取动作的结果。
- **Next Thought（下一步思考）** 基于观察更新决策，直到完成或满足退出条件。

| 范式 | 过程 | 适用场景 |
| --- | --- | --- |
| 纯 CoT（Chain of Thought） | 推理 → 推理 → 最终答案 | 数学推导、逻辑分析 |
| 单次 Function Call | 用户指令 → 调用工具 → 返回结果 | 查询指定城市的天气 |
| ReAct | 推理 → 行动 → 观察 → 推理 → … → 最终答案 | 下一步依赖前一步结果的多步任务 |

## 2. 四步循环详解

以校图书馆借阅规则助手为例。课程教材的总借期依赖两条原始数据。程序先检索资料类别，拿到 ID 后读规则，最后根据规则里的天数计算。

```text
问题：课程教材续借一次后总借期是多少天？
决策：需要找到课程教材的规则
Action：search_rules(query=问题)
Observation：候选 ID 为 course-books
下一步决策：按这个 ID 读规则
Action：read_rule(source_id="course-books")
Observation：初始借期 14 天，续借增加 7 天
下一步决策：用读取到的天数计算
Action：add_days(loan_days=14, renewal_days=7)
Observation：21
Final Answer：合计 21 天，来源 [course-books]
```

工具的观察可以改变走向。如果检索拿不到证据，Agent 应说明资料不足。如果多条规则都命中，它应请求澄清。只有一步函数调用的任务可以直接交给固定流程。 [ReAct 论文](https://arxiv.org/abs/2210.03629)

## 3. 怎样读运行记录

论文用显式 Thought 表示行动前的推理。原生工具调用可以用结构化消息表达行动。运行时用轮次、工具名、参数、调用 ID 和结果来解释发生了什么，就能核对依赖关系、错误和退出原因。

## 4. 从零手写 ReAct Agent

在仓库根目录运行项目，然后打开 `run_agent()` 对照。默认模型是可复现的本地模拟器，外部模型的用法见项目说明。

```bash
python3 -B projects/react-agent/agent.py --trace '课程教材续借一次后总借期是多少天？'
python3 -B projects/react-agent/agent.py --trace --max-turns 2
```

第一条应该看到检索、读规则、相加三次工具调用，最终返回 `合计 21 天`。第二条应在读规则后报告轮次上限，以状态码 1 退出。框架里的 Agent Runner 也负责请求模型、调度工具、回填观察和控制终止。 [项目实现](../../projects/react-agent/agent.py) · [项目说明与在线接入](../../projects/react-agent/README.md) · [LangChain Agents 文档](https://docs.langchain.com/oss/python/langchain/agents)

## 完成 Gate 检验

1. 画出四步循环，标注哪一步把工具输出放回下一轮上下文。
2. 用一次 trace 解释为什么读规则和计算不能在同一轮各用一组猜测的参数。
3. 从空白文件手写循环，能处理最终回答、未知工具、错误参数和轮次上限。
4. 改问一个知识库没有答案的问题，检查 trace 是否在检索后停止。 [本地练习与验收](../../projects/react-agent/README.md#独立练习)

## 与本仓库其他单元的关系

| 单元 | 关系 |
| --- | --- |
| [U1 · LLM 基础](U1-LLM基础.md) | 理解模型下一轮能看到哪些消息 |
| [U3 · Prompt 工程](U3-Prompt工程.md) | 设计回答、来源与缺资料约定 |
| [U6 · Tool Use](U6-ToolUse与FunctionCalling.md) | 工具定义、执行与结果回填 |
| [U7 · Planning](U7-Planning与Reasoning.md) | 系统地分解更复杂的目标 |
| [U21 · Loop Engineering](U21-LoopEngineering.md) | 将单次运行扩展到跨会话的任务 |

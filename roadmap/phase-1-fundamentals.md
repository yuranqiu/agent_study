# Phase 1 · 基础夯实

> 面向准备 Agent 工程岗校招的读者。可先在[第一课](../course/index.html#tool-loop)读正文、做实验和自测，不需要 Python；本页是对应的命令行 Gate，需要基础 Python。完成后能独立实现一个小型借阅规则助手，说明它用了哪些证据，并用回归用例验证正常答案和失败行为。

## 0. 跑通第一个问题

在仓库根目录运行。示例使用 Python 3.10 或更新版本的标准库。

```bash
python3 --version
python3 -B projects/react-agent/agent.py
```

预期看到 `合计 45 天` 和 `[general-books]`。默认由本地规则驱动的模拟模型选择工具，规则和工具都在仓库内。先保留这次输出，后面用 trace 解释结果的来源。 [项目说明与数据](../projects/react-agent/README.md)

## 1. 从问题到消息

看 `run_agent()` 开头的 `system` 和 `user` 消息。把问题改成「课程教材续借一次后可以借多少天」，观察答案和来源 ID 怎样变化。在系统指令里找出引用来源和缺资料时的约定。

**Gate** · 用自己的话解释系统指令、用户问题和工具结果各承担什么职责，以及为什么工具结果要进入下一轮模型上下文。 [U1 · LLM 基础](../notes/concept-notes/U1-LLM基础.md) · [U3 · Prompt 工程](../notes/concept-notes/U3-Prompt工程.md) · [U-DL · 深度学习扫盲](../notes/concept-notes/UD-DL深度学习扫盲.md)

## 2. 从检索到证据

```bash
python3 -B projects/react-agent/agent.py --trace '课程教材续借一次后总借期是多少天？'
python3 -B projects/react-agent/agent.py --trace '电子书续借一次后总借期是多少天？'
```

先在 `rules.json` 找到课程教材，再核对 trace 中检索出的候选 ID、读取的借期和答案引用。电子书用例只运行一次检索，返回空列表并说明资料不足。尝试为普通图书增加一个别名，检查能否命中同一来源。这里用关键词检索演示 RAG 的证据流，U2 的向量检索可用来处理同义改写更丰富的语料。

**Gate** · 指着一条 trace 解释检索、上下文增强和回答分别发生在哪里。能区分「搜不到规则」和「找到了规则但答错」两类问题。 [U2 · Embedding 与检索](../notes/concept-notes/U2-Embedding与VectorDB.md) · [U4 · RAG 基础](../notes/concept-notes/U4-RAG基础.md)

## 3. 从一次工具调用到 ReAct 循环

```bash
python3 -B projects/react-agent/agent.py --trace
```

逐轮看 `search_rules → read_rule → add_days`。第二轮的 `source_id` 来自第一轮的候选数据，第三轮的两个天数来自第二轮的规则。参考 `Tool.definition()` 和 `Tool.execute()`，对照 JSON Schema 写一个合法参数对象，再找出参数类型不符时主程序如何处理。运行时 trace 记录可核查的动作和观察。

**Gate** · 能从空白文件写出模型响应、解析执行、回填 `tool_call_id`、再次请求和终止这五步。说明第四轮为什么返回答案。 [U6 · Tool Use](../notes/concept-notes/U6-ToolUse与FunctionCalling.md) · [U5 · ReAct](../notes/concept-notes/U5-ReAct范式.md)

## 4. 独立扩展并验收

```bash
python3 -B -m unittest discover -s projects/react-agent -v
python3 -B projects/react-agent/agent.py --max-turns 2
```

第一条应通过基线回归用例。第二条应报告轮次上限并以状态码 1 退出。按项目中的独立练习加入「特藏资料不可续借」规则，写一条回归用例，验证它读到规则后直接回答，原有三工具路径仍然通过。 [扩展任务与验收条件](../projects/react-agent/README.md#独立练习)

**Gate** · 保存扩展前后的测试结果和一条 trace。用两分钟讲清任务、工具边界、一个失败案例及修复依据。把命令、输出和实际用例数写进学习记录。 [U10 · 评估与安全](../notes/concept-notes/U10-Agent评估与安全.md) · [U12 · 评估标准](../notes/concept-notes/U12-Agent评估标准.md) · [面试自测](../notes/interview-qa/agent-core.md) · [进度追踪](../progress/_tracker.md)

## 外部依赖练习

本地主线完成后，可以按需接一个支持工具调用的模型，沿用同一组问题对照工具选择、来源和失败行为。在线接入需要 OpenAI SDK、API Key、网络和可用模型额度。 [在线接入命令与验收](../projects/react-agent/README.md#可选接入真实模型)

- 用 `tiktoken` 数中文 token，对比不同采样参数。依赖对应 tokenizer 或模型能力。 [U1 练习](../notes/concept-notes/U1-LLM基础.md#练习必须动手)
- 换成 PDF 和向量检索，比较切分和 Top-K。依赖语料、嵌入模型与向量索引。 [U4 · RAG](../notes/concept-notes/U4-RAG基础.md) · [U41 · 项目 2](../notes/concept-notes/U41-AgentProjectPath.md#项目-2rag-知识库助手核心)
- 用框架重写循环、实现流式输出或接上可观测性，保留上述验收用例便于对照。 [工具速查](../tools/README.md) · [U35 · AgentOps](../notes/concept-notes/U35-AgentOps.md)

做完本地 Gate 后，进入[P2 检索课](../course/index.html#retrieval)用同一套资料复核候选和引用，再沿[六阶段映射](../course/MAPPING.md)继续。结合 U41 选择第二个项目，U42 把两分钟讲解扩展成系统设计问答。 [U41 · 项目路线](../notes/concept-notes/U41-AgentProjectPath.md) · [U42 · 校招面试](../notes/concept-notes/U42-InterviewGuide.md)

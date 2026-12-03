# 一方资料与源码阅读卡

由 `sources.json` 生成；上轮查阅 2026-12-02，通用基本功原文查阅 2026-12-03。只列具体读到的范围；方法与限制是课程的中文解读，不是译本、实验记录或招聘统计。

推荐：[Agent Harness 专精第一课](index.html#harness-runner) · [Claude Code](index.html#harness-claude-code) / [Pi](index.html#harness-pi) 对读。其他路线：[检索应用](index.html#track-app) · [算法/微调](index.html#track-model) · [推理](index.html#track-serving)。

## OpenAI Agents SDK · Runner 的一轮与下一步

运行 Harness · Python 源码 · OpenAI Agents SDK 维护者 · Python v0.0.17 · 204bec1b8b18（历史固定版）

**核对范围**：只读非流式 Runner.run、_run_single_turn、普通函数与 handoff、工具输出项；从官方 tools.py 的东京天气输入进入。

**读法与方法**：把同一轮的模型输出分成可分派的请求；核对调用 ID 后将观察转入下一次模型输入，再看 NextStepRunAgain、Handoff 和 FinalOutput。

**成立条件/局限**：默认文本与 run_llm_again 为本文范围；业务授权、跨进程总预算和外部登记回执不是此循环自动保证的。天气是作者固定返回，不是查询实测。

**自拟追问**：自拟：一次模型响应提出两次只读调用，交接后还剩几轮？哪个 ID 不能用来防止重复登记？

原文：[Runner.run · 预算、交接、返回](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/src/agents/run.py#L167-L285) · [作者的简短输入 · tools.py](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/examples/basic/tools.py#L14-L29) · [_run_single_turn · 输入与响应解释](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/src/agents/run.py#L755-L850) · [_run_impl · 分派顺序与默认终止](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/src/agents/_run_impl.py#L246-L364) · [普通函数分类、调用与配对](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/src/agents/_run_impl.py#L496-L600) · [ItemHelpers · 保留 call_id](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/src/agents/items.py#L296-L304) · [随版本文档 · The agent loop](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/docs/running_agents.md#the-agent-loop)

相关课：[Agent Harness 专精第一课：谁真正执行了一次登记？](index.html#harness-runner) · [Agent 必会①：谁决定下一步，谁有权真的执行？](index.html#core-loop)

## LangGraph · interrupt 怎样取得恢复值

持久运行时 · Python 源码与官方文档 · LangGraph / LangChain 维护者 · Python 1.0.10 · cdda595e6e9d；对读 Interrupts 的恢复及副作用段

**核对范围**：types.interrupt 的年龄示例与 scratchpad 分支；Pregel 对 Command(resume) 的输入处理。未运行图、存储后端或示例。

**读法与方法**：第一次无恢复值发出 GraphInterrupt。以同一线程重入节点时，按当前任务中断调用的次序取得对应恢复值。

**成立条件/局限**：内存示例不耐进程退出；持久 checkpointer 解决图的恢复，不负责跨系统去重或签发业务批准。允许同一节点多个顺序稳定的中断。

**自拟追问**：自拟：已写登记却未保存节点结果时，移动到批准后的另一个节点为什么仍可能重写？

原文：[types.interrupt · 从示例到返回/抛出分支](https://github.com/langchain-ai/langgraph/blob/cdda595e6e9d7d0f47f3ca92012fb8f1c45c1cad/libs/langgraph/langgraph/types.py#L420-L543) · [Pregel · 接入恢复命令](https://github.com/langchain-ai/langgraph/blob/cdda595e6e9d7d0f47f3ca92012fb8f1c45c1cad/libs/langgraph/langgraph/pregel/_loop.py#L639-L667) · [官方 Interrupts · Resuming interrupts 与副作用](https://docs.langchain.com/oss/python/langgraph/interrupts) · [官方 Persistence · 检查点和线程](https://docs.langchain.com/oss/python/langgraph/persistence)

相关课：[LangGraph：回执没落盘，恢复哪一步？](index.html#harness-resume) · [Agent 必会①：谁决定下一步，谁有权真的执行？](index.html#core-loop)

## Claude Code · Claude Agent SDK 客户端与 CLI 的边界

Coding agent · 公开客户端源码 / 产品文档 · Anthropic · Python SDK v0.1.10 · e2f8d814ea1b；随包 CLI 2.0.53；产品文档按查阅范围另列

**核对范围**：ClaudeSDKClient 的默认传输、query/receive_response/interrupt、消息解析；以 SDK 版本声明、官方 CLI 发布元数据及同期公开仓库界定范围。产品文档只读运行循环、会话、权限和工具前后 hooks。

**读法与方法**：从客户端发出的用户信封，跟到 CLI 回传的请求/结果 ID 与 ResultMessage；标明谁负责传输，谁实际持有内置工具。

**成立条件/局限**：客户端代码不是 CLI 核心算法；公开发布物、插件样例及当前文档都不能当成 2.0.53 逐行实现。本文不依赖非官方还原材料。

**自拟追问**：自拟：前端见到 ToolUseBlock 却没收到结果，哪些事情仍然未知？本次响应结束是否表示业务任务成功？

原文：[ClaudeSDKClient · 发送、接收与中断](https://github.com/anthropics/claude-agent-sdk-python/blob/e2f8d814ea1bbd44804cae329c0dd5a90f357df6/src/claude_agent_sdk/client.py#L87-L214) · [SubprocessCLITransport · 构造参数和连接子进程](https://github.com/anthropics/claude-agent-sdk-python/blob/e2f8d814ea1bbd44804cae329c0dd5a90f357df6/src/claude_agent_sdk/_internal/transport/subprocess_cli.py#L117-L337) · [parse_message · tool_use、tool_result 和 result](https://github.com/anthropics/claude-agent-sdk-python/blob/e2f8d814ea1bbd44804cae329c0dd5a90f357df6/src/claude_agent_sdk/_internal/message_parser.py#L43-L153) · [receive_response · 在 ResultMessage 之后 return](https://github.com/anthropics/claude-agent-sdk-python/blob/e2f8d814ea1bbd44804cae329c0dd5a90f357df6/src/claude_agent_sdk/client.py#L289-L328) · [随包 CLI 版本声明](https://github.com/anthropics/claude-agent-sdk-python/blob/e2f8d814ea1bbd44804cae329c0dd5a90f357df6/src/claude_agent_sdk/_cli_version.py) · [官方 CLI 2.0.53 包元数据（非核心源码）](https://registry.npmjs.org/@anthropic-ai%2fclaude-code/2.0.53) · [同期官方公开仓库快照 · 说明、记录、插件](https://github.com/anthropics/claude-code/tree/29a5fe7ecaee643639eec40fe0a169b650b15542) · [官方产品文档 · The agentic loop / Work with sessions](https://code.claude.com/docs/en/how-claude-code-works) · [官方工具生命周期 · PreToolUse 与 PostToolUse](https://code.claude.com/docs/en/hooks) · [官方权限规则与工作目录](https://code.claude.com/docs/en/permissions)

相关课：[读 Claude Code：Python 客户端能看见哪半个循环？](index.html#harness-claude-code)

## Pi coding agent · 从 read 到下一轮与会话树

Coding agent · 终端、会话与核心循环源码 · Pi / Earendil Works 维护者 · earendil-works/pi v1.7.0 · fb0fe823539f（2026-11-27）

**核对范围**：从 pi.dev 指向的 packages/coding-agent 入手，核对包名；只读普通文本输入、read、agent 核心循环、会话管理及交互模式的事件分支。

**读法与方法**：AgentSession 准备消息，Agent 的 runAgentLoop 执行并配对工具结果；在同一个 toolCallId 上区分 TUI 更新、上下文追加和会话条目。

**成立条件/局限**：按此版本与默认文本示例解读；扩展、工具配置、持久化模式和其他包可改变行为。单次 agent_end 不自动证明持久化、整个会话空闲或任务做对。

**自拟追问**：自拟：终端没显示最后一片输出，模型一定没读到吗？找出模型上下文和终端更新两条独立路径。

原文：[runAgentLoop / runLoop · 工具回填、截断、停止](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/agent/src/agent-loop.ts#L111-L329) · [项目官网 · 当前官方仓库入口](https://pi.dev/) · [固定版终端包名与版本](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/package.json) · [AgentSession · 准备用户输入与启动运行](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/agent-session.ts#L1958-L2217) · [Agent.prompt → runAgentLoop](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/agent/src/agent.ts#L380-L460) · [createReadToolDefinition · 读、截断、取消](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/tools/read.ts#L229-L361) · [prepareToolCall → executePreparedToolCall → createToolResultMessage](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/agent/src/agent-loop.ts#L708-L952) · [会话订阅与 message_end 写入](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/agent-session.ts#L1168-L1240) · [SessionManager.appendMessage · 父子条目与持久化](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/session-manager.ts#L1180-L1236) · [交互模式 · handleEvent 与显示结果](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/modes/interactive/interactive-mode.ts#L3616-L3875)

相关课：[读 Pi coding agent：一次 read 如何变成下一轮输入？](index.html#harness-pi)

## ReAct · 行动为何要依赖新观察

Agent 算法原论文 · Shunyu Yao 等 · ICLR 2023 · arXiv:2210.03629

**核对范围**：图 1 的提示方法/轨迹对照和 §2 方法；不要求重演作者任务。

**读法与方法**：行动改变或查询环境，新观察帮助修改计划；与仅推理或仅按动作提示区分。

**成立条件/局限**：论文使用了显式推理轨迹；本站只记录可核验的行动与观察，不要求访问模型的私有思维。任务、模型和预算不同不能移用成绩。

**自拟追问**：自拟：看到 r8 不含天数，应改哪一个请求？这一轮在什么预算下应停止？

原文：[原论文 · 图 1 与 §2](https://arxiv.org/pdf/2210.03629) · [作者项目页](https://react-lm.github.io/)

相关课：[同一笔续借，什么时候值得改计划？](index.html#harness-planning) · [Agent 必会①：谁决定下一步，谁有权真的执行？](index.html#core-loop)

## ReWOO · 先写证据依赖，再取证求解

Agent 算法原论文 · Binfeng Xu 等 · 2023 · arXiv:2305.18323

**核对范围**：图 1、图 2 的 Planner/Worker/Solver、编号证据位及与逐观察推理的对照；不涉及微调复现。

**读法与方法**：Planner 在未见工具返回时编排步骤，Worker 取证并绑定依赖，Solver 使用计划和实得证据。

**成立条件/局限**：解耦不代表可预知所有新证据，也不意味着所有工具并行或一定省时。按前置条件局部重规划是本站消融开关，不归于原方法默认保证。

**自拟追问**：自拟：如果 E2 返回附则引用而不是数值，保留哪一段计划，作废哪一段？

原文：[原论文 · 图 1–2](https://arxiv.org/pdf/2305.18323)

相关课：[同一笔续借，什么时候值得改计划？](index.html#harness-planning)

## τ-bench · 一条交互的终局与多次试验

任务级评测环境 · 原版源码与论文 · Shunyu Yao 等 / Sierra 原版 τ-bench 项目 · arXiv:2406.12045 §3；原仓 a8f3cf53cc68（2024-07-11），非 τ²-bench

**核对范围**：retail 开头两道相邻任务，Env.reset/step/calculate_reward，原论文交互、终局/所需输出与 pass^k、pass@k 定义。

**读法与方法**：从同一初库开始；比较候选实际终局与参考动作生成的终局，并检查题目规定的回答内容。逐任务聚合独立重启的试验。

**成立条件/局限**：能容许等价读轨迹，不保证所有过程政策都被裁判捕获；模拟用户不等于真实分布。附加审批偏序与副作用审计是本站设计。

**自拟追问**：自拟：两个合法只读步骤调序能否过？若先违规写再撤销，数据库相同为什么仍应阻断？

原文：[Env · 重置、分派与 calculate_reward](https://github.com/sierra-research/tau-bench/blob/a8f3cf53cc689005eed8cd6436124be36ebdc3c9/tau_bench/envs/base.py#L59-L149) · [两道只改备选偏好的零售任务](https://github.com/sierra-research/tau-bench/blob/a8f3cf53cc689005eed8cd6436124be36ebdc3c9/tau_bench/envs/retail/tasks.py#L3-L46) · [按任务与 trial 区分完整会话](https://github.com/sierra-research/tau-bench/blob/a8f3cf53cc689005eed8cd6436124be36ebdc3c9/run.py#L33-L73) · [原论文 · §3 交互、Reward 与 Metrics](https://arxiv.org/html/2406.12045#S3)

相关课：[τ-bench：什么才算办成一次？](index.html#harness-eval) · [Agent 必会②：同一个错答，四种不同归因](index.html#core-eval)

## SWE-bench · 从候选 diff 到实例判分与整轮报告

编码任务裁判 · 官方源码、数据说明与原论文 · Carlos E. Jimenez 等 / SWE-bench 维护者 / Verified 发布方 · 评测仓 02e7a74ffd0b（固定源码快照）；原论文 arXiv:2310.06770v3；Verified 发布说明 2024-08-13

**核对范围**：原论文 §2.1–2.2、§2.4 和附录 A.4；官方数据字段与 Full/Lite/Verified 口径；固定仓内的 Docker 评测分支、测试解析、判分及报告。未使用真实数据实例。

**读法与方法**：按 instance_id 关联 model_patch 和任务；在任务镜像中先尝试应用候选，再用配套评测脚本得到测试状态。用 FAIL_TO_PASS 与 PASS_TO_PASS 判 FULL；按目标实例聚合，日志推断的故障不改分母。

**成立条件/局限**：测试不等于完整需求，不用参考 diff 的文本相似度打分。数据集修订不能替代评测器版本；故障标签是诊断提示，分数不隔离模型、运行 Harness 与预算。

**自拟追问**：自拟：两个新测试都过，但一个旧格式测试回归，能否记已解决或部分通过？容器没启动和补丁没应用为什么可能都进 error_ids？

原文：[run_instance · 容器启动、候选应用、任务脚本与报告](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/run_evaluation.py#L275-L429) · [官方数据说明 · 规模和实例字段](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/docs/guides/datasets.md#L5-L60) · [任务文件 · 参考补丁、测试补丁和脚本分开](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/task/repo.py#L31-L54) · [make_test_spec · 测试脚本、镜像、两个名单与解析器](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/utils.py#L222-L273) · [grading · 两组达成率和 resolved 布尔值](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L208-L393) · [grading · 测试状态与有效日志检查](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L85-L176) · [reporting · completed、resolved、error 与附加诊断字段](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/reporting.py#L48-L159) · [infra_failure · 可疑环境故障与无法直接归因的签名](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/infra_failure.py#L21-L61) · [官方评测说明 · 交卷字段](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/docs/guides/evaluation.md#L45-L55) · [官方评测说明 · 报告文件与计数解释](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/docs/guides/evaluation.md#L137-L182) · [原论文 §2 · 从测试构造到 % Resolved 与 Lite](https://arxiv.org/html/2310.06770v3#S2) · [原论文附录 A.4 · Prediction 与 Evaluation Procedure](https://arxiv.org/html/2310.06770v3#A1.SS4) · [Verified 发布说明 · 500 题的人工筛选](https://openai.com/index/introducing-swe-bench-verified/)

相关课：[SWE-bench：怎样判定编码 Agent 的补丁解决了问题？](index.html#harness-swe-bench)

## 动手学深度学习 · 自动微分与模型选择

中文教材 · Aston Zhang、Zachary C. Lipton、Mu Li、Alexander J. Smola（D2L 作者组） · 中文站 2.0.0

**核对范围**：核对 2.5 的标量反传、梯度累积与分离计算，4.4 的训练误差、泛化及验证集小节；未通读整书。

**读法与方法**：先把向量函数化为一个标量目标，再跟踪各叶子张量的梯度；用与训练分开的数据选择模型容量。

**成立条件/局限**：同分布验证误差不能替代跨来源泛化；同一文档的近重复切片不算独立证据。

**自拟追问**：先手算 w=1 时 (3w−4)² 的梯度，再解释何时应清梯度、何时分组划分。

原文：[2.5 自动微分（选 PyTorch 标签）](https://zh.d2l.ai/chapter_preliminaries/autograd.html) · [4.4 模型选择、欠拟合和过拟合](https://zh.d2l.ai/chapter_multilayer-perceptrons/underfit-overfit.html)

相关课：[从一行预测算出梯度](index.html#tensor-grad) · [先划分事件，再评价模型](index.html#split-baseline) · [概率、统计与 ML：先写分母，再回答赢了多少](index.html#basics-stats)

## Automatic Differentiation with torch.autograd

框架文档 · PyTorch Tutorials · 页面注明更新 2024-01-16，核验 2024-11-05

**核对范围**：文档中 Computing Gradients、Disabling Gradient Tracking 和计算图的相邻段；未运行示例。

**读法与方法**：requires_grad 标记需跟踪的变量，backward 从标量沿图回传；默认梯度累加，no_grad 可在不需要反传的区域关闭记录。

**成立条件/局限**：得到 .grad 不会更新模型；eval 切换层行为与关闭梯度记录是两个动作。

**自拟追问**：对读 D2L 的数学推导并指出 PyTorch 算例哪步构图、哪步回传；在 Raschka 生成函数找到 no_grad。

原文：[官方教程 · Computing Gradients](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html)

相关课：[从一行预测算出梯度](index.html#tensor-grad)

## Hugging Face LLM Course · BPE tokenization 算法

中文课程 · Hugging Face Course 团队 · 中文官方仓库 main，查阅 2026-12-02

**核对范围**：读取官方章节源码的 BPE 训练、相邻合并与字节级说明；未使用网页视频或运行 notebook。

**读法与方法**：先规范化与预分词，再从基础符号反复合并频繁的相邻对；编码新文本时沿用学到的合并顺序。

**成立条件/局限**：字符表缺符号可能映射未知词；字节级编码改善可表示性，不保证切得短。词表一变，每 token 困惑度就不能直接横比。

**自拟追问**：手算一轮 a b a b，再看 Raschka 调用 GPT-2 tokenizer 与自己训练 tokenizer 的区别。

原文：[第 6 章 §5 中文原稿](https://github.com/huggingface/course/blob/main/chapters/zh-CN/chapter6/5.mdx)

相关课：[一个句子怎样变成训练目标](index.html#token-loss) · [LLM 必会①：一条消息怎样变成下一词预测？](index.html#core-token)

## CS336: Language Modeling from Scratch

大学公开课 · Stanford；Tatsunori Hashimoto、Percy Liang · Spring 2025 归档版

**核对范围**：核对课程主页、作业 1/2/4/5 描述和讲次；未声称完成作业或看完视频。

**读法与方法**：作业 1 将 tokenizer、模型和优化器串起来；2 转向 profiling、内核与分布式；4 处理数据；5 区分 SFT 与后续强化学习。

**成立条件/局限**：这是课程依赖图而非新手周计划；系统作业的计算资源和时间不可与纸笔练习混算。

**自拟追问**：算法岗先读 Assignment 1 概述，系统岗另读 Assignment 2；能解释一次前向后再考虑完整作业。

原文：[Spring 2025 · Assignments 与 Schedule](https://cs336.stanford.edu/spring2025/)

相关课：[先划分事件，再评价模型](index.html#split-baseline) · [首 token 为什么慢，缓存怎么算](index.html#serving-budget) · [读 LLMs-from-scratch：四个 token 到下一词 logits](index.html#guide-gpt)

## Attention Is All You Need

论文方法节 · Ashish Vaswani 等 · NeurIPS 2017；查阅 arXiv v7

**核对范围**：PDF §3.1、§3.2、§3.5：解码器遮罩、缩放点积、多头和位置编码；未复现翻译实验。

**读法与方法**：查询与键的缩放点积经 softmax 形成对值的权重；解码器遮住后续位置并错开输出 embedding，在已知训练序列上并行求表示。

**成立条件/局限**：论文模型是编码器–解码器，位置编码采用正余弦；不说明所有当代 GPT 都有编码器、用相同位置方案或能任意外推。

**自拟追问**：对照 Raschka 的可学习位置表，画第二行遮罩并手算权重。

原文：[原论文 PDF · §3](https://arxiv.org/pdf/1706.03762v7)

相关课：[实现一个看不到未来的注意力头](index.html#causal-block) · [读 LLMs-from-scratch：四个 token 到下一词 logits](index.html#guide-gpt) · [LLM 必会①：一条消息怎样变成下一词预测？](index.html#core-token)

## LoRA: Low-Rank Adaptation of Large Language Models

论文方法节 · Edward Hu 等 · arXiv v2，2021-10-16；ICLR 2022

**核对范围**：PDF §4.1 的 W₀+BA、冻结与缩放，以及合并推理的讨论；未复现特定任务指标。

**读法与方法**：将权重更新限制为低秩矩阵乘积，分开保存底座和任务增量；标准线性分支在适用条件下可在推理前合并。

**成立条件/局限**：秩、目标层、任务决定是否够用。少训练的参数不等于峰值显存或总时延同倍下降。

**自拟追问**：独立算 4096 方阵 r=8 的两块形状，再用 PEFT 的 bias、target_modules 解释分母如何变化。

原文：[PDF · §4.1 Low-Rank-Parameterized Update Matrices](https://arxiv.org/pdf/2106.09685v2)

相关课：[微调前先分清目标、权重和内存](index.html#adapt-rank) · [读 PEFT：冻结的层仍参与前向](index.html#guide-peft) · [模型算法与微调：先讲通一个训练样本](index.html#track-model) · [LLM 必会②：别把缓存、补资料和训练混为一谈](index.html#core-serving)

## QLoRA: Efficient Finetuning of Quantized LLMs

论文方法节 · Tim Dettmers、Artidoro Pagnoni、Ari Holtzman、Luke Zettlemoyer · arXiv v1，2023-05-23

**核对范围**：PDF 摘要与 §3 的 NF4、双重量化、分页优化器及计算类型；不含模型复现。

**读法与方法**：冻结低比特编码的底座，在前向等运算时以计算精度使用权重，梯度穿过底座流向适配器；量化常数也可压缩，分页优化器缓冲峰值压力。

**成立条件/局限**：论文中的显存/质量结论依赖特定模型、训练配置和硬件；存储精度、计算精度、梯度精度不能混说。

**自拟追问**：回答为什么 LoRA 本身不要求量化，为什么 4-bit 底座不等于用 4-bit 更新全部权重。

原文：[PDF · §3 QLoRA Finetuning](https://arxiv.org/pdf/2305.14314v1)

相关课：[微调前先分清目标、权重和内存](index.html#adapt-rank) · [读 PEFT：冻结的层仍参与前向](index.html#guide-peft)

## Training language models to follow instructions with human feedback

原始论文 · Long Ouyang 等 · arXiv v1，2022-03-04

**核对范围**：PDF 图 2 与方法中的 Step 1–3；未审阅所有附录或复现人评。

**读法与方法**：用示范做 SFT、用成对比较学习奖励模型、再用 PPO 更新策略，并用参照约束策略漂移。

**成立条件/局限**：偏好来自给定标注人和提示分布；学到的奖励不等于用户都认可或答案事实正确。PPO 流程不是偏好学习的唯一定义。

**自拟追问**：与 DPO 对照：圈出哪里需要显式奖励模型、哪里需要策略采样。

原文：[PDF · 图 2 与方法概览](https://arxiv.org/pdf/2203.02155v1)

相关课：[偏好对如何改变两个回答的相对概率](index.html#preference-pairs)

## Direct Preference Optimization: Your Language Model is Secretly a Reward Model

论文方法节 · Rafael Rafailov 等 · NeurIPS 2023；查阅 arXiv v3，2024-07-29

**核对范围**：PDF §3–4，特别是式 (4)、(5)、(7) 的策略/奖励重参数化。

**读法与方法**：在带 KL 正则的目标和成对偏好模型下，将奖励差写为策略相对参照的两个 log 概率比之差，直接拟合偏好对。

**成立条件/局限**：依赖偏好建模假设与数据覆盖。省去单独拟合奖励模型和 PPO 阶段，不代表不用参照、无需标注或天然没有偏差。

**自拟追问**：手算获选/落选相对参照分别是 2 和 1/2 的单对损失；说明 DPO 和 LoRA 可以组合。

原文：[PDF · §4 式 (7)](https://arxiv.org/pdf/2305.18290v3)

相关课：[偏好对如何改变两个回答的相对概率](index.html#preference-pairs)

## Efficient Memory Management for Large Language Model Serving with PagedAttention

系统论文 · Woosuk Kwon 等 · SOSP 2023；arXiv v1，2023-09-12

**核对范围**：PDF 动机、§4 块表/缓存共享及实验环境的对照说明；未复现系统评测。

**读法与方法**：拆分为定长逻辑 KV 块，以映射表分配可不连续的物理块，减少大块预留和重复存储造成的浪费。

**成立条件/局限**：仍有末块浪费、映射和调度成本。论文的多请求吞吐比较不能推出某台机器的单请求 TTFT 改善。

**自拟追问**：与 vLLM 历史实现对照第 9 个 token 为何需要下一块；列应固定的负载分布。

原文：[PDF · §4 及 §6 实验条件](https://arxiv.org/pdf/2309.06180v1)

相关课：[首 token 为什么慢，缓存怎么算](index.html#serving-budget) · [选读 vLLM：一次生成为什么要维护块表](index.html#guide-vllm) · [推理工程：先定义延迟，再谈优化](index.html#track-serving) · [LLM 必会②：别把缓存、补资料和训练混为一谈](index.html#core-serving)

## BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models

评测论文 · Nandan Thakur 等 · NeurIPS Datasets and Benchmarks 2021；arXiv v4，2021-10-21

**核对范围**：PDF 任务设置、检索架构比较、nDCG@10 的指标段和零样本跨域讨论。

**读法与方法**：在异质检索集合上对比方法而非只看单一域；以 nDCG@10 衡量上位相关文档，保留词项基线以免把更昂贵模型当作天然更好。

**成立条件/局限**：指标依赖标注覆盖、测试域与检索任务。正文研究的是检索，不是带引用生成、无答案拒答或业务转化。

**自拟追问**：对读 All-in-RAG 的答案忠实度，再解释同 Recall 的排名差异。

原文：[PDF · 评测目标与实验设置](https://arxiv.org/pdf/2104.08663v4)

相关课：[读 BEIR：同样召回，为什么排序不同](index.html#guide-beir)

## All-in-RAG · 四步构建 RAG

项目源码 · Datawhale 社区 · df20779771ce，查阅 2026-12-02

**核对范围**：核对 C1 的 LangChain 脚本、第 1 章 §3.2–3.5 和第 6 章评估维度；无安装、模型请求或输出复核。

**读法与方法**：入库与查询分离：切分文档、建向量索引、取三个候选、拼上下文再生成。对错误应分别取出候选、实际提示和答案。

**成立条件/局限**：源码的上下文只拼 page_content；提示要求有据不是引用验证器。原教程运行依赖 embedding 文件与模型配置，不是本课先修。

**自拟追问**：用上游真实问句解释在哪一步丢失片段来源，再将诊断迁移到旧课程的借阅问题。

原文：[C1 实际脚本 · 从 markdown_path 到 llm.invoke](https://github.com/datawhalechina/all-in-rag/blob/df20779771cedf72f74f2c2d83a8a706fe23a605/code/C1/01_langchain_example.py) · [四步构建 RAG · 中文](https://github.com/datawhalechina/all-in-rag/blob/df20779771cedf72f74f2c2d83a8a706fe23a605/docs/chapter1/03_get_start_rag.md) · [第 6 章 · 系统评估](https://github.com/datawhalechina/all-in-rag/blob/df20779771cedf72f74f2c2d83a8a706fe23a605/docs/chapter6/18_system_evaluation.md) · [上游中文总目录](https://github.com/datawhalechina/all-in-rag/blob/df20779771cedf72f74f2c2d83a8a706fe23a605/README.md)

相关课：[读 All-in-RAG：候选片段去了哪里](index.html#guide-rag) · [应用与 Agent：先能指出证据丢在哪](index.html#track-app) · [LLM 必会②：别把缓存、补资料和训练混为一谈](index.html#core-serving) · [Agent 必会②：同一个错答，四种不同归因](index.html#core-eval)

## BEIR · GenericDataLoader 与 EvaluateRetrieval

项目源码 · BEIR 项目维护者 / UKP · ef83d2930706，查阅 2026-12-02

**核对范围**：官方两题自定义样例、BM25 示例、data_loader.py 的 load 和 evaluation.py 的 evaluate；未拉取评测集或运行检索。

**读法与方法**：标注字典保存人工相关性，结果字典保存检索器分数；按 query 对齐，截取前 k，分指标逐题计分后汇总。

**成立条件/局限**：例子分别使用密集与词项检索；默认过滤相同 query/doc ID，不能把不同输入示例或不同分母拼成一次实验。

**自拟追问**：沿 q1 的 doc1 标注解释检索分数与 gold 的差别，再手推多相关文档分母。

原文：[真实 q1 和 qrels · 自定义样例](https://github.com/beir-cellar/beir/blob/ef83d29307061c65d04b035b4f4e7c18bd8374af/examples/retrieval/evaluation/custom/evaluate_custom_dataset.py) · [BM25 评测样例](https://github.com/beir-cellar/beir/blob/ef83d29307061c65d04b035b4f4e7c18bd8374af/examples/retrieval/evaluation/lexical/evaluate_bm25.py) · [读取 split 的代码](https://github.com/beir-cellar/beir/blob/ef83d29307061c65d04b035b4f4e7c18bd8374af/beir/datasets/data_loader.py) · [评测器与分母](https://github.com/beir-cellar/beir/blob/ef83d29307061c65d04b035b4f4e7c18bd8374af/beir/retrieval/evaluation.py)

相关课：[读 BEIR：同样召回，为什么排序不同](index.html#guide-beir) · [应用与 Agent：先能指出证据丢在哪](index.html#track-app) · [把一次源码阅读讲成可追问的面试回答](index.html#interview-proof) · [Agent 必会②：同一个错答，四种不同归因](index.html#core-eval)

## Build a Large Language Model (From Scratch) · Chapters 2–4

项目源码 · Sebastian Raschka · f03d8e8feab1，查阅 2026-12-02

**核对范围**：核对第 2–4 章公开 notebooks 的相关单元/仓库保存输出及第 4 章 gpt.py 的前向和生成；未复制书稿或运行 notebook。

**读法与方法**：移位窗口产生监督，因果多头注意力处理已知位置，GPT 输出层为每位置提供全词表 logits；简单生成只取末位置。

**成立条件/局限**：第 4 章组装正确与训练完成是两件事。该实现用学习式位置 embedding、贪心和重算前缀，不等于生产推理引擎。

**自拟追问**：追 Hello, I am，从作者保存的四个 ID 手推 logits 的三个轴；解释 mask 与位移为何都需要。

原文：[第 2 章 · GPTDatasetV1](https://github.com/rasbt/LLMs-from-scratch/blob/f03d8e8feab1afdd9ac303e3e5c4a9d0dd6397ee/ch02/01_main-chapter-code/ch02.ipynb) · [第 3 章 · CausalAttention / MultiHeadAttention](https://github.com/rasbt/LLMs-from-scratch/blob/f03d8e8feab1afdd9ac303e3e5c4a9d0dd6397ee/ch03/01_main-chapter-code/ch03.ipynb) · [第 4 章 · 示例输入及作者保存的输出](https://github.com/rasbt/LLMs-from-scratch/blob/f03d8e8feab1afdd9ac303e3e5c4a9d0dd6397ee/ch04/01_main-chapter-code/ch04.ipynb) · [汇总源码 · GPTModel.forward 与生成](https://github.com/rasbt/LLMs-from-scratch/blob/f03d8e8feab1afdd9ac303e3e5c4a9d0dd6397ee/ch04/01_main-chapter-code/gpt.py#L185-L230)

相关课：[一个句子怎样变成训练目标](index.html#token-loss) · [实现一个看不到未来的注意力头](index.html#causal-block) · [读 LLMs-from-scratch：四个 token 到下一词 logits](index.html#guide-gpt) · [模型算法与微调：先讲通一个训练样本](index.html#track-model) · [把一次源码阅读讲成可追问的面试回答](index.html#interview-proof) · [LLM 必会①：一条消息怎样变成下一词预测？](index.html#core-token)

## PEFT · Quicktour / LoRA Linear

项目源码 · Hugging Face PEFT 维护者 · v0.14.0

**核对范围**：Quicktour 训练/推理两例、LoraConfig 的 r/target_modules/bias、LoRA 指南初始化与 layer.py 标准 Linear.forward、get_delta_weight。

**读法与方法**：配置决定改造哪些层，标准未合并分支在基座前向结果上加缩放的低秩输出；默认 B 从零开始，让初始增量为零。

**成立条件/局限**：默认分支、合并、禁用和 DoRA 并非同一条路径。适配器权重通常仍需匹配底座。教程里的训练/推理示例也用了不同模型。

**自拟追问**：在矩阵例中画 W、A、B 三个形状，解释为什么冻结的层还在做乘法。

原文：[Quicktour · Train 与 Inference](https://github.com/huggingface/peft/blob/v0.14.0/docs/source/quicktour.md) · [LoraConfig · 层选择/秩/bias](https://github.com/huggingface/peft/blob/v0.14.0/src/peft/tuners/lora/config.py) · [Linear.forward 的分支](https://github.com/huggingface/peft/blob/v0.14.0/src/peft/tuners/lora/layer.py#L597-L640) · [LoRA 指南 · 初始化和变体](https://github.com/huggingface/peft/blob/v0.14.0/docs/source/developer_guides/lora.md)

相关课：[微调前先分清目标、权重和内存](index.html#adapt-rank) · [读 PEFT：冻结的层仍参与前向](index.html#guide-peft) · [模型算法与微调：先讲通一个训练样本](index.html#track-model) · [把一次源码阅读讲成可追问的面试回答](index.html#interview-proof) · [LLM 必会②：别把缓存、补资料和训练混为一谈](index.html#core-serving)

## vLLM · 离线推理、调度与块管理

项目源码 · 选读 · vLLM 项目维护者 · v0.6.4（历史版），查阅 2026-12-02

**核对范围**：examples/offline_inference.py、Scheduler._schedule_prefills、core/block_manager.py 的 allocate/append_slots；未读完整 GPU 内核、未启动服务。

**读法与方法**：一次 generate 可提交多条提示，内部按等待队列、token 预算与可分配块做调度，逻辑块表随各序列增长。

**成立条件/局限**：源码阅读能说明决策地点，不能给出实际端到端延迟或证明最新版保留相同路径。论文本身也有指定负载与硬件。

**自拟追问**：手算块长 4 时第 9 个 token 所需容量，接到 TTFT/吞吐是否可能反向变化的问题。

原文：[四条 prompts · 离线接口](https://github.com/vllm-project/vllm/blob/v0.6.4/examples/offline_inference.py) · [Scheduler._schedule_prefills](https://github.com/vllm-project/vllm/blob/v0.6.4/vllm/core/scheduler.py#L843-L924) · [Block manager · allocate 与 append_slots](https://github.com/vllm-project/vllm/blob/v0.6.4/vllm/core/block_manager.py#L147-L253)

相关课：[首 token 为什么慢，缓存怎么算](index.html#serving-budget) · [选读 vLLM：一次生成为什么要维护块表](index.html#guide-vllm) · [推理工程：先定义延迟，再谈优化](index.html#track-serving)

## 算法和模型评测实习生（J90513）

岗位正文 · 实习 · 百度校园招聘 · 北京市 · 页面日期 2026-07-21；查阅 2026-12-02

**核对范围**：读取职位标题、项目类型、地区、工作职责与要求；未查询或确认招聘状态。

**读法与方法**：职位明确涉及复核标注质量、建设评测集、制定方案、自动化评测与分析报告，并要求 Python。

**成立条件/局限**：这是模型评测实习，不是所有 Agent 应用岗位的共同硬性要求；其他地区与学历条件不能从一条外推。

**自拟追问**：用 BEIR qrels 与 All-in-RAG 的错误定位演示如何定义指标和误答。课程建议与原岗位职责分开。

原文：[百度一方职位正文](https://talent.baidu.com/jobs/detail/INTERN/904e2579-098e-436c-b5ee-04fda8473ce8)

相关课：[应用与 Agent：先能指出证据丢在哪](index.html#track-app)

## 代码智能体大模型架构实习生（J101404）

岗位正文 · 实习 · 百度校园招聘 · 北京市 · 页面日期 2026-07-21；查阅 2026-12-02

**核对范围**：读取日常实习类型、地区、后训练/调试职责和在读硕士或博士等要求。

**读法与方法**：职责连接数据清洗、去重、SFT 与评测流程及训练/推理调试；部分后训练实战在加分项列出。

**成立条件/局限**：这是特定团队的交叉岗位；阅读张量代码不代表完成分布式训练，也不是全部算法岗的学历门槛。

**自拟追问**：Raschka 走形状、PEFT 看可训练参数、讲清一次开发/测试泄漏；个人读码笔记是可核验但有限的证据。

原文：[百度一方职位正文](https://talent.baidu.com/jobs/detail/INTERN/397771ff-709c-42f5-9fd7-2e4112e0768d)

相关课：[模型算法与微调：先讲通一个训练样本](index.html#track-model)

## 深圳-AI infra 推理工程师（基座研发方向，J101222）

岗位正文 · 校招 · 百度校园招聘 · 深圳市 · 页面日期 2026-07-21；查阅 2026-12-02

**核对范围**：读取校招标识、地区、引擎开发/计算优化职责和批调度、缓存传输及 GPU 技能要求。

**读法与方法**：岗位将推理引擎、GPU 计算/通信优化、批调度与缓存管理放在同一职责链条。

**成立条件/局限**：CPU 上的公式和历史代码阅读只是先修，不等同于实际 GPU 优化；不声称此岗位仍开放。

**自拟追问**：以一张块表和计时口径说明能解释的部分、尚不能拿经验支撑的部分。

原文：[百度一方职位正文](https://talent.baidu.com/jobs/detail/GRADUATE/d34cbaff-ddab-41ba-b043-5f8529fec40e)

相关课：[推理工程：先定义延迟，再谈优化](index.html#track-serving)

## Python asyncio · 谁驱动协程，谁收到取消

标准库文档 · Python 文档维护者 · Python 3.12 · 查阅 2026-12-03

**核对范围**：Coroutines、Creating Tasks、Task Cancellation、Running Tasks Concurrently、Eager Task Factory 的相关段；未运行代码。

**读法与方法**：分开协程对象、调度的 Task 和等待者，再沿默认 gather 的普通异常及 Task 的取消路径往外走。

**成立条件/局限**：裸调用不等于调度；eager task factory 可改变开始时序。取消需要参与者配合，不能依此推断已经提交的业务效果。

**自拟追问**：失败的是一路查询，不是整个事件循环。另一个任务还会做什么？

原文：[Coroutines / Creating Tasks](https://docs.python.org/3.12/library/asyncio-task.html#coroutines) · [Task Cancellation 与 TaskGroup](https://docs.python.org/3.12/library/asyncio-task.html#task-cancellation) · [Running Tasks Concurrently · asyncio.gather](https://docs.python.org/3.12/library/asyncio-task.html#running-tasks-concurrently) · [Eager Task Factory · 时序变化条件](https://docs.python.org/3.12/library/asyncio-task.html#eager-task-factory)

相关课：[Python / TS 读码：调用、等待和取消不是同一件事](index.html#basics-runtime)

## MDN / TypeScript Handbook · 调用返回 Promise 之后

Web 文档与语言手册 · MDN Web Docs 与 TypeScript 文档维护者 · 英文在线版 · 查阅 2026-12-03

**核对范围**：async function 的 Description，await 的控制流段，Promise.all 的返回值与拒绝，AbortController.abort 的方法与参数，TS 的 Promise 返回类型。

**读法与方法**：先画出调用至首个 await 的同步前缀，再跟下一段继续、聚合拒绝与能向具体操作发送的取消信号。

**成立条件/局限**：Promise<T> 是类型标注，不提供取消机制。AbortController 只影响支持信号的操作，不能撤销远程提交。

**自拟追问**：await 一个已经兑现的 Promise，会不会立即打印它后面的那一行？

原文：[MDN async function · Description](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/async_function#description) · [MDN await · Control flow effects of await](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/await#control_flow_effects_of_await) · [MDN Promise.all · Description](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Promise/all#description) · [MDN AbortController.abort · Syntax 与 Parameters](https://developer.mozilla.org/en-US/docs/Web/API/AbortController/abort#syntax) · [TS Handbook · Functions Which Return Promises](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#functions-which-return-promises)

相关课：[Python / TS 读码：调用、等待和取消不是同一件事](index.html#basics-runtime)

## 从查重键到 ready 队列：散列、堆与拓扑序

开放教材与标准库文档 · Pat Morin；Sedgewick / Wayne 的 Algorithms, 4th edition 教学站；Python 文档维护者 · Open Data Structures Python 版 · Algorithms, 4th ed. · Python 3.12；查阅 2026-12-03

**核对范围**：散列表 §5.1 ChainedHashTable 的期望成本；deque 的端点与 list.pop(0) 成本对比；heapq 的堆顶及同优先级条目；TopologicalX 的队列式算法和复杂度说明。

**读法与方法**：先说明哈希的假设，再区分入度决定的可运行资格和队列/堆决定的先后。

**成立条件/局限**：链式散列表是分析范例，不是 CPython dict 的实现说明。拓扑顺序不安排现实的失败、并发额度或人工批准。

**自拟追问**：优先级最高的节点有未完成前驱；要改堆键还是先保持它未就绪？

原文：[Open Data Structures §5.1 · ChainedHashTable](https://opendatastructures.org/ods-python/5_1_ChainedHashTable_Hashin.html) · [Python collections.deque · 端点操作](https://docs.python.org/3.12/library/collections.html#collections.deque) · [Python heapq · Priority Queue Implementation Notes](https://docs.python.org/3.12/library/heapq.html#priority-queue-implementation-notes) · [Princeton Algorithms · TopologicalX 类说明](https://algs4.cs.princeton.edu/code/javadoc/edu/princeton/cs/algs4/TopologicalX.html)

相关课：[数据结构与复杂度：先定键、再定谁可以先做](index.html#basics-structures)

## Python subprocess · 区分没启动与已退出

标准库文档 · Python 文档维护者 · Python 3.12 · 查阅 2026-12-03

**核对范围**：Using the subprocess Module 中 run 的输入/捕获与 CompletedProcess.returncode；Exceptions 中启动错误和退出失败。

**读法与方法**：先区分创建子进程的异常与已运行程序的退出码，再对照 stdin、stdout、stderr 及协议校验。

**成立条件/局限**：stderr 不等于失败，exit 0 不认证业务结果；shell 与不经过 shell 的启动边界不同。

**自拟追问**：如果错误是启动指定解释器失败，还会有目标程序的退出状态吗？

原文：[Using the subprocess Module · run 和标准流](https://docs.python.org/3.12/library/subprocess.html#using-the-subprocess-module) · [CompletedProcess.returncode](https://docs.python.org/3.12/library/subprocess.html#subprocess.CompletedProcess.returncode) · [Exceptions · 启动和非零退出](https://docs.python.org/3.12/library/subprocess.html#exceptions)

相关课：[OS、网络与调试：日志排除了哪一层？](index.html#basics-system)

## RFC 9110 / Resource Timing · 客户端看见了哪一跳

协议规范 · IETF HTTP 工作组；W3C Web Performance 工作组 · RFC 9110（2022-06）· W3C Resource Timing Level 2；查阅 2026-12-03

**核对范围**：RFC 9110 §3.3、§4.2.2、§9.2.2、§15.6.5；Resource Timing 的 DNS、请求与响应时间字段。

**读法与方法**：标清一次请求的对端和阶段；区分客户端未收到应答、已经收到网关的 504，以及独立的业务回执。

**成立条件/局限**：资源计时不是业务审计；复用连接、其他 HTTP 版本或代理会改变可见阶段。幂等指请求的预期效果，不保证只收一条响应。

**自拟追问**：已收到 504 时，为什么还可能在权威登记表里查到一笔？

原文：[RFC 9110 §3.3 · Connections, Clients, and Servers](https://www.rfc-editor.org/rfc/rfc9110.html#section-3.3) · [RFC 9110 §4.2.2 · https URI Scheme](https://www.rfc-editor.org/rfc/rfc9110.html#section-4.2.2) · [RFC 9110 §9.2.2 · Idempotent Methods](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) · [RFC 9110 §15.6.5 · 504 Gateway Timeout](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.5) · [W3C Resource Timing · 从 domainLookupStart 对照后续字段](https://www.w3.org/TR/resource-timing-2/#dom-performanceresourcetiming-domainlookupstart)

相关课：[OS、网络与调试：日志排除了哪一层？](index.html#basics-system)

## Pro Git / pip · 源码快照与依赖锁定都要看

一方手册 · Scott Chacon 与 Ben Straub；PyPA pip 维护者 · Pro Git 2nd ed. 在线版 · pip stable 文档；查阅 2026-12-03

**核对范围**：Pro Git The Three States、Fetching and Pulling/Pushing to Your Remotes；pip Repeatable Installs 的固定版本与哈希检查。

**读法与方法**：对照工作树、暂存、HEAD 与远端的快照，再另外问解释器、平台和依赖有没有固定。

**成立条件/局限**：锁定依赖不锁输入、硬件或服务版本；这里只教学，不对任何实际远端操作。

**自拟追问**：两台机器同一提交，只有一台导入失败，要什么版本和日志才可定位？

原文：[Pro Git · The Three States](https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F#_the_three_states) · [Pro Git · Working with Remotes](https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes#_fetching_and_pulling) · [pip · Pinning the package versions](https://pip.pypa.io/en/stable/topics/repeatable-installs/#pinning-the-package-versions) · [pip · Hash-checking](https://pip.pypa.io/en/stable/topics/repeatable-installs/#hash-checking)

相关课：[OS、网络与调试：日志排除了哪一层？](index.html#basics-system)

## PostgreSQL · 联接与聚合不等于写入去重

数据库官方教程与参考 · PostgreSQL Global Development Group · PostgreSQL 18 文档 · 查阅 2026-12-03

**核对范围**：教程 §2.6 联接、§2.7 聚合、§3.4 事务；参考 §9.21 的 COUNT 两种签名与 §5.5.3 唯一约束。

**读法与方法**：先展开联接行，标出补 NULL 的一行，再按组分别数行、非空键和不同业务键；另看写入事务的作用域。

**成立条件/局限**：普通唯一约束默认把多个 NULL 看作不同值；事务与唯一约束不自动覆盖外部服务或保证端到端恰好一次。

**自拟追问**：要留下无事件任务同时只数 reply，过滤应放在 ON 还是 WHERE？

原文：[§2.6 · Joins Between Tables](https://www.postgresql.org/docs/18/tutorial-join.html) · [§2.7 · Aggregate Functions（GROUP BY、WHERE、HAVING）](https://www.postgresql.org/docs/18/tutorial-agg.html) · [§9.21 · Aggregate Functions（COUNT）](https://www.postgresql.org/docs/18/functions-aggregate.html) · [§3.4 · Transactions](https://www.postgresql.org/docs/18/tutorial-transactions.html) · [§5.5.3 · Unique Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html#DDL-CONSTRAINTS-UNIQUE-CONSTRAINTS)

相关课：[数据与 SQL：一行、一次调用和一项任务怎么数？](index.html#basics-sql)

## scikit-learn · 先问精确率、召回率各数谁

开源库用户指南 · scikit-learn 维护者 · 稳定版 User Guide · 查阅 2026-12-03

**核对范围**：Model evaluation 中 Balanced accuracy score 的不均衡说明、Precision, recall and F-measures 的定义与阈值口径；未调用指标库。

**读法与方法**：先画真实值×预测值的小表，写出各条件分母并报告类别数；不要用一个全体均值遮少数类。

**成立条件/局限**：在没有预测正例时精确率的数学分母是 0；实现的回退值不是新观测，课堂不规定生产阈值。

**自拟追问**：准确率降了但找回更多紧急工单，怎样按错过与误报的代价选择？

原文：[Model evaluation · Precision, recall and F-measures](https://scikit-learn.org/stable/modules/model_evaluation.html#precision-recall-and-f-measures) · [Model evaluation · Balanced accuracy score](https://scikit-learn.org/stable/modules/model_evaluation.html#balanced-accuracy-score)

相关课：[概率、统计与 ML：先写分母，再回答赢了多少](index.html#basics-stats)

## NIST / statsmodels · 同题配对只看分歧方向

统计方法与软件参考 · NIST Dataplot；statsmodels 维护者 · NIST McNemar Test · statsmodels 稳定版文档；查阅 2026-12-03

**核对范围**：NIST Dataplot 的成对二值列联表与分歧计数；statsmodels mcnemar 的 exact 参数、精确二项统计量与原假设。

**读法与方法**：一个任务一对结果，先报告同对、同错、仅 A 对和仅 B 对；小例只用等概率方向手推双侧尾概率。

**成立条件/局限**：准确率之差不是推广保证；原假设下的尾概率不是原假设为真的概率。同来源或重复任务需保留分组。

**自拟追问**：两版总体答对数不变，改变共同答对数后，分歧对数还相同吗？

原文：[NIST Dataplot · McNemar Test（paired binomial）](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/mcnemar.htm) · [statsmodels.mcnemar · 2×2 表与 exact 参数](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html)

相关课：[概率、统计与 ML：先写分母，再回答赢了多少](index.html#basics-stats)

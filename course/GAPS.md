# 岗位能力与选课依据

## Agent Harness 专精：从原审阅到现在能读什么

[第一课：谁真正执行了一次登记？](index.html#harness-runner) · [正式站](index.html) · [离线版](offline.html) · [按源码位置找项目](PROJECTS.md)

**原判断：入门够，专精还差一条完整论证。** 审阅针对前版 41 课 / 73 题，查看目录、题目主题与 19 张来源卡，重点阅读工具循环、运行时、上下文、规划、审批、长程、验证与评测等 13 节。五份项目精读原来集中在检索、模型和推理引擎；不能据此断言全部 U 笔记缺深度。本次定向对读旧课及 U7/U20/U21/U22/U23/U33，实际调整如下，不是框架横评。

| 原来已经有，不重教 | 原判断中尚缺的能力 → 本次阅读入口 |
| --- | --- |
| [tool-loop 的四行 trace](index.html#tool-loop--trace)、[runtime 的职责](index.html#runtime--layers)；[U20 §4](../notes/concept-notes/U20-编程Agent内部原理.md)、[U23 §2/§6](../notes/concept-notes/U23-HarnessEngineering.md) 已有工具与分层 | 找到真实调用分支：[Runner](index.html#harness-runner--source-walk) 的回填/交接/预算；相同只读问题对照 [Claude Code 的客户端边界](index.html#harness-claude-code) 与 [Pi 的核心循环](index.html#harness-pi)。 |
| [context 的压缩包](index.html#context--compaction)、[长任务](index.html#long-loop--state)、[审批](index.html#approvals--approval)、[部署](index.html#deployment--architecture) 已讲本地事务不能覆盖外部写；[U21 §6](../notes/concept-notes/U21-LoopEngineering.md)、[U22 §6](../notes/concept-notes/U22-ContextEngineering.md) 可查交接与压缩 | 从 [LangGraph 固定版 interrupt](index.html#harness-resume--interrupt) 找出重入位置；用 [t0–t4 的两本账](index.html#harness-resume--boundary) 区分查证、同键幂等重试与人工处理。亦更正 [U33](../notes/concept-notes/U33-HumanInTheLoop.md) 的“每节点只能中断一次”旧说。 |
| [reasoning](index.html#reasoning--votes) 已有依赖、投票和错误多数；[U7 §5、§8.2](../notes/concept-notes/U7-Planning与Reasoning.md) 已有回溯与就绪节点 | [同预算算法手推](index.html#harness-planning--normal)：正常规则与[缺附则的反例](index.html#harness-planning--replan)，区分 固定 / ReAct / ReWOO；只把预算给可纠错的额外审校，不花票数买授权。 |
| [eval-basics](index.html#eval-basics--metrics) 已讲分母与等价轨迹，[BEIR](index.html#guide-beir) 会测检索 | [τ-bench 原版任务级导读](index.html#harness-eval)：从参考终局到必要过程、逐题 pass@k / pass^k，再到[只开一个策略的消融](index.html#harness-eval--ablation)。借阅、计算与填表数字均为教学例。 |

**偏系统**：Runner → LangGraph 恢复 → τ-bench。**偏 Agent 算法**：P1 四行 trace（或跳读 Runner 的四轮账）→ 同预算重规划/验证 → τ-bench。**编码 Agent 收尾**：对读 Claude Code / Pi 后，接 [SWE-bench：怎样判定编码 Agent 的补丁解决了问题？](index.html#harness-swe-bench)。上一版已经有终局与公平消融；新课只补代码修复特有的两组测试、补丁应用、评测环境与分母，不另做同预算实验。原论文卡保留；[U10 §8/§12](../notes/concept-notes/U10-Agent评估与安全.md) 的伪接口、混用数据集的命令和无来源评分已更正。

**毕业自查**：[四问](index.html#harness-swe-bench--graduation)。读码卡住回 [Pi 回填](index.html#harness-pi--events) 或 [Claude Code 客户端](index.html#harness-claude-code--client)；系统故障回 [LangGraph 的两本账](index.html#harness-resume--boundary)；算法取舍回 [同预算重规划](index.html#harness-planning--replan)；评测归因回 [τ-bench 消融](index.html#harness-eval--ablation) 与 [补丁报告](index.html#harness-swe-bench--report)。[四问讲稿](index.html#interview-proof--scripts) 可用于面试复述。

**仍不充分的部分**：纸上定位不了真实故障频率、恢复 SLO 或并发存储在生产负载下的表现；研究岗还需概率统计、真实任务分布上的重复实验与不确定性分析，做策略训练的岗位另需优化和训练基础。GPU 内核/分布式训练不在专精主线上。也不能替代真实仓库的审查、回归排查和发布维护。本轮未运行站点、测试、训练、benchmark 或上游示例；不能把阅读记作生产经历。

## 原有模型、RAG 与推理岗位对照（保留）

**原 Agent 课够做应用入门，不够单独覆盖模型算法或推理工程。** 原工作树有 25 节课、45 道站内题、六项 P1–P6 借阅演示、43 个 U 单元、22 份面试材料、8 份工具速查和六张论文导读。它擅长工具、证据、审批与恢复；看懂真实训练样本、偏好损失、KV 内存和多相关文档指标，还需要不同的材料。此次只新增中文课文、纸笔自测、上游项目导读与求职路线；不交付自制模型、评测台或本地跑分。

## 职位正文 → 能力 → 课程 → 面试官如何核验

这三个样本来自同一家机构。页面均标明 **2026-07-21**，课程查阅于 **2026-12-02**。职位名、地区、实习/校招、职责取自官方正文；推荐读法及门槛来自本课程。不能据此推断其他岗位、薪酬或当前招聘状态。

| 一方职责及地区/类型 | 从中选取的能力 | 现有内容与缺口 → 建议选读 | 能展示的个人阅读证据；没有覆盖什么 |
| --- | --- | --- | --- |
| [J90513 · 算法和模型评测实习生](https://talent.baidu.com/jobs/detail/INTERN/904e2579-098e-436c-b5ee-04fda8473ce8)，北京日常实习：复核标注质量、建设评测集和自动化评测、分析模型效果 | Python 数据处理；知道题目、相关性和回答质量是三层对象 | P1 工具、P2 候选已具备；补 [All-in-RAG](index.html#guide-rag)、[BEIR](index.html#guide-beir) 与[应用周路线](index.html#track-app) | 指出上游示例在哪一行只拼正文；手算同召回不同排序，指出无答案分母。不是已做业务评测或所有 Agent 岗要求。 |
| [J101404 · 代码智能体大模型架构实习生](https://talent.baidu.com/jobs/detail/INTERN/397771ff-709c-42f5-9fd7-2e4112e0768d)，北京日常实习：轨迹清洗去重、后训练与推理调试；正文有硕博在读与投入限制 | 按组划分、目标移位、参数冻结、损失与诊断 | U30/U32 有训练概念；补 [Raschka 2–4 章](index.html#guide-gpt)、[PEFT](index.html#guide-peft)、[DPO](index.html#preference-pairs) 与[算法周路线](index.html#track-model) | 标出 [B,T,V] 的三个轴，画一层低秩分支并算分母。不能以阅读宣称有大规模后训练、分布式或研究经历。 |
| [J101222 · AI infra 推理工程师](https://talent.baidu.com/jobs/detail/GRADUATE/d34cbaff-ddab-41ba-b043-5f8529fec40e)，深圳校招：计算/通信、GPU 优化、批调度与 Cache 池化传输 | 区分排队、prefill/decode；内存布局与测量口径 | U28/P5 有调用成本和推理概述；补 [KV 预算](index.html#serving-budget)、[vLLM 历史代码](index.html#guide-vllm)、[推理周路线](index.html#track-serving) | 手推第 9 个 token 的块分配，解释吞吐上升而首 token 变慢。不能替代岗位要求的 CUDA/C++/性能剖析实战。 |

## 为什么选这几套，不做“全部必读”

- **应用最短**：中文 All-in-RAG 第 1 章的实际问句 → BEIR 的 q1 与 qrels。前者解释证据如何进入提示，后者只测检索；即便 nDCG 提高，也须另看答案是否有据，拒答是否合理。扩展再看 All-in-RAG 第 6 章和 BEIR 论文。
- **算法最短**：D2L 中文自动微分 → Raschka 一个输入的章节链 → LoRA 原式与 PEFT 配置。原 Transformer 是编码器/解码器配正余弦位置，Raschka 用 decoder-only 与学习式位置；相同的注意力机制不等于同一种模型。需要偏好目标时才对读 InstructGPT 的奖励模型/PPO 与 DPO 的离线成对目标；研究扩展再看 CS336 的完整作业。
- **系统最短**：Raschka 的无缓存生成循环 → KV 预算 → vLLM 的请求和块表。论文解释特定设置下的分页收益，历史源码展示实际管理分支；单请求延迟、并发吞吐与显存峰值都不能由一张块表直接报出。GPU 内核/多机研究不列入入门要求。

[上游项目精读（含原五份项目）](PROJECTS.md) · [原始资料与核对范围](READINGS.md) · [模拟面试与诚实简历](index.html#interview-proof)。年度目录和早期笔记仍为延伸索引，不是本次核对的一方来源清单。

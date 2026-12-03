# 上游项目精读：先读 Agent Harness

**建议第一课：[谁真正执行了一次登记？](index.html#harness-runner)**。运行 Harness 管理实际行动，评测环境提供可重置的世界和任务裁判。下表不是五种可互换的框架。每项只读标出的切片，不复刻、不安装；借阅和只读 README 的轨迹是本站自拟。

| 角色 / 要回答的问题 | 固定上游入口 | 中文精读 |
| --- | --- | --- |
| OpenAI Agents SDK：普通工具、交接、最终输出分别从哪一支走？ | [v0.0.17 Runner.run](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/src/agents/run.py#L167-L285) → [结果与工具请求配对](https://github.com/openai/openai-agents-python/blob/204bec1b8b183d6164381f22803171349b2edef0/src/agents/_run_impl.py#L533-L600) | [网页](index.html#harness-runner) · [讲义](lessons/harness-runner.md) |
| LangGraph：恢复的是线程状态、节点还是指令位置？ | [1.0.10 interrupt 的实现与示例](https://github.com/langchain-ai/langgraph/blob/cdda595e6e9d7d0f47f3ca92012fb8f1c45c1cad/libs/langgraph/langgraph/types.py#L420-L543) | [网页](index.html#harness-resume) · [讲义](lessons/harness-resume.md) |
| Claude Code：正式公开的 Python 代码如何与 CLI 交换消息？ | [Agent SDK v0.1.10 客户端](https://github.com/anthropics/claude-agent-sdk-python/blob/e2f8d814ea1bbd44804cae329c0dd5a90f357df6/src/claude_agent_sdk/client.py#L87-L214) → [消息解析](https://github.com/anthropics/claude-agent-sdk-python/blob/e2f8d814ea1bbd44804cae329c0dd5a90f357df6/src/claude_agent_sdk/_internal/message_parser.py#L43-L153)；[官方循环文档](https://code.claude.com/docs/en/how-claude-code-works)，**不是 CLI 核心源码** | [网页](index.html#harness-claude-code) · [讲义](lessons/harness-claude-code.md) |
| Pi coding agent：同一道只读题，哪行把 read 结果放回模型上下文？ | [官网](https://pi.dev/) → [v1.7.0 核心循环](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/agent/src/agent-loop.ts#L250-L329) → [read 工具](https://github.com/earendil-works/pi/blob/fb0fe823539f6d04850f6e34748c01f01f212e1f/packages/coding-agent/src/core/tools/read.ts#L229-L361) | [网页](index.html#harness-pi) · [讲义](lessons/harness-pi.md) · [两者不能互推什么](index.html#harness-pi--compare) |
| τ-bench：从真实任务注释生成目标终库，而非部署服务 | [原版零售任务](https://github.com/sierra-research/tau-bench/blob/a8f3cf53cc689005eed8cd6436124be36ebdc3c9/tau_bench/envs/retail/tasks.py#L3-L46) → [终局计分](https://github.com/sierra-research/tau-bench/blob/a8f3cf53cc689005eed8cd6436124be36ebdc3c9/tau_bench/envs/base.py#L107-L149)；[原论文 §3](https://arxiv.org/html/2406.12045#S3) | [网页](index.html#harness-eval) · [讲义](lessons/harness-eval.md) |
| SWE-bench：给定 patch，怎样区分修好了、回归了和没能评？ | [固定版 run_instance](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/run_evaluation.py#L275-L429) → [终局判分](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/grading.py#L288-L393) → [整轮报告](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/swebench/harness/reporting.py#L48-L159) | [网页](index.html#harness-swe-bench) · [讲义](lessons/harness-swe-bench.md) · [数据说明与原论文](index.html#source-swe-bench) |

算法支线：[同预算手推三条策略](index.html#harness-planning) · [Markdown](lessons/harness-planning.md)；对照 [ReAct 图 1](https://arxiv.org/pdf/2210.03629) 与 [ReWOO 图 1–2](https://arxiv.org/pdf/2305.18323)。若前置条件不会改变，固定流程常已足够。

## 保留的五份模型、RAG 与推理导读

**只读，不先装环境。** 第一次只追一个输入，画出中间对象；能够解释一处设计取舍和一个失败条件即可停。左边的中文讲解是本站原创，外部链接指向上游特定版本的源码，不是执行入口。所有题目均为自拟。

| 方向 / 先修 | 先读哪个上游位置 | 中文导读（无需网络） | 离开源码前应能回答 |
| --- | --- | --- | --- |
| 应用 / Python 列表与字典 | Datawhale [C1 最小 RAG 脚本](https://github.com/datawhalechina/all-in-rag/blob/df20779771cedf72f74f2c2d83a8a706fe23a605/code/C1/01_langchain_example.py)：从原问句找到 `docs_content` | [网页课](index.html#guide-rag) · [Markdown](lessons/guide-rag.md) | 相关候选已命中，为什么最后仍可能没有可复核引用？ |
| 检索评测 / 理解候选与标注 | BEIR [自定义两题样例](https://github.com/beir-cellar/beir/blob/ef83d29307061c65d04b035b4f4e7c18bd8374af/examples/retrieval/evaluation/custom/evaluate_custom_dataset.py)：只追 q1 → doc1，再看 BM25 的评测器 | [网页课](index.html#guide-beir) · [Markdown](lessons/guide-beir.md) | 同一相关文档从第 5 名到第 1 名，哪项指标不变？ |
| 模型算法 / 张量形状和分词 | Sebastian Raschka [第 2 章滑窗](https://github.com/rasbt/LLMs-from-scratch/blob/f03d8e8feab1afdd9ac303e3e5c4a9d0dd6397ee/ch02/01_main-chapter-code/ch02.ipynb)，到 [第 4 章汇总源码](https://github.com/rasbt/LLMs-from-scratch/blob/f03d8e8feab1afdd9ac303e3e5c4a9d0dd6397ee/ch04/01_main-chapter-code/gpt.py) | [网页课](index.html#guide-gpt) · [Markdown](lessons/guide-gpt.md) | 为什么 4 个 token 会有 4 行 logits，生成却只取最后一行？ |
| 微调 / 线性层与矩阵乘法 | Hugging Face PEFT [Quicktour](https://github.com/huggingface/peft/blob/v0.14.0/docs/source/quicktour.md) 到 [未合并的 Linear.forward](https://github.com/huggingface/peft/blob/v0.14.0/src/peft/tuners/lora/layer.py#L597-L640) | [网页课](index.html#guide-peft) · [Markdown](lessons/guide-peft.md) | 原权重被冻结后为什么还需前向？参数比例能说明显存比例吗？ |
| 推理选读 / KV、批与延迟 | vLLM v0.6.4 [离线接口](https://github.com/vllm-project/vllm/blob/v0.6.4/examples/offline_inference.py) 到 [块表与追加](https://github.com/vllm-project/vllm/blob/v0.6.4/vllm/core/block_manager.py#L147-L253) | [网页课](index.html#guide-vllm) · [Markdown](lessons/guide-vllm.md) | 为什么一次提交四条 prompt 不能说明每条的首 token 时间？ |

**按岗位挑一对，而不是五个都啃。** 应用/评测选 All-in-RAG + BEIR；算法先 Raschka，再按需 PEFT；系统先 Raschka 的生成循环，再 vLLM。旧 P1–P6 是本仓已有的借阅教学演示，并非这五个项目的实现。完整原文链接、核对范围和对照论文见 [READINGS.md](READINGS.md)。

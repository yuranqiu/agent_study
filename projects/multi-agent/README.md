# P3 · Multi-Agent 协作系统

> 研究员查规则，写作者根据任务拟公告，审校员比对原始证据。看清一条交接如何把错误草稿退回并修正。

[项目索引](../README.md) · [U9 · Multi-Agent](../../notes/concept-notes/U9-MultiAgent系统.md) · [LangGraph 速查](../../tools/langchain-guide.md)

## 本地参考实现

在仓库根目录运行。需要 `uv`，命令使用 Python 3.12 和 LangGraph 1.0.10。三种 [公告简报](briefs.json) 只引用 [P1 规则](../react-agent/rules.json)。首次安装 Python 或框架可能需要联网，运行角色逻辑只用本地数据。

```bash
uv run --no-project --python 3.12 --with 'langgraph==1.0.10' -- python -B projects/multi-agent/workflow.py --trace
uv run --no-project --python 3.12 --with 'langgraph==1.0.10' -- python -B projects/multi-agent/workflow.py revise --trace
uv run --no-project --python 3.12 --with 'langgraph==1.0.10' -- python -B projects/multi-agent/workflow.py revise --max-drafts 1 --trace
uv run --no-project --python 3.12 --with 'langgraph==1.0.10' -- python -B projects/multi-agent/workflow.py missing --trace
uv run --no-project --python 3.12 --with 'langgraph==1.0.10' -- python -B -m unittest discover -s projects/multi-agent -v
```

| 简报 | 预期结果 |
| --- | --- |
| `notice` | `researcher → writer → reviewer`，`approved`，输出「课程教材初始借期 14 天」和 `[course-books]` |
| `revise` | 第一稿写 45 天，审校退回，第二稿改为 30 天，`approved`，引用 `[general-books]` |
| `revise --max-drafts 1` | `rejected`，无 `notice` 字段，退出码 `1` |
| `missing` | 查不到 `e-books`，`missing`，trace 只有 `researcher`，退出码 `1` |

三个角色是规则驱动的 LangGraph 节点。研究员通过 `read_rule()` 向共享状态写入 `evidence`。写作者产生 `draft`，审校员同时读取草稿和证据，写入判定及批注。图按判定结束或把批注交回写作者，最多允许两稿。`--trace` 通过流式节点更新显示实际交接顺序和字段，stdout 给出最终状态。 [实现](workflow.py) · [测试](test_workflow.py)

## 独立练习

1. 新增简报 `journal-notice`，源 ID 为 `journals`，第一稿填 3 天。先运行 `journal-notice --max-drafts 1 --trace`，确认拒绝出公告，审校反馈指出 7 天。
2. 允许两稿再跑一次。断言审校的修订字段为 `7`，第二稿标注 `[journals]`，最终 `drafts` 为 `2`。再给同一简报换一个不存在的源 ID，检查写作节点是否仍被跳过。
3. 扩展草稿字段，使第一稿可以包含错误的源 ID。用测试复现审校退回，再修改交接内容，使写作者能同时修正引用和数字。

## 完整项目扩展

先把短期共享状态接到 LangGraph checkpointer，为每条简报分配 `thread_id`。在出公告前加 U33 的审批中断，验收重启后能恢复到同一个等待点。然后将研究工具移到 MCP 服务，或用 A2A 拆出独立角色。换成真实模型时，为写作者和审校员保留同一份证据输入，用相同简报测合格率、改稿次数与延迟。分进程需要启动服务并验证连接，云模型需要 API Key。 [U33 · 人工审批](../../notes/concept-notes/U33-HumanInTheLoop.md) · [MCP 速查](../../tools/mcp-guide.md) · [A2A 速查](../../tools/a2a-guide.md)

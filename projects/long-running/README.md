# P6 · Long-Running Agent + Loop Engineering

> 把借阅说明的工作状态留在 SQLite。退出后用新进程续跑，审校错误先返工，人工审批后再做最终验证。

[项目索引](../README.md) · [U21 · Loop Engineering](../../notes/concept-notes/U21-LoopEngineering.md) · [U33 · 人在环](../../notes/concept-notes/U33-HumanInTheLoop.md) · [U40 · Verification](../../notes/concept-notes/U40-Verification.md)

## 本地参考实现

在仓库根目录运行，使用 Python 3.10 或更新版本。每次 `p6` 会启动一个独立的 Python 进程。示例把 [任务清单](jobs.json) 和 [P1 的规则](../react-agent/rules.json) 关联起来，只在临时目录写入数据库。

```bash
p6_db="$(mktemp -d)/loop.sqlite3"
p6() { python3 -B projects/long-running/loop.py --db "$p6_db" "$@"; }
p6 enqueue course-guide
p6 tick
p6 tick
p6 tick
p6 approve course-guide
p6 tick
p6 tick
p6 status
python3 -B -m unittest discover -s projects/long-running -v
```

| 步骤 | 预期状态 |
| --- | --- |
| `enqueue course-guide` | `queued`，保存规则快照 |
| 前两次 `tick` | `review → awaiting_approval`，结果仍为空 |
| 审批前再 `tick` | `idle`，等待人工输入 |
| `approve course-guide` 及下次 `tick` | `approved → done`，`status` 的结果为「课程教材初始借期 14 天。来源 [course-books]。」 |
| 再 `tick` | `idle`，事件中只出现一次 `done` |

[实现](loop.py) 将 `tick` 作为调度触发，每次按优先级领取一个可推进的任务。SQLite 按任务隔离草稿槽，并在一个事务里提交状态和事件。起草、审校和最终验证处于不同阶段。人工审批锁定当时的草稿版本，验证阶段同时比对批准值和规则快照。 [测试](test_loop.py)

## 失败回放与独立练习

```bash
p6 enqueue journal-guide
p6 tick
p6 tick
p6 approve journal-guide
p6 tick
p6 tick
p6 status
```

期刊任务的第一稿为 17 天，规则为 7 天，两个 `tick` 分别进入 `review` 和 `revision`。此时审批返回退出码 `1`，没有产出。后两次 `tick` 把草稿改成 7 天并推进到 `awaiting_approval`。测试还会在审批后改写草稿，验证下一次 `tick` 会进入 `blocked`，结果保持为空。并发测试检查两个进程各推进一步，事件只记录一次。

用一个新数据库先入队 `journal-guide`，再入队 `course-guide`。观察高优先级的课程任务先推进，两次 `tick` 后等待审批，第三次 `tick` 开始处理期刊任务。为审批拒绝加一个终态 `rejected` 和一条测试，检查该任务不再被调度，另一任务仍可完成。

## 完整项目扩展

把手动 `tick` 接到本地定时器，先记录重启次数、恢复步数和重复提交数。可给每个任务分配 Git worktree，将实现与验证交给不同的子 Agent。再尝试从 SQLite 迁移到 Postgres + Redis，用队列和测试 Slack 工作区验证异步审批与重复通知。24 小时运行、跨会话恢复率、通知投递及长期故障率需要相应运行环境和观测窗口。保留每次拒绝与改稿的配对记录，供后续实验标注。 [U21 · 生产循环](../../notes/concept-notes/U21-LoopEngineering.md) · [U37 · 子 Agent](../../notes/concept-notes/U37-Subagents.md)

# 读 Pi coding agent：一次 read 如何变成下一轮输入？

同一道题：「只读课程仓库的 `course/README.md`，告诉我 Agent Harness 专精第一课在哪。」Claude Code 的公开客户端让我们看到跨进程的消息边界；Pi 则可以从终端输入一直读到工具实现、结果回填和会话树，不必运行任何一行。

## 从官网找到对的项目 {#objectives}

这里的 Pi 是终端 **Pi coding agent**。`pi.dev` 的项目入口指向 `earendil-works/pi` 的 `packages/coding-agent`；旧地址 `badlogic/pi-mono` 已指向这个仓库。本文固定 v1.7.0（`fb0fe823539f`，2026-11-27）：该目录的 `package.json` 是 `@earendil-works/pi-coding-agent`。不要把旧教程中的包名、同仓 `durable` 包或第三方扩展当成这条调用链。沿资料卡的固定源码链接查函数名，不需安装。

## 先找谁发请求，再找谁读文件 {#loop}

1. 终端入口在 `packages/coding-agent/src/modes/interactive/interactive-mode.ts`：提交普通文字会走 `this.session.prompt(userInput)`。到 `core/agent-session.ts` 看 `AgentSession.prompt → _preparePrompt → _startRun`；准备用户消息后，调用的是 `this.agent.prompt(messages)`。会话层负责接收输入、装配运行和后续记录，不是它在解析 Markdown 标题。
2. 换到 `packages/agent/src/agent.ts` 的 `Agent.prompt` 与 `runAgentLoop` 调用处，再读 `agent-loop.ts:111–134,250–305`。循环把初始消息接入 `currentContext`，发出 `agent_start/turn_start`。`streamAssistantResponse` 可先变换上下文，然后 `convertToLlm`，才把这轮消息交给模型接口。**文件此时尚未读取。** 若返回内容含 `type=toolCall`，进入 `executeToolCalls`；正常文本与请求工具是不同分支。
3. 假设模型提议 `read(path="course/README.md", offset=1, limit=12)`，ID 为 `p1`。在 `prepareToolCall` 找「是否已取消 → 在当前工具集中按名匹配 → 参数校验 → 可选的 beforeToolCall 检查」，再读 `executePreparedToolCall` 的 `prepared.tool.execute(...)`。宿主要自己保证只读这一个授权文件：工具名、schema、提示中的路径都不能充当操作系统的访问控制。
4. 到 `packages/coding-agent/src/core/tools/read.ts` 的 `createReadToolDefinition`：名字就是小写 `read`。它在工作目录语境中解析路径，检查可读性，读文本并按从 1 开始的 offset、limit 和截断上限返回片段。若实际读到本课入口 `index.html#harness-runner`，即可据来源目录回答 `course/index.html#harness-runner`；若片段没含入口，不能把「文件可读」当「已找到答案」。本例只看文本，跳过图片处理、主题及其他工具。

## 同一结果有三个去处 {#events}

- **下一模型轮**：`agent-loop.ts` 的 `createToolResultMessage` 构造 `role=toolResult`，含 `toolCallId=p1`、工具名、内容与 `isError`。`runLoop` 把结果加入 `currentContext.messages` 和本次 `newMessages`。下轮得到证据靠这条数据路径，不靠 TUI 把字画在屏幕上。
- **终端显示**：`AgentSession` 订阅 agent 的事件；交互模式进一步 `session.subscribe → handleEvent`，在 `tool_execution_start` 建立/找到以 `toolCallId` 为键的显示项，`tool_execution_end` 更新结果、错误标志并刷新。开始事件不是成功证明；结束的是这一工具，不是整个任务。
- **会话历史**：`agent-session.ts` 的 `_handleAgentEvent` 将事件发给监听者，并在 `message_end` 对普通 user/assistant/toolResult 等调用 `SessionManager.appendMessage`。`session-manager.ts` 的新条目带 `id/parentId` 沿当前叶分支追加；启用文件持久化时走会话文件，`buildSessionContext` 从选中分支与压缩信息还原上下文。前端看到事件不等于该条已写盘，历史树也不是逐条原封不动送给模型。无持久化配置时不要声称可跨进程恢复。

正常时第二轮读到片段，模型回答且不再请求工具；默认无额外继续决定、无 steering/follow-up 排队时循环发 `agent_end`。小心层次：这是底层 run 的最后一个事件，不是每次 `turn_end`，也不总等于整个会话空闲；上层可能还有监听者、重试或收尾工作。`AgentSession` 还有 `agent_settled` 和等待空闲的边界。

## 错误与取消：不要把“不知道”画成完成 {#failure}

路径无效、权限不足、文件不存在或 offset 越界时，`read` 可能抛错；`executePreparedToolCall` 捕获执行错误并形成带 `isError` 的结果。模型若继续，只得到失败观察，不得到标题；可说明缺证据或请用户给正确路径，不能无视限定范围另找文件。一个值得单独圈出的固定版分支：模型输出因 `stopReason=length` 截断时，可能有不完整参数，循环会为这些工具请求生成失败结果，而不是试着执行半截 `read`。

若用户取消，`AgentSession.abort()` 会取消相应运行/重试并等待空闲；`agent.abort()` 的信号通向模型与工具。在准备工具时已取消会生成错误结果；读进行中也监听 abort；若模型响应自身以 `aborted/error` 停，底层直接发这一轮的结束与 `agent_end`。不能承诺所有取消都先看到成功的 `tool_execution_end`，也不能凭结束事件反推出答案正确或根本未读取。

## 两个产品不能互相代证 {#compare}

```text
同问 README          Claude Code（本课公开范围）          Pi v1.7.0（本课公开范围）
请求与观察           tool_use.id / tool_result.tool_use_id   toolCall.id / toolResult.toolCallId
谁取文件             CLI 内置 Read；客户端只解析消息         createReadToolDefinition.execute
谁决定接下一轮       产品文档描述；Python 端不是主循环       runLoop 将结果压进 currentContext
本次结束的证据       receive_response 收到 ResultMessage    agent_end；另区分 agent_settled
```

**自拟面试题**：「我删掉终端的结果显示，模型就再也不知道 README 里写了什么吗？」从 `runLoop` 的 `currentContext.messages.push(result)` 就能反驳：显示、模型输入与会话持久化是不同消费者。反过来，也不能从 Pi 的这行源码推出 Claude Code 的内部函数名、事件全序、调度策略或持久化时机。会读其中一个产品的调用链，也要会指出另一个产品的公开边界。

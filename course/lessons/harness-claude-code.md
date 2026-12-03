# 读 Claude Code：Python 客户端能看见哪半个循环？

只给一项任务：「只读课程仓库的 `course/README.md`，告诉我 Agent Harness 专精第一课在哪。」不让 Agent 修改项目，也不要求你启动它。沿一条消息辨认三种证据：公开源码、官方产品文档、以及凭两者仍然不知道的事。

## 给“读过源码”划一条线 {#objectives}

**源码可见**：Anthropic 官方 `claude-agent-sdk-python` v0.1.10（`e2f8d814ea1b`）公开了 Python 客户端、传输、控制请求和消息解析。该版本 `_cli_version.py` 指定随包 CLI 为 **2.0.53**；对应官方 npm 发布元数据的 `bin` 指向 `cli.js`。同期 `anthropics/claude-code` 公开仓库快照 `29a5fe7ecaee` 有发布记录、说明、插件和示例，不是这版 CLI 主循环的开发源码树。

**文档约定**：官方 How Claude Code works 解释模型如何借工具收集上下文、行动、核对结果，Permissions 与 Hooks 说明权限和工具前后事件。这些是产品文档的查阅范围，不是用今天的文档还原 2.0.53 每个内部条件。**未知**：不能从 Python 包装层定位 CLI 内哪行选择 Read、拼装下一次模型请求、截断上下文或绘制终端。下面不借第三方还原项目、流出代码或插件样例补这个空白。

## 从提示到 CLI，再从 CLI 到观察者 {#client}

1. 在 `src/claude_agent_sdk/client.py` 找 `ClaudeSDKClient.connect`，只读默认传输分支：构造 `SubprocessCLITransport`，连接并初始化控制协议。转到 `_internal/transport/subprocess_cli.py` 的 `_build_command` 和 `connect`：选择 CLI 可执行文件，配置 `stream-json` 输出，流式输入亦用 `stream-json`，经子进程管道收发。这里创建的是通讯通道，不是新的模型工具循环。
2. 回 `ClaudeSDKClient.query` 的字符串分支：它把这句只读问题装成 `type=user`、`message.role=user` 的信封，附 `session_id`，以一行 JSON 写入传输。`query` 返回不表示答完，更不是 Python 在这里打开了 README。
3. 另一方向从 `receive_messages` 到 `_internal/message_parser.py:43–153`：例如 assistant 块的 `tool_use` 可解析成 `ToolUseBlock(id,name,input)`；承载了工具结果的 user 块可解析为 `ToolResultBlock(tool_use_id,content,is_error)`。用同一个工具请求 ID 对齐，不要把封装这条消息的 user 角色看作「人手写的批准」。解析器说明这种消息**怎样被表示**，不承诺每个设置都向每个前端展示全部中间事件。
4. `client.py:325–328`：`receive_response()` 先 yield，再在遇到 `ResultMessage` 时结束**本次响应**；消息里有 `subtype`、`is_error`、`num_turns` 等。一个 `TextBlock` 或进度事件不是这个结束条件。客户端可继续同一个会话；`disconnect` 才是不同的生命周期动作。第一遍可跳过安装、打包、动态扩展和非默认传输。

## 在同一份 README 上手推 {#trace}

**本站例子，不是实录**。假定宿主只授权读取这个文件，执行前核对路径和可用范围。用户自然语言说「只读」是任务范围，不是 OS 沙箱。可手画如下顺序：

1. 输入发给 CLI；模型还没看见 README，提出内置 `Read` 的请求（假设 ID 为 `u1`），而不是直接报一个路径。
2. 按产品文档，权限规则/模式和适用的 `PreToolUse` 决定请求是否允许继续；授权范围内的普通读并不总弹确认。放行不等于成功。文件工具的结果若含「专精第一课 → `index.html#harness-runner`」，这才是供下一轮使用的证据。产品循环使模型能据工具结果继续；**Python 这端不消费 ToolUseBlock 再自己调用 Read**。后置事件适合观察，不能事后把未获准的读变合法。
3. 模型据此把相对链接解释成仓库路径 `course/index.html#harness-runner`；不需要再打开该 HTML。SDK 前端可先显示「请求读取」，在有匹配结果后显示返回片段，最后依据 `ResultMessage` 收束这一问。官方产品文档描述交互会话的消息、工具及结果可在本地历史中保存和恢复；直播显示、历史记录与下一轮实际送给模型的上下文不是同一份数据，也不是三份独立证据。

## 读取失败和用户取消并非一回事 {#stop}

若权限被拒或文件不存在，没有可支持路径的内容。若收到带 `is_error` 的工具结果，就按 `tool_use_id` 标记该步失败；模型可以说明缺证据、请求用户确认正确路径或粘贴入口，不升级权限、不用别的手段读取。即便随后的**回答响应**正常结束，也不使原读取成功。若传输断开且未见结束消息，应显示「响应未确认」，不把最后一段字当作成功。

若用户主动取消，源码可见 `ClaudeSDKClient.interrupt()` 转到内部 `Query.interrupt`，发送 `subtype=interrupt` 控制请求；它不是替模型写一个 `tool_result`。产品文档说明可中断并等待下一条指令。收到取消前可能已经返回读结果，故不能凭取消请求反推文件从未被读；也不应自动重启用户已取消的工作。终止、是否读到证据、答复是否正确，要分别记录。

**自拟面试题**：「看到 Python 中 `ToolUseBlock(name=Read)`，能指出读取 README 的那行 Python 吗？」不能；它是 CLI 输出的请求表示。请指出 Python 如何发送问题、解析结果、辨认终态，再明确 CLI 内哪段算法并未由这份源码公开。对读下一篇 Pi：相同的问题能跟到真正的读工具、循环回填和 TUI 订阅，那是另一种证据边界。

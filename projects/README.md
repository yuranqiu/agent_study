# 项目实践

> **找现成开源项目读？** 去[五份项目的中文导读](../course/PROJECTS.md)或[交互书架](../course/index.html#projects)。下表 P1–P6 是本仓原有的借阅演示，不是这些上游项目的实现。

## 项目列表

| 项目 | 能练到的能力 | 复现与验收 |
| --- | --- | --- |
| [P1 · 校图书馆借阅规则助手](react-agent/README.md) · [网页实验](../course/index.html#tool-loop--lab) | 规则检索、三步工具调用、来源引用、轮次限制、回归评估 | 本地标准库 demo、trace、测试和独立扩展练习 |
| [P2 · RAG 知识库助手](rag-assistant/README.md) · [网页实验](../course/index.html#retrieval--lab) | 加载 JSON 和 Markdown，比较 BM25、词频向量与混合检索 | 核对原文引用、首位命中和无资料时的拒答 |
| [P3 · Multi-Agent 协作系统](multi-agent/README.md) · [网页实验](../course/index.html#collaboration--lab) | 用 LangGraph 交接证据、草稿和审校结果 | 观察三角色 trace，重现返工及拒绝出稿 |
| [P4 · Computer Use / GUI Agent](gui-agent/README.md) · [网页实验](../course/index.html#gui--lab) | 在 Chromium 截图、按坐标回放、校验动作和确认 | 查询本地页面，复现坐标漂移及登记拦截 |
| [P5 · Reasoning + Tool Use Agent](reasoning-tools/README.md) · [网页实验](../course/index.html#reasoning--lab) | 路由、工具回填、多样本投票和用量记录 | 检查借期差值、采样分歧与轮次上限 |
| [P6 · Long-Running Agent + Loop Engineering](long-running/README.md) · [网页实验](../course/index.html#long-loop--lab) | SQLite 状态、调度、审校、审批和最终验证 | 退出后续跑，对照返工、验证失败与重复触发 |

[综合任务与验收](../course/index.html#capstone)将 P1/P2 取证与算数、P3/P5 审校和验证、P6 审批归档串起来。网页实验是可操作的教学模型，不能替代仓库项目回归。

先从 P1 建立工具调用闭环，再做 P2 的检索和评估。之后可选 P3 或 P5，偏向协作编排或推理。P4 和 P6 分别用来练习界面操作与跨会话任务。每项沿用虚构的校图书馆场景，并链接到对应单元和完整项目路线。 [首页](../README.md) · [Phase 1 · 基础夯实](../roadmap/phase-1-fundamentals.md) · [U41 · 项目选题](../notes/concept-notes/U41-AgentProjectPath.md)

## 记录规范

- 每个项目一个独立文件夹，放入说明、代码、复现命令和能够核对的 trace 或测试输出。
- 给主要用例写清输入、预期和实际结果。记录一次失败，以及如何靠 trace 或测试定位它。
- 记录实际用例数与运行模式，方便用同一批问题比较后续版本。 [周复盘模板](../progress/weekly-reviews/week-N复盘模板.md)

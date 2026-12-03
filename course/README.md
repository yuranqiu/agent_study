# 大模型求职研读课 · 维护说明

**先学：[Agent / LLM 必会与面试自查](index.html#home--interview)** · **按需补：[通用基本功五题诊断](index.html#home--foundations)**（[README 版与答案](../README.md#按薄弱项选课)）。前者四组先口述、后展开速答，后者按薄弱项补读；两条均可直接手推，不设项目运行要求。

**深读：Agent Harness 专精第一课：[谁真正执行了一次登记？](index.html#harness-runner)** · [Claude Code 客户端](index.html#harness-claude-code) · [Pi coding agent](index.html#harness-pi) · [补丁怎样算解决 · SWE-bench](index.html#harness-swe-bench) · [专精路线与毕业自查](GAPS.md)

[首页](index.html) · [原有面试资料索引](../notes/interview-qa/README.md) · [上游项目导读](PROJECTS.md) · [岗位对照](GAPS.md) · [原始资料卡](READINGS.md) · [完整单文件](offline.html)。专精课只读源码与原理，不加载外部项目代码，不执行训练或评测。P1–P6 是原有的借阅实验。

学习者直接打开 [index.html](index.html)，或在仓库根目录运行 `python3 -B course/serve.py` 后访问 <http://127.0.0.1:8765/course/>。只需启用 JavaScript；课文、练习、六个实验均不发出 API 请求。站点本地记录上次明确打开的课/小节、已读标记和每题最后核对的选项。不自动把阅读视为通过，不采集个人资料。没有可用浏览器存储时，本次会话仍能做题和回看错题。

## 内容来源

| 文件 | 职责 |
| --- | --- |
| `catalog.json` | 原六阶段顺序、先修、U 单元和 P 项目的教学路径 |
| `career.json` + `sources.json` | M1–M4、H1 专精、I1 面试自查与 F1 基本功的串读、已有笔记和核对过的一方原文；同源生成 READINGS.md |
| `lessons/*.md` | 课堂原稿，首行为 `# 标题`，接一段导语；用 `## 小节 {#稳定-id}`；正文支持段落、列表、代码围栏、行内代码和粗体，不解析原始 HTML 或执行代码。I1 对应题卡小节首段用 `先答：`，后续速答和追问在网页里默认折叠 |
| `lessons/*.questions.json` | 原 P 课 45 题、M 课 28 题、H1 专精 16 题；I1 新增 9 题、F1 新增 13 题。I1 的 `readback` 额外指定每张题卡回读的旧课小节；F1 每课首题用于首页选课诊断 |
| `../roadmap/_meta.json` | 原概念笔记及延伸工具/面试资料的 U 编号映射，非站内学习进度 |
| `../projects/` | Python 项目、教学资源与真正回归；本地网页引用少量固定 fixtures，P2 由构建脚本调用项目检索器生成候选排名 |
| `src/` | 页面模板/UI、声明式正文渲染、实验状态转移与控件 |
| `index.html` + `MAPPING.md` | 正式站与覆盖图，生成物请勿手改 |

网页原稿是课堂正文的唯一维护源，原 U 笔记/工具速查没有整体复制进站；它们保留为延伸资料。若改变 `lesson.id`、小节 ID、题目顺序/答案选项，检查旧深链及进度兼容性。题目的进度用课节+题 ID、选项索引标识；修改既有题的选项次序时同步提升 `src/app.js` 的进度版本键。构建会核查单元覆盖、先修顺序、题目与小节，以及映射文件存在性。

## 仅更新课程内容

从仓库根目录运行已有生成器（Python 3.10+ 标准库）。下面的模式复用既有 `index.html` 的 P1–P6 教学 fixtures，不导入项目、不重新计算检索或其他指标：

```bash
python3 -B course/build.py --content-only --preview course/offline.html
```

这会生成正式站、内容映射、阅读卡及完整单文件。两版都有 **57 课、111 题**和六个原有借阅实验，旧课深链和进度键沿用。单文件不自动联网，可离线阅读、展开速答、做题和回读；所链接的一方原文另需网络。`--preview` 若超出 512,000 B 内嵌限额会明确提示，不静默裁课。使用原版实时 P2 fixtures 的常规模式仍保留为维护选项。

## 原 25 课的历史验收记录

`tests/browser.py` 与[上一版交付记录](DELIVERY.md)针对旧首页和 25 课口径；本次内容版不运行浏览器验收、原项目回归或上游示例，不把上一版数字列作新课实测。既有项目入口见 [P1–P6](../projects/README.md)。

## 扩展所需环境

P1、P2、P5、P6 的默认本地项目只需标准库（P6 用 SQLite）；P3 需 LangGraph，P4 需 Playwright 和真实 Chromium。实测真实模型、外部评估器或向量模型/服务，各需对应 SDK、授权、模型权重或 API Key；长跑部署还需运行时、外部系统和观测时段。论文原文及第三方安装说明需要可访问网络。不能用网页轨迹或规则驱动项目通过率替代这些实测。

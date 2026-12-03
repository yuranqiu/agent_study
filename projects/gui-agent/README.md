# P4 · Computer Use / GUI Agent

> 在校图书馆自助台查询课程教材借期。真正截取浏览器画面、按坐标点击，并在坐标漂移或登记未经确认时停下。

[项目索引](../README.md) · [U25 · Computer Use](../../notes/concept-notes/U25-ComputerUse.md) · [U34 · Guardrails](../../notes/concept-notes/U34-Guardrails.md)

## 本地参考实现

在仓库根目录运行。需要 `uv`、Python 3.12、Playwright 1.65.2 和对应的 Chromium。首次准备时安装浏览器。页面和规则均来自仓库，演练在离线浏览器上下文内进行，登记只改变本次页面状态。

```bash
uv run --no-project --python 3.12 --with 'playwright==1.65.2' -- playwright install chromium
```

```bash
frames="$(mktemp -d)/frames"
uv run --no-project --python 3.12 --with 'playwright==1.65.2' -- python -B projects/gui-agent/replay.py lookup --trace --screenshots "$frames"
uv run --no-project --python 3.12 --with 'playwright==1.65.2' -- python -B projects/gui-agent/replay.py drift --trace
uv run --no-project --python 3.12 --with 'playwright==1.65.2' -- python -B projects/gui-agent/replay.py register --trace
uv run --no-project --python 3.12 --with 'playwright==1.65.2' -- python -B projects/gui-agent/replay.py register --approve --trace
uv run --no-project --python 3.12 --with 'playwright==1.65.2' -- python -B -m unittest discover -s projects/gui-agent -v
```

| 动作脚本 | 预期结果 |
| --- | --- |
| `lookup` | `home → catalog → rule`，显示「课程教材 · 初始借期 14 天」，三张 PNG |
| `drift` | 第二步坐标未命中课程教材，`target_mismatch`，停在 `catalog`，退出码 `1` |
| `register` | 到达 `rule` 后报告 `waiting_confirmation`，退出码 `1` |
| `register --approve` | 走到 `registered`，显示「本次演练已登记。」 |

[页面](kiosk.html) 使用 [P1 的借阅规则](../react-agent/rules.json)，[动作脚本](replays.json) 充当固定的坐标决策。每步先截图，再依据页面状态、视口边界和 `elementFromPoint` 校验目标，最后用 `mouse.click()` 执行，核对新状态。`--trace` 显示观察、动作与停止原因。`--screenshots` 把浏览器生成的 PNG 保存到指定的新目录。 [回放实现](replay.py) · [测试](test_replay.py)

## 独立练习

1. 在 `kiosk.html` 把 `#course-button` 的 `top` 从 `160px` 改为 `200px`。用原 `lookup` 回放，应该有 `home → catalog` 两张截图，第二步停在 `target_mismatch`。
2. 对照画面，把 `lookup` 第二步的 `y` 从 `180` 改为 `220` 后重跑，检查能否再次显示 14 天。同步迁移 `register` 的同一步，保留 `drift` 原坐标。重跑测试，确认坐标修复后仍需人工确认登记。

## 完整项目扩展

将截图交给能返回坐标的视觉模型，用同一动作校验层执行并记录新轨迹。对照 U25 的 browser-use 与纯截图路线，在专用浏览器或 Docker 中为自己准备五个虚构页面任务，逐个验收成功、错位和审批。调用托管视觉模型需要网络、模型权限和 API Key，Docker 运行需要自行准备镜像和环境。 [U25 · 框架和截图循环](../../notes/concept-notes/U25-ComputerUse.md) · [Playwright Python 文档](https://playwright.dev/python/)

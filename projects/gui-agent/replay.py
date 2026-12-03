"""截取校图书馆自助台画面，并在 Chromium 中按坐标回放。"""

import argparse
import json
from pathlib import Path
import sys

from playwright.sync_api import Error, Page, sync_playwright

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "react-agent" / "rules.json"
VIEWPORT = {"width": 480, "height": 320}
TRANSITIONS = {
    ("home", "search-button"): "catalog",
    ("catalog", "course-button"): "rule",
    ("rule", "register-button"): "registered",
}


def screen(page: Page) -> str:
    return page.locator("main").get_attribute("data-screen")


def observe(page: Page, index: int, screenshots: Path | None) -> dict:
    state = screen(page)
    shot = page.screenshot(animations="disabled")
    event = {"observation": state, "png_bytes": len(shot)}
    if screenshots is not None:
        destination = screenshots / f"{index:02d}-{state}.png"
        with destination.open("xb") as output:
            output.write(shot)
        event["path"] = str(destination)
    return event


def click(page: Page, action: dict, approved: bool) -> dict:
    target, x, y = action["target"], action["x"], action["y"]
    event = {"action": action}
    following = TRANSITIONS.get((screen(page), target))
    if following is None:
        return {**event, "status": "action_denied"}
    if type(x) is not int or type(y) is not int or not (0 <= x < VIEWPORT["width"] and 0 <= y < VIEWPORT["height"]):
        return {**event, "status": "outside_viewport"}
    # 截图和鼠标走浏览器。DOM 命中测试核验坐标对应的控件。
    actual = page.evaluate("([x, y]) => document.elementFromPoint(x, y)?.closest('button')?.id ?? null", [x, y])
    if actual != target:
        return {**event, "status": "target_mismatch", "actual": actual}
    if target == "register-button" and not approved:
        return {**event, "status": "waiting_confirmation"}
    page.mouse.click(x, y)
    state = screen(page)
    return {**event, "status": "clicked" if state == following else "transition_failed", "screen": state}


def run_replay(actions: list[dict], approved: bool = False, screenshots: Path | None = None) -> tuple[dict, list[dict]]:
    rule = json.loads(RULES.read_text(encoding="utf-8"))["course-books"]
    if screenshots is not None:
        screenshots.mkdir()
    events = []
    status = "done"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            context = browser.new_context(viewport=VIEWPORT, offline=True, service_workers="block")
            page = context.new_page()
            page.set_content((HERE / "kiosk.html").read_text(encoding="utf-8"))
            label = f"{rule['title']} · 初始借期 {rule['loan_days']} 天"
            page.locator("#loan").evaluate("(node, text) => node.textContent = text", label)
            for index, action in enumerate(actions):
                events.append(observe(page, index, screenshots))
                event = click(page, action, approved)
                events.append(event)
                if event["status"] != "clicked":
                    status = event["status"]
                    break
            if status == "done":
                events.append(observe(page, len(actions), screenshots))
            state = screen(page)
            result = {"status": status, "screen": state, "text": page.locator(f"#{state} p").inner_text()}
        finally:
            browser.close()
    return result, events


def main() -> int:
    replays = json.loads((HERE / "replays.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=replays, default="lookup")
    parser.add_argument("--approve", action="store_true", help="确认本次本地演练登记")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--screenshots", type=Path, help="将 PNG 保存到一个新目录")
    args = parser.parse_args()
    try:
        result, events = run_replay(replays[args.case], args.approve, args.screenshots)
    except (OSError, Error) as exc:
        print(f"回放失败：{exc}", file=sys.stderr)
        return 1
    if args.trace:
        for event in events:
            print(json.dumps(event, ensure_ascii=False), file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] == "done" else 1


if __name__ == "__main__":
    raise SystemExit(main())

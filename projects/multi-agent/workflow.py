"""用 LangGraph 编排校图书馆公告的研究、写作和审校。"""

import argparse
from collections.abc import Callable
import json
from pathlib import Path
import sys
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "react-agent" / "rules.json"


class Brief(TypedDict):
    source_id: str
    first_draft_days: int


class Notice(TypedDict):
    source_id: str
    title: str
    loan_days: int


class SharedState(TypedDict, total=False):
    brief: Brief
    evidence: Notice
    draft: Notice
    attempts: int
    status: str
    feedback: str
    correction: int


def read_rule(source_id: str, rules: dict) -> Notice | None:
    rule = rules.get(source_id)
    if rule is None:
        return None
    return {"source_id": source_id, "title": rule["title"], "loan_days": rule["loan_days"]}


def build_graph(rules: dict, max_drafts: int):
    def research(state: SharedState) -> SharedState:
        evidence = read_rule(state["brief"]["source_id"], rules)
        if evidence is None:
            return {"status": "missing", "feedback": "没有该类别的借阅规则"}
        return {"evidence": evidence, "status": "researched"}

    def write(state: SharedState) -> SharedState:
        attempts = state.get("attempts", 0) + 1
        if attempts == 1:
            draft = state["evidence"].copy()
            draft["loan_days"] = state["brief"]["first_draft_days"]
        else:
            draft = state["draft"].copy()
            draft["loan_days"] = state["correction"]
        return {"draft": draft, "attempts": attempts}

    def review(state: SharedState) -> SharedState:
        if state["draft"] == state["evidence"]:
            return {"status": "approved", "feedback": "草稿与证据一致"}
        return {
            "status": "revise" if state["attempts"] < max_drafts else "rejected",
            "correction": state["evidence"]["loan_days"],
            "feedback": f"公告请使用初始借期 {state['evidence']['loan_days']} 天",
        }

    graph = StateGraph(SharedState)
    graph.add_node("researcher", research)
    graph.add_node("writer", write)
    graph.add_node("reviewer", review)
    graph.add_edge(START, "researcher")
    graph.add_conditional_edges("researcher", lambda state: state["status"], {
        "researched": "writer", "missing": END,
    })
    graph.add_edge("writer", "reviewer")
    graph.add_conditional_edges("reviewer", lambda state: state["status"], {
        "revise": "writer", "approved": END, "rejected": END,
    })
    return graph.compile()


def run_notice(
    brief: Brief, rules: dict, max_drafts: int = 2, trace: Callable[[dict], None] | None = None,
) -> dict:
    state: SharedState = {}
    graph = build_graph(rules, max_drafts)
    for updates in graph.stream({"brief": brief}, stream_mode="updates"):
        for role, fields in updates.items():
            state.update(fields)
            if trace:
                trace({"role": role, **fields})
    result = {"status": state["status"], "drafts": state.get("attempts", 0)}
    if state["status"] == "approved":
        draft = state["draft"]
        result["notice"] = f"{draft['title']}初始借期 {draft['loan_days']} 天。来源 [{draft['source_id']}]。"
    else:
        result["reason"] = state["feedback"]
    return result


def main() -> int:
    briefs = json.loads((HERE / "briefs.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=briefs, default="notice")
    parser.add_argument("--max-drafts", type=int, choices=(1, 2), default=2)
    parser.add_argument("--trace", action="store_true", help="逐条输出节点更新到 stderr")
    args = parser.parse_args()
    rules = json.loads(RULES.read_text(encoding="utf-8"))

    def trace(event: dict) -> None:
        print(json.dumps(event, ensure_ascii=False), file=sys.stderr, flush=True)

    result = run_notice(briefs[args.case], rules, args.max_drafts, trace if args.trace else None)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] == "approved" else 1


if __name__ == "__main__":
    raise SystemExit(main())

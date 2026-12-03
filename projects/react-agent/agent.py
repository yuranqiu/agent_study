"""校图书馆借阅规则助手的工具、运行循环和 CLI。"""

import argparse
from collections.abc import Callable
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from models import Model, demo_model, openai_model

DEFAULT_QUESTION = "普通图书借满再续借一次，一共可以借多少天？"
RULES_FILE = Path(__file__).with_name("rules.json")


@dataclass(frozen=True)
class Tool:
    description: str
    parameters: dict[str, str]
    function: Callable[..., object]

    def definition(self, name: str) -> dict:
        return {
            "type": "function",
            "function": {
                "name": name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        field: {"type": kind} for field, kind in self.parameters.items()
                    },
                    "required": list(self.parameters),
                    "additionalProperties": False,
                },
            },
        }

    def execute(self, raw_arguments: str) -> object:
        arguments = json.loads(raw_arguments)
        if not isinstance(arguments, dict) or arguments.keys() != self.parameters.keys():
            raise ValueError("参数必须是对象，且字段必须与工具定义一致")
        types = {"string": str, "integer": int}
        for field, kind in self.parameters.items():
            if type(arguments[field]) is not types[kind]:
                raise ValueError(f"{field} 必须是 {kind}")
        return self.function(**arguments)


def build_tools(rules_file: Path = RULES_FILE) -> dict[str, Tool]:
    rules = json.loads(rules_file.read_text(encoding="utf-8"))

    def search_rules(query: str) -> list[dict]:
        query = query.strip().casefold()
        if not query:
            raise ValueError("查询关键词不能为空")
        matches = []
        for source_id, rule in rules.items():
            score = sum(keyword.casefold() in query for keyword in rule["keywords"])
            if score:
                matches.append({"id": source_id, "title": rule["title"], "score": score})
        return sorted(matches, key=lambda match: (-match["score"], match["id"]))[:3]

    def read_rule(source_id: str) -> dict:
        if source_id not in rules:
            raise ValueError("找不到这个规则 ID")
        rule = rules[source_id]
        return {
            "id": source_id,
            "title": rule["title"],
            "loan_days": rule["loan_days"],
            "renewal_days": rule["renewal_days"],
        }

    def add_days(loan_days: int, renewal_days: int) -> int:
        if loan_days < 0 or renewal_days < 0:
            raise ValueError("天数必须是非负整数")
        return loan_days + renewal_days

    return {
        "search_rules": Tool(
            "用用户问题检索借阅规则，返回候选 ID 和匹配分数。", {"query": "string"}, search_rules,
        ),
        "read_rule": Tool(
            "根据候选 ID 读取原始借期和一次续借的增加天数。", {"source_id": "string"}, read_rule,
        ),
        "add_days": Tool(
            "把规则中的借期和一次续借天数相加。",
            {"loan_days": "integer", "renewal_days": "integer"},
            add_days,
        ),
    }


def run_agent(
    question: str,
    model: Model,
    tools: dict[str, Tool],
    max_turns: int = 10,
    trace: Callable[[dict], None] | None = None,
) -> str:
    if max_turns < 1:
        raise ValueError("max_turns 必须大于 0")
    messages = [
        {"role": "system", "content": (
            "你是图书馆借阅规则助手。先检索规则，再按 ID 读取规则。询问续借后的"
            "总天数时，使用 add_days。以已读取的规则和计算结果为依据，用 [规则ID] 标注来源。"
            "没有相关规则时说明资料不足，有多个可能的类别时请用户澄清。"
        )},
        {"role": "user", "content": question},
    ]
    definitions = [tool.definition(name) for name, tool in tools.items()]

    for turn in range(1, max_turns + 1):
        reply = model(messages, definitions)
        messages.append(reply)
        calls = reply.get("tool_calls")
        if not calls:
            answer = reply.get("content")
            if isinstance(answer, str) and answer.strip():
                return answer
            raise RuntimeError("模型没有返回最终答案")

        for call in calls:
            name = call["function"]["name"]
            arguments = call["function"]["arguments"]
            try:
                if name not in tools:
                    raise ValueError("工具未注册")
                observation = {"ok": True, "data": tools[name].execute(arguments)}
            except (ValueError, TypeError) as exc:
                observation = {"ok": False, "error": str(exc)}
            messages.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "content": json.dumps(observation, ensure_ascii=False),
            })
            if trace is not None:
                trace({"turn": turn, "tool": name, "tool_call_id": call["id"],
                       "arguments": arguments, "observation": observation})

    raise RuntimeError(f"达到 {max_turns} 轮模型调用上限，未生成最终答案")


def print_trace(event: dict) -> None:
    print(json.dumps(event, ensure_ascii=False), file=sys.stderr, flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="查找校图书馆借阅规则并计算续借后的总天数")
    parser.add_argument("question", nargs="?", default=DEFAULT_QUESTION)
    parser.add_argument("--trace", action="store_true", help="将每次工具调用和结果输出到 stderr")
    parser.add_argument("--max-turns", type=int, default=10, help="最多模型调用轮次（默认 10）")
    parser.add_argument("--model", help="使用支持工具调用的 OpenAI Chat Completions 模型")
    args = parser.parse_args()
    if not args.question.strip():
        parser.error("问题不能为空")
    if args.max_turns < 1:
        parser.error("--max-turns 必须大于 0")

    try:
        model = openai_model(args.model) if args.model else demo_model
        answer = run_agent(
            args.question, model, build_tools(), args.max_turns,
            trace=print_trace if args.trace else None,
        )
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"运行失败：{exc}", file=sys.stderr)
        return 1
    print(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

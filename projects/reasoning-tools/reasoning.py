"""按题型选择推理预算，回填工具结果，并对结构化答案投票。"""

import argparse
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "react-agent" / "rules.json"
TOOL = {
    "type": "function",
    "function": {
        "name": "borrow_term",
        "description": "查某类资料续借一次后的总借期。",
        "parameters": {
            "type": "object",
            "properties": {"source_id": {"type": "string"}},
            "required": ["source_id"],
            "additionalProperties": False,
        },
    },
}


@dataclass(frozen=True)
class Route:
    name: str
    effort: str
    samples: int


def choose_route(source_ids: list[str]) -> Route:
    if len(source_ids) == 1:
        return Route("fast", "low", 1)
    return Route("reasoning", "medium", 3)


@dataclass(frozen=True)
class Reply:
    message: dict
    finish_reason: str = "stop"
    usage: dict[str, int] | None = None


Model = Callable[[list[dict]], Reply]


def demo_model(source_ids: list[str], offset: int) -> Model:
    def ask(messages: list[dict]) -> Reply:
        observations = [json.loads(message["content"]) for message in messages if message["role"] == "tool"]
        if len(observations) < len(source_ids):
            index = len(observations)
            return Reply({"role": "assistant", "tool_calls": [{
                "id": f"term_{index + 1}", "type": "function", "function": {
                    "name": "borrow_term",
                    "arguments": json.dumps({"source_id": source_ids[index]}),
                },
            }]}, "tool_calls")
        earliest = min(observations, key=lambda row: row["total_days"])
        days = earliest["total_days"]
        if len(observations) > 1:
            days = max(row["total_days"] for row in observations) - days
        answer = {"source_id": earliest["source_id"], "days": days + offset}
        return Reply({"role": "assistant", "content": json.dumps(answer)})
    return ask


def api_model(client, model: str, effort: str) -> Model:
    from openai import APIError

    def ask(messages: list[dict]) -> Reply:
        try:
            response = client.chat.completions.create(
                model=model, messages=messages, tools=[TOOL], parallel_tool_calls=False,
                reasoning_effort=effort, max_completion_tokens=1800,
            )
        except APIError as exc:
            raise RuntimeError(f"OpenAI 请求失败（{type(exc).__name__}）") from exc
        choice = response.choices[0]
        usage = None
        if response.usage:
            usage = {"input_tokens": response.usage.prompt_tokens, "output_tokens": response.usage.completion_tokens}
            prompt_details = response.usage.prompt_tokens_details
            if prompt_details and prompt_details.cached_tokens is not None:
                usage["cached_input_tokens"] = prompt_details.cached_tokens
            details = response.usage.completion_tokens_details
            if details and details.reasoning_tokens is not None:
                usage["reasoning_tokens"] = details.reasoning_tokens
        return Reply(
            choice.message.model_dump(include={"role", "content", "tool_calls"}, exclude_none=True),
            choice.finish_reason, usage,
        )
    return ask


def use_tool(call: dict, rules: dict, allowed_ids: set[str]) -> dict:
    function = call["function"]
    args = json.loads(function["arguments"])
    if function["name"] != "borrow_term" or not isinstance(args, dict) or args.keys() != {"source_id"}:
        raise ValueError("工具名或参数不符合定义")
    source_id = args["source_id"]
    if not isinstance(source_id, str) or source_id not in allowed_ids:
        raise ValueError("规则 ID 超出本题范围")
    if source_id not in rules:
        raise ValueError(f"找不到规则 [{source_id}]")
    rule = rules[source_id]
    return {"source_id": source_id, "total_days": rule["loan_days"] + rule["renewal_days"]}


def sample_answer(
    case: dict, rules: dict, ask: Model, max_turns: int, metrics: Counter[str], usage: Counter[str],
    emit: Callable[[dict], None],
) -> tuple[str, int]:
    source_ids = case["source_ids"]
    instructions = (
        "你是校图书馆借期助手。必须逐一调用 borrow_term 读取题目给定的规则 ID。"
        '最终仅返回 JSON 对象，字段为 "source_id" 和非负整数 "days"。'
        "单资料时填总借期；两类同时借出时填最先到期的 ID 和到期天数差。"
    )
    messages = [
        {"role": "developer", "content": instructions},
        {"role": "user", "content": f"{case['question']} 规则 ID：{', '.join(source_ids)}"},
    ]
    allowed_ids = set(source_ids)
    seen = set()
    for turn in range(1, max_turns + 1):
        metrics["model_calls"] += 1
        reply = ask(messages)
        if reply.usage is not None:
            usage.update(reply.usage)
        message = reply.message
        if reply.finish_reason == "tool_calls":
            calls = message.get("tool_calls", [])
            if len(calls) != 1:
                raise ValueError("每轮应返回一次工具调用")
            call = calls[0]
            observation = use_tool(call, rules, allowed_ids)
            seen.add(observation["source_id"])
            metrics["tool_calls"] += 1
            emit({"turn": turn, "tool": "borrow_term", "tool_call_id": call["id"], "observation": observation})
            messages.extend([message, {
                "role": "tool", "tool_call_id": call["id"], "content": json.dumps(observation),
            }])
            continue
        if reply.finish_reason != "stop":
            raise ValueError(f"模型停在 {reply.finish_reason}")
        if seen != allowed_ids:
            raise ValueError("采样未读完本题所需的规则")
        result = json.loads(message.get("content") or "")
        if not isinstance(result, dict) or result.keys() != {"source_id", "days"}:
            raise ValueError("答案字段不符合定义")
        source_id, days = result["source_id"], result["days"]
        if not isinstance(source_id, str) or source_id not in seen or type(days) is not int or days < 0:
            raise ValueError("答案的来源或天数无效")
        return source_id, days
    raise ValueError(f"达到 {max_turns} 轮模型调用上限")


def run_case(
    case: dict, rules: dict, max_turns: int = 4, online: tuple[Model, str] | None = None,
    trace: Callable[[dict], None] | None = None,
) -> dict:
    route = choose_route(case["source_ids"])
    start = perf_counter()
    metrics = Counter(model_calls=0, tool_calls=0)
    usage: Counter[str] = Counter()
    votes: Counter[tuple[str, int]] = Counter()
    errors = []
    for index in range(route.samples):
        def emit(event: dict) -> None:
            if trace:
                trace({"sample": index + 1, **event})

        ask = online[0] if online else demo_model(case["source_ids"], case["demo_offsets"][index])
        try:
            key = sample_answer(case, rules, ask, max_turns, metrics, usage, emit)
            votes[key] += 1
            emit({"vote": {"source_id": key[0], "days": key[1]}})
        except ValueError as exc:
            errors.append(str(exc))
            emit({"error": str(exc)})

    rankings = votes.most_common()
    result = {
        "status": "no_consensus",
        "route": route.name,
        "model": online[1] if online else "demo",
        "reasoning_effort": route.effort,
        "samples": route.samples,
        "votes": [{"source_id": key[0], "days": key[1], "count": count} for key, count in rankings],
        "errors": errors,
        **metrics,
        "elapsed_ms": round((perf_counter() - start) * 1000, 2),
        "provider_usage": dict(usage) if usage else None,
    }
    if rankings and rankings[0][1] > route.samples // 2:
        (source_id, days), _ = rankings[0]
        result.update(status="ok", answer={"source_id": source_id, "days": days})
    return result


def main() -> int:
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=cases, default="compare")
    parser.add_argument("--max-turns", type=int, default=4)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--online", action="store_true")
    parser.add_argument("--fast-model", default="gpt-5-mini")
    parser.add_argument("--reasoning-model", default="gpt-5")
    args = parser.parse_args()
    if args.max_turns < 1:
        parser.error("--max-turns 必须大于 0")
    case = cases[args.case]
    online = None
    if args.online:
        if not os.environ.get("OPENAI_API_KEY"):
            parser.error("在线模式需要设置 OPENAI_API_KEY")
        try:
            from openai import OpenAI
        except ImportError:
            parser.error("在线模式需要安装 openai SDK，见项目 README")
        route = choose_route(case["source_ids"])
        model = args.fast_model if route.name == "fast" else args.reasoning_model
        online = api_model(OpenAI(timeout=30.0, max_retries=0), model, route.effort), model

    def trace(event: dict) -> None:
        print(json.dumps(event, ensure_ascii=False), file=sys.stderr, flush=True)

    rules = json.loads(RULES.read_text(encoding="utf-8"))
    try:
        result = run_case(case, rules, args.max_turns, online, trace if args.trace else None)
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())

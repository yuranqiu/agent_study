"""本地模拟模型和可选的 OpenAI 模型使用同一消息格式。"""

from collections.abc import Callable
import json
import os


Model = Callable[[list[dict], list[dict]], dict]


def tool_call(turn: int, name: str, arguments: dict) -> dict:
    return {"role": "assistant", "tool_calls": [{
        "id": f"call_{turn}",
        "type": "function",
        "function": {"name": name, "arguments": json.dumps(arguments, ensure_ascii=False)},
    }]}


def demo_model(messages: list[dict], _definitions: list[dict]) -> dict:
    """每轮用上一轮真实工具结果决定下一步，结果可重复。"""
    observations = [
        json.loads(message["content"]) for message in messages if message["role"] == "tool"
    ]
    turn = len(observations) + 1
    if turn == 1:
        question = messages[1]["content"]
        if "续借一次" not in question or not any(
            word in question for word in ("多少天", "几天", "总借期", "总天数")
        ):
            return {"role": "assistant", "content": "请询问某类资料续借一次后的总借期。"}
        return tool_call(turn, "search_rules", {"query": question})

    last = observations[-1]
    if not last["ok"]:
        answer = "工具返回错误，暂时无法回答。"
    elif turn == 2:
        hits = last["data"]
        if not hits:
            answer = "知识库没有相关借阅规则，暂时无法回答。"
        elif len(hits) > 1:
            answer = "匹配到多条借阅规则，请指定一种资料类别。"
        else:
            return tool_call(turn, "read_rule", {"source_id": hits[0]["id"]})
    elif turn == 3:
        rule = last["data"]
        return tool_call(turn, "add_days", {
            "loan_days": rule["loan_days"], "renewal_days": rule["renewal_days"],
        })
    else:
        rule = observations[-2]["data"]
        answer = (
            f"{rule['title']}：初始借期 {rule['loan_days']} 天，"
            f"续借一次增加 {rule['renewal_days']} 天，合计 {last['data']} 天。来源 [{rule['id']}]。"
        )
    return {"role": "assistant", "content": answer}


def openai_model(model_name: str) -> Model:
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("在线模式需要设置 OPENAI_API_KEY")
    try:
        from openai import APIError, OpenAI
    except ImportError as exc:
        raise RuntimeError("在线模式需要安装 openai SDK，见项目 README") from exc

    client = OpenAI(timeout=30.0, max_retries=0)

    def ask(messages: list[dict], definitions: list[dict]) -> dict:
        try:
            response = client.chat.completions.create(
                model=model_name, messages=messages, tools=definitions, parallel_tool_calls=False,
            )
        except APIError as exc:
            raise RuntimeError(f"OpenAI 请求失败（{type(exc).__name__}）") from exc
        choice = response.choices[0]
        if choice.finish_reason not in {"stop", "tool_calls"}:
            raise RuntimeError(f"模型提前结束（{choice.finish_reason}）")
        return choice.message.model_dump(include={"role", "content", "tool_calls"}, exclude_none=True)

    return ask

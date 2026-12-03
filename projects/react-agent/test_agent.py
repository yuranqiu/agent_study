import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from agent import DEFAULT_QUESTION, build_tools, run_agent
from models import demo_model, tool_call


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tools = build_tools()
        self.trace = []

    def ask(self, question=DEFAULT_QUESTION):
        return run_agent(question, demo_model, self.tools, trace=self.trace.append)

    def test_three_dependent_tools(self):
        answer = self.ask()
        self.assertIn("合计 45 天", answer)
        self.assertIn("[general-books]", answer)
        self.assertEqual([event["tool"] for event in self.trace], ["search_rules", "read_rule", "add_days"])
        hit = self.trace[0]["observation"]["data"][0]
        self.assertEqual(json.loads(self.trace[1]["arguments"]), {"source_id": hit["id"]})
        rule = self.trace[1]["observation"]["data"]
        self.assertEqual(json.loads(self.trace[2]["arguments"]), {
            "loan_days": rule["loan_days"], "renewal_days": rule["renewal_days"],
        })
        self.assertEqual(self.trace[2]["observation"], {"ok": True, "data": 45})

    def test_second_category(self):
        answer = self.ask("课程教材续借一次后总借期是多少天？")
        self.assertIn("合计 21 天", answer)
        self.assertIn("[course-books]", answer)

    def test_answer_uses_fixture_values(self):
        rules = {"equipment": {
            "title": "录音设备", "keywords": ["录音设备"], "loan_days": 8, "renewal_days": 2,
        }}
        with TemporaryDirectory() as work:
            fixture = Path(work) / "rules.json"
            fixture.write_text(json.dumps(rules, ensure_ascii=False), encoding="utf-8")
            answer = run_agent("录音设备续借一次后总借期是多少天？", demo_model, build_tools(fixture))
        self.assertIn("合计 10 天", answer)
        self.assertIn("[equipment]", answer)

    def test_missing_rule_stops_after_search(self):
        answer = self.ask("电子书续借一次后总借期是多少天？")
        self.assertIn("暂时无法回答", answer)
        self.assertEqual([event["tool"] for event in self.trace], ["search_rules"])
        self.assertEqual(self.trace[0]["observation"]["data"], [])

    def test_multiple_categories_request_clarification(self):
        answer = self.ask("普通图书或课程教材续借一次后总借期是多少天？")
        self.assertIn("请指定一种资料类别", answer)
        self.assertEqual([event["tool"] for event in self.trace], ["search_rules"])

    def test_unrelated_question_needs_no_tools(self):
        answer = self.ask("普通图书借阅区周末几点关门？")
        self.assertIn("请询问某类资料续借一次后的总借期", answer)
        self.assertEqual(self.trace, [])

    def test_invalid_tool_arguments(self):
        tool = self.tools["add_days"]
        for arguments in (
            '{', 'null', '[]', '{"loan_days": 30}',
            '{"loan_days": 30, "renewal_days": 15, "extra": 1}',
            '{"loan_days": "30", "renewal_days": 15}',
            '{"loan_days": true, "renewal_days": 15}',
            '{"loan_days": -1, "renewal_days": 15}',
        ):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                tool.execute(arguments)

    def test_errors_are_returned_to_model_with_matching_ids(self):
        def scripted_model(messages, definitions):
            if len(messages) == 2:
                valid_names = {definition["function"]["name"] for definition in definitions}
                self.assertEqual(valid_names, {"search_rules", "read_rule", "add_days"})
                bad_input = tool_call(1, "add_days", {"loan_days": "30", "renewal_days": 15})
                unknown = tool_call(2, "unregistered", {})
                return {"role": "assistant", "tool_calls": bad_input["tool_calls"] + unknown["tool_calls"]}
            for message, expected_id in zip(messages[-2:], ("call_1", "call_2")):
                self.assertEqual(message["role"], "tool")
                self.assertEqual(message["tool_call_id"], expected_id)
                self.assertIs(json.loads(message["content"])["ok"], False)
            return {"role": "assistant", "content": "已收到工具错误。"}

        answer = run_agent(DEFAULT_QUESTION, scripted_model, self.tools)
        self.assertEqual(answer, "已收到工具错误。")

    def test_max_turns_counts_model_calls(self):
        with self.assertRaisesRegex(RuntimeError, "达到 3 轮"):
            run_agent(DEFAULT_QUESTION, demo_model, self.tools, max_turns=3, trace=self.trace.append)
        self.assertEqual([event["turn"] for event in self.trace], [1, 2, 3])
        self.assertIn("合计 45 天", run_agent(DEFAULT_QUESTION, demo_model, self.tools, max_turns=4))

    def test_empty_model_answer_is_a_failure(self):
        def empty_model(_messages, _definitions):
            return {"role": "assistant", "content": " "}

        with self.assertRaisesRegex(RuntimeError, "没有返回最终答案"):
            run_agent(DEFAULT_QUESTION, empty_model, self.tools)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        entry = Path(__file__).with_name("agent.py").resolve()
        return subprocess.run(
            [sys.executable, "-B", str(entry), *args], capture_output=True,
            text=True, encoding="utf-8", timeout=10,
        )

    def test_trace_and_answer_are_separate_streams(self):
        result = self.run_cli("--trace")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("合计 45 天", result.stdout)
        trace = [json.loads(line) for line in result.stderr.splitlines()]
        self.assertEqual([event["turn"] for event in trace], [1, 2, 3])

    def test_turn_limit_is_reported_with_nonzero_exit(self):
        result = self.run_cli("--max-turns", "2")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn("达到 2 轮模型调用上限", result.stderr)


if __name__ == "__main__":
    unittest.main()

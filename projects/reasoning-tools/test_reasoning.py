import json
import unittest

from reasoning import HERE, RULES, Reply, run_case


class ReasoningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
        cls.rules = json.loads(RULES.read_text(encoding="utf-8"))

    def test_fast_route_reads_one_rule(self):
        result = run_case(self.cases["single"], self.rules)
        self.assertEqual((result["route"], result["reasoning_effort"], result["samples"]), ("fast", "low", 1))
        self.assertEqual(result["answer"], {"source_id": "course-books", "days": 21})
        self.assertEqual((result["model_calls"], result["tool_calls"]), (2, 1))
        self.assertIsNone(result["provider_usage"])

    def test_reasoning_route_votes_after_reading_both_rules(self):
        events = []
        result = run_case(self.cases["compare"], self.rules, trace=events.append)
        self.assertEqual((result["route"], result["reasoning_effort"], result["samples"]), ("reasoning", "medium", 3))
        self.assertEqual(result["answer"], {"source_id": "course-books", "days": 24})
        self.assertEqual([vote["count"] for vote in result["votes"]], [2, 1])
        self.assertEqual((result["model_calls"], result["tool_calls"]), (9, 6))
        for index in range(1, 4):
            calls = [event for event in events if event["sample"] == index and "tool" in event]
            self.assertEqual([event["observation"]["total_days"] for event in calls], [45, 21])

    def test_three_different_votes_leave_no_answer(self):
        result = run_case(self.cases["split"], self.rules)
        self.assertEqual(result["status"], "no_consensus")
        self.assertEqual([vote["days"] for vote in result["votes"]], [23, 24, 25])
        self.assertNotIn("answer", result)

    def test_round_limit_blocks_all_votes(self):
        result = run_case(self.cases["compare"], self.rules, max_turns=2)
        self.assertEqual(result["status"], "no_consensus")
        self.assertEqual(result["votes"], [])
        self.assertEqual(result["errors"], ["达到 2 轮模型调用上限"] * 3)

    def test_model_that_skips_evidence_cannot_cast_a_vote(self):
        def model(_messages):
            return Reply({"role": "assistant", "content": '{"source_id":"course-books","days":21}'})

        result = run_case(self.cases["single"], self.rules, online=(model, "test-model"))
        self.assertEqual(result["status"], "no_consensus")
        self.assertEqual(result["errors"], ["采样未读完本题所需的规则"])

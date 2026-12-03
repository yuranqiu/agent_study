import json
import unittest

from workflow import HERE, RULES, run_notice


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = json.loads(RULES.read_text(encoding="utf-8"))
        cls.briefs = json.loads((HERE / "briefs.json").read_text(encoding="utf-8"))

    def test_roles_handoff_evidence_and_publish_notice(self):
        events = []
        result = run_notice(self.briefs["notice"], self.rules, trace=events.append)
        self.assertEqual([event["role"] for event in events], ["researcher", "writer", "reviewer"])
        self.assertEqual(events[0]["evidence"], events[1]["draft"])
        self.assertEqual(result, {
            "status": "approved", "drafts": 1, "notice": "课程教材初始借期 14 天。来源 [course-books]。",
        })

    def test_reviewer_sends_incorrect_draft_back_to_writer(self):
        events = []
        result = run_notice(self.briefs["revise"], self.rules, trace=events.append)
        self.assertEqual([event["role"] for event in events], [
            "researcher", "writer", "reviewer", "writer", "reviewer",
        ])
        self.assertEqual(events[1]["draft"]["loan_days"], 45)
        self.assertEqual(events[2]["status"], "revise")
        self.assertEqual(events[2]["correction"], 30)
        self.assertEqual(events[3]["draft"]["loan_days"], 30)
        self.assertEqual(result["drafts"], 2)
        self.assertIn("普通图书初始借期 30 天", result["notice"])

    def test_draft_limit_blocks_publication(self):
        result = run_notice(self.briefs["revise"], self.rules, max_drafts=1)
        self.assertEqual(result, {
            "status": "rejected", "drafts": 1, "reason": "公告请使用初始借期 30 天",
        })

    def test_missing_evidence_stops_before_writing(self):
        events = []
        result = run_notice(self.briefs["missing"], self.rules, trace=events.append)
        self.assertEqual([event["role"] for event in events], ["researcher"])
        self.assertEqual(result, {"status": "missing", "drafts": 0, "reason": "没有该类别的借阅规则"})

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rag import HERE, answer, evaluate, load_chunks, retrieve


class RAGTests(unittest.TestCase):
    def setUp(self):
        self.chunks = load_chunks()

    def test_json_rule_is_cited(self):
        hits = retrieve("课程教材的初始借期是几天？", self.chunks, "hybrid")
        self.assertEqual(hits[0].file, "rules.json")
        self.assertIn("初始借期 14 天", answer(hits))
        self.assertTrue(answer(hits).endswith("[course-books]"))

    def test_alias_recovers_markdown_evidence(self):
        self.assertEqual(retrieve("归还点", self.chunks, "bm25"), [])
        hits = retrieve("归还点", self.chunks, "hybrid")
        self.assertEqual(hits[0].file, "handbook.md")
        self.assertIn("一楼流通台", answer(hits))
        self.assertTrue(answer(hits).endswith("[return-desk]"))

    def test_no_evidence_has_no_citation(self):
        hits = retrieve("电子书怎么下载？", self.chunks, "hybrid")
        self.assertEqual(hits, [])
        self.assertEqual(answer(hits), "库中没有匹配的资料，暂时无法回答。")

    def test_answer_is_read_from_the_current_corpus(self):
        with TemporaryDirectory() as directory:
            handbook = Path(directory) / "handbook.md"
            handbook.write_text("# 手册\n\n## return-desk\n请将书交到二楼还书台。\n", encoding="utf-8")
            hits = retrieve("归还点", load_chunks(handbook_file=handbook), "hybrid")
        self.assertEqual(answer(hits), "请将书交到二楼还书台。 [return-desk]")

    def test_eval_separates_retrieval_and_refusal(self):
        cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(evaluate(self.chunks, cases, "bm25")["hit_at_1"], "1/2")
        self.assertEqual(evaluate(self.chunks, cases, "hybrid"), {
            "method": "hybrid", "hit_at_1": "2/2", "evidence_matches": "2/2", "declined": "1/1",
        })

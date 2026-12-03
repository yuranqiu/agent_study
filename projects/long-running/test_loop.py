from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from loop import HERE, connect


class LoopTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "loop.sqlite3"

    def command(self, *args, expected_code=0):
        run = subprocess.run(
            [sys.executable, "-B", str(HERE / "loop.py"), "--db", str(self.db), *args],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(run.returncode, expected_code, run.stderr)
        return json.loads(run.stdout) if run.stdout else run.stderr

    def test_separate_processes_resume_and_publish_once(self):
        self.assertEqual(self.command("enqueue", "course-guide")["state"], "queued")
        self.assertEqual(self.command("tick")["state"], "review")
        self.assertEqual(self.command("tick")["state"], "awaiting_approval")
        self.assertEqual(self.command("tick")["state"], "idle")
        self.assertEqual(self.command("approve", "course-guide")["state"], "approved")
        self.assertEqual(self.command("tick")["state"], "done")
        self.assertEqual(self.command("tick")["state"], "idle")
        self.assertEqual(self.command("approve", "course-guide")["state"], "already_approved")
        result = self.command("status")
        self.assertEqual(result["jobs"][0]["result"], "课程教材初始借期 14 天。来源 [course-books]。")
        self.assertEqual([event["state"] for event in result["events"]], [
            "queued", "review", "awaiting_approval", "approved", "done",
        ])

    def test_incorrect_draft_returns_to_revision_and_cannot_be_approved(self):
        self.command("enqueue", "journal-guide")
        self.command("tick")
        self.assertEqual(self.command("tick")["state"], "revision")
        self.assertIn("revision", self.command("approve", "journal-guide", expected_code=1))
        self.assertIsNone(self.command("status")["jobs"][0]["result"])
        self.assertEqual(self.command("tick")["state"], "review")
        self.assertEqual(self.command("tick")["state"], "awaiting_approval")
        self.assertEqual(self.command("status")["jobs"][0]["draft_days"], 7)

    def test_triage_advances_a_second_job_while_first_waits(self):
        self.command("enqueue", "journal-guide")
        self.command("enqueue", "course-guide")
        self.assertEqual(self.command("enqueue", "course-guide")["state"], "already_queued")
        self.assertEqual(self.command("tick")["job_id"], "course-guide")
        self.assertEqual(self.command("tick")["state"], "awaiting_approval")
        self.assertEqual(self.command("tick")["job_id"], "journal-guide")

    def test_concurrent_ticks_write_each_transition_once(self):
        self.command("enqueue", "course-guide")
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: self.command("tick"), range(2)))
        self.assertCountEqual([result["state"] for result in results], ["review", "awaiting_approval"])
        self.assertEqual(len(self.command("status")["events"]), 3)

    def test_changed_draft_fails_final_verification(self):
        self.command("enqueue", "course-guide")
        self.command("tick")
        self.command("tick")
        self.command("approve", "course-guide")
        with closing(connect(self.db)) as db, db:
            db.execute("UPDATE jobs SET draft_days = ? WHERE id = ?", (99, "course-guide"))
        self.assertEqual(self.command("tick", expected_code=1)["state"], "blocked")
        self.assertIsNone(self.command("status")["jobs"][0]["result"])

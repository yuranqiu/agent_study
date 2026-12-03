import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from replay import HERE, run_replay


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.replays = json.loads((HERE / "replays.json").read_text(encoding="utf-8"))

    def test_lookup_clicks_two_buttons_and_captures_frames(self):
        with TemporaryDirectory() as directory:
            shots = Path(directory) / "frames"
            result, events = run_replay(self.replays["lookup"], screenshots=shots)
            self.assertEqual([event["observation"] for event in events if "observation" in event], [
                "home", "catalog", "rule",
            ])
            self.assertEqual(len(list(shots.glob("*.png"))), 3)
            self.assertTrue((shots / "02-rule.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(result, {"status": "done", "screen": "rule", "text": "课程教材 · 初始借期 14 天"})

    def test_drift_leaves_catalog_unchanged(self):
        result, events = run_replay(self.replays["drift"])
        self.assertEqual(result["status"], "target_mismatch")
        self.assertEqual(result["screen"], "catalog")
        self.assertIsNone(events[-1]["actual"])

    def test_register_waits_for_confirmation(self):
        result, events = run_replay(self.replays["register"])
        self.assertEqual(result["status"], "waiting_confirmation")
        self.assertEqual(result["screen"], "rule")
        self.assertEqual(sum(event.get("status") == "clicked" for event in events), 2)

    def test_register_moves_to_next_screen_with_confirmation(self):
        result, _ = run_replay(self.replays["register"], approved=True)
        self.assertEqual(result, {"status": "done", "screen": "registered", "text": "本次演练已登记。"})

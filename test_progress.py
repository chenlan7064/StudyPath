import json
from pathlib import Path
import unittest

from study import build_plan, format_plan


class PriorLearningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.topics = json.loads(Path(__file__).with_name("skills.json").read_text("utf8"))

    def render(self, goals, done):
        return format_plan(self.topics, build_plan(self.topics, goals), done)

    def test_start_with_the_first_remaining_exercise(self):
        for done, first in [([], "python"), (["python"], "metrics"),
                            (["python", "metrics"], "gnn")]:
            with self.subTest(done=done):
                text = self.render(["gnn"], done)
                self.assertIn(f"先练 {first}　{self.topics[first]['check']}", text)
                self.assertEqual(text.count("先练 "), 1)

    def test_shared_http_does_not_hide_test(self):
        text = self.render(["rag", "tools"], ["http"])
        self.assertIn("待核对 8 项", text)
        self.assertIn("rag → http(已学) → test", text)
        self.assertIn("tools → http(已学) → test", text)
        self.assertIn("自动化测试", text)
        self.assertNotIn(". http ", text)

    def test_goal_marked_without_prerequisites(self):
        text = self.render(["http"], ["http", "http"])
        self.assertIn("待核对 2 项", text)
        self.assertIn("http(已学) → test → python", text)
        self.assertNotIn("[目标]", text)

    def test_no_remaining_topics(self):
        text = self.render(["test"], ["python", "test"])
        self.assertIn("待核对 0 项", text)
        self.assertNotIn("1. ", text)
        self.assertNotIn("先练 ", text)

    def test_unrelated_does_not_change_steps(self):
        full = self.render(["tools"], [])
        other = self.render(["tools"], ["java"])
        self.assertIn("java", other)
        self.assertEqual(full[full.index(" 1."):], other[other.index(" 1."):])

    def test_unknown_is_rejected(self):
        with self.assertRaisesRegex(ValueError, r"typo.*python study\.py"):
            self.render(["tools"], ["python", "typo"])

    def test_all_marked_does_not_override_invalid_graph(self):
        for prerequisites in (["a"], ["absent"]):
            topics = {"a": {"requires": prerequisites}}
            with self.subTest(edges=prerequisites), self.assertRaises(ValueError):
                format_plan(topics, build_plan(topics, ["a"]), ["a"])

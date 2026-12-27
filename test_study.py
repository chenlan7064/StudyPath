import json
from pathlib import Path
import unittest

from study import describe


class LookupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.topics = json.loads(Path(__file__).with_name('skills.json').read_text('utf8'))

    def test_first_step(self):
        self.assertIn("可以从这里开始", describe(self.topics, "python"))

    def test_unknown_is_not_a_first_step(self):
        result = describe(self.topics, "absent")
        self.assertIn("未收录", result)
        self.assertNotIn("可以从这里开始", result)

    def test_direct_only(self):
        result = describe(self.topics, "dense")
        self.assertIn("关键词检索", result)
        self.assertNotIn("SQL 与数据建模", result)

    def test_incomplete_topic_is_not_an_unknown_query(self):
        damaged = dict(self.topics)
        damaged["gnn"] = dict(damaged["gnn"], requires=["python", "metrcs"])
        with self.assertRaisesRegex(ValueError, r"gnn\.requires.*metrcs"):
            describe(damaged, "gnn")
        self.assertIn("未收录 metrcs", describe(damaged, "metrcs"))
        self.assertIn("可以从这里开始", describe(damaged, "python"))

    def test_direct_lookup_stops_after_one_edge(self):
        damaged = dict(self.topics)
        damaged["metrics"] = dict(damaged["metrics"], requires=["pythno"])
        self.assertEqual(describe(self.topics, "gnn"), describe(damaged, "gnn"))

    def test_dependencies_exist(self):
        for key, topic in self.topics.items():
            with self.subTest(key=key):
                self.assertEqual(len(topic["requires"]),len(set(topic["requires"])))
                self.assertNotIn(key, topic["requires"])
                for dep in topic["requires"]:
                    self.assertIn(dep, self.topics)

    def test_no_circular_preconditions(self):
        # Repeatedly learn all available topics. Any remaining cycle blocks progress.
        pending = set(self.topics)
        while pending:
            available = {k for k in pending if pending.isdisjoint(self.topics[k]["requires"])}
            self.assertTrue(available, pending)
            pending -= available

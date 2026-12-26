import json
from pathlib import Path
import unittest

from study import build_plan


class PlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.topics = json.loads(Path(__file__).with_name("skills.json").read_text("utf8"))

    def test_shared_prerequisites_keep_both_reasons(self):
        plan = build_plan(self.topics, ["rag", "tools"])
        self.assertEqual(set(plan), set("python test http metrics sql sparse dense rag tools".split()))
        self.assertEqual({key for key in plan if len(plan[key]) == 2},
                         {"python", "test", "http", "metrics"})
        self.assertEqual(plan["python"], {
            "rag": ["rag", "http", "test", "python"],
            "tools": ["tools", "metrics", "python"],
        })
        done = set()
        for key in plan:
            self.assertTrue(done.issuperset(self.topics[key]["requires"]), key)
            done.add(key)

    def test_reversed_search_order_is_not_a_schedule(self):
        plan = build_plan(self.topics, ["gnn"])
        self.assertEqual(list(plan), ["python", "metrics", "gnn"])
        self.assertEqual(plan["python"]["gnn"], ["gnn", "python"])

    def test_a_goal_can_itself_be_a_prerequisite(self):
        plan = build_plan(self.topics, ["http", "tools", "tools"])
        self.assertEqual(plan["http"], {"http": ["http"], "tools": ["tools", "http"]})
        self.assertEqual(len(plan), 5)

    def test_invalid_input(self):
        for ids in [[], ["rag", "typo"]]:
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                build_plan(self.topics, ids)

    def test_missing_dependency_is_not_a_starting_point(self):
        graph = {"a": {"requires": ["b"]}}
        with self.assertRaisesRegex(ValueError, "b"):
            build_plan(graph, ["a"])

    def test_cycles_only_block_affected_goals(self):
        graph = {"a": {"requires": ["b"]}, "b": {"requires": ["a"]},
                 "c": {"requires": []}}
        self.assertEqual(build_plan(graph, ["c"]), {"c": {"c": ["c"]}})
        with self.assertRaisesRegex(ValueError, "循环"):
            build_plan(graph, ["a", "c"])

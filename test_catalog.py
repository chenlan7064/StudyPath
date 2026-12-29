from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class CatalogTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.catalog = self.folder / "skills.json"
        shutil.copyfile(Path(__file__).with_name("study.py"), self.folder / "study.py")

    def cli(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "study.py", *args],
            cwd=self.folder, capture_output=True, encoding="utf8", timeout=15,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        if status:
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn("skills.json", result.stderr)
            return result.stderr
        return result.stdout

    def test_copied_topic_cannot_replace_existing_prerequisites(self):
        source = Path(__file__).with_name("skills.json").read_text("utf-8-sig")
        extra = '"tx": {"title":"表单事务","requires":["http"],"check":"防止重发"}'
        duplicate = source.rstrip()[:-1] + ",\n" + extra + "\n}"
        self.catalog.write_text(duplicate, encoding="utf8")
        plan = ("--plan", "tx", "--done", "python", "test", "http")
        for args in [(), ("tx",), plan]:
            with self.subTest(args=args):
                message = self.cli(*args, status=2)
                self.assertIn("tx", message)
                self.assertIn("重复", message)

        repaired = duplicate.replace(extra, extra.replace('"tx"', '"form"'))
        self.catalog.write_text(repaired, encoding="utf-8-sig")
        self.assertIn("先练 sql", self.cli(*plan))
        self.assertIn("表单事务", self.cli("form"))

    def test_repeated_field_is_not_silently_overwritten(self):
        self.catalog.write_text(
            '{"tx":{"title":"事务","requires":["sql"],"requires":[],"check":"练习"}}',
            encoding="utf8",
        )
        self.assertIn("requires", self.cli("--plan", "tx", status=2))

    def test_malformed_record_stops_before_printing_the_catalog(self):
        for entry, field in [
            ('{"title":"事务"}', "tx.requires"),
            ('{"title":"事务","requires":"sql"}', "tx.requires"),
            ('{"title":"事务","requires":[1]}', "tx.requires"),
            ('{"requires":[]}', "tx.title"),
            ('{"title":"事务","requires":[],"check":123}', "tx.check"),
        ]:
            with self.subTest(entry=entry):
                self.catalog.write_text('{"sql":{"title":"查询","requires":[]}, "tx":'+entry+'}', encoding="utf8")
                self.assertIn(field, self.cli(status=2))

    def test_missing_exercise_has_a_hint(self):
        self.catalog.write_text('{"tx":{"title":"事务","requires":[]}}', encoding="utf8")
        self.assertIn("tx.check", self.cli("tx"))
        self.assertIn("tx.check", self.cli("--plan", "tx"))

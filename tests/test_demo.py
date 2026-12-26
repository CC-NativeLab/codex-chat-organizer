"""面向使用者的示例与命令行回归测试。"""
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/codex-chat-organizer/scripts/plan.py"
EXAMPLE = ROOT / "examples/sidebar.json"


class CommandTests(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args],
                              capture_output=True, text=True, encoding="utf-8")

    def test_public_example(self):
        result = self.invoke(EXAMPLE, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads(result.stdout)
        self.assertEqual(len(rows), 8)
        self.assertEqual([r["id"] for r in rows if r["review"]], ["d"])
        self.assertEqual([r["id"] for r in rows if r["after"]["sectionId"] == "pinned"], ["a", "e"])
        groups = [r["after"]["projectId"] for r in rows]
        self.assertEqual(groups, ["plane", "island", None, None, "island", "plane", "island", "plane"])

    def test_diff_and_exit_codes(self):
        result = self.invoke(EXAMPLE, "--after", EXAMPLE, "--json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(json.loads(result.stdout)["differences"]), 6)
        expected = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        for row, pid in zip(expected["threads"], ["plane", "island", None, None, "island", "plane", "island", "plane"]):
            row["projectId"] = pid
            if row["id"] in ("a", "e"):
                row["sectionId"] = "pinned"
        with tempfile.TemporaryDirectory() as directory:
            after = Path(directory) / "result.json"
            after.write_text(json.dumps(expected), encoding="utf-8")
            checked = self.invoke(EXAMPLE, "--after", after, "--json")
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertEqual(json.loads(checked.stdout)["differences"], [])

    def test_invalid_version_or_incomplete_time(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.json"
            for bad in (True, 1.0, "2026-06-07T19Z", "2026-06-07T21:00+08:77"):
                source = json.loads(EXAMPLE.read_text(encoding="utf-8"))
                if isinstance(bad, str):
                    source["threads"][0]["userAt"] = [bad]
                else:
                    source["version"] = bad
                path.write_text(json.dumps(source), encoding="utf-8")
                out = self.invoke(path)
                self.assertEqual(out.returncode, 2)
                self.assertNotIn("Traceback", out.stderr)

    def test_demo_element_ids_are_unique(self):
        class Elements(HTMLParser):
            def handle_starttag(self, tag, attrs):
                element_id = dict(attrs).get("id")
                if element_id:
                    elements.append((element_id, tag))

        elements = []
        Elements().feed((ROOT / "docs/index.html").read_text(encoding="utf-8"))
        ids = [item[0] for item in elements]
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)), "图标和表单控件不能共用 ID")

    def test_install_prompt_is_identical(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        page = (ROOT / "docs/index.html").read_text(encoding="utf-8")
        prompt = readme.split("```text\n", 1)[1].split("\n```", 1)[0]
        self.assertIn(">" + prompt + "</textarea>", page)
        self.assertIn("$skill-installer", prompt)
        skill = ROOT / prompt.split("/tree/main/")[1]
        self.assertTrue((skill / "SKILL.md").is_file())

"""Isolated tests for the installed Skill and its local scheduler handoff."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile


SKILL = Path(__file__).resolve().parents[1] / "skills" / "codex-chat-organizer"
SOURCE = SKILL / "scripts" / "setup.py"
spec = importlib.util.spec_from_file_location("organizer_setup", SOURCE)
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


def cli(script, *args, home):
    return subprocess.run([sys.executable, "-I", "-B", str(script), *args],
                          env={**os.environ, "CODEX_HOME": str(home), "PYTHONUTF8": "1"},
                          capture_output=True, text=True, encoding="utf-8")


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "临时 空间"
        self.home = self.root / "Codex Home"
        self.dest = self.home / "skills" / setup.NAME
        self.source = self.root / "unpacked" / setup.NAME
        self.script = self.source / "scripts" / "setup.py"
        self.root.mkdir()
        archive = self.root / "skill.zip"
        with zipfile.ZipFile(archive, "w") as z:
            for f in sorted(setup.FILES):
                z.write(SKILL / f, setup.NAME + "/" + f)
        with zipfile.ZipFile(archive) as z:
            z.extractall(self.source.parent)

    def test_install_from_zip_idempotent_then_remove_download(self):
        (self.source / "extra.txt").write_text("not in runtime", encoding="utf-8")
        first = cli(self.script, "install", home=self.home)
        self.assertEqual(first.returncode, 0, first.stderr)
        for option in setup.CHOICES:
            self.assertIn(option, first.stdout)
        self.assertEqual(setup.installed_files(self.dest), setup.payload(SKILL, setup.FILES))
        self.assertFalse((self.dest / "extra.txt").exists())
        old = (self.dest / "SKILL.md").stat().st_mtime_ns
        second = cli(self.script, "install", home=self.home)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(old, (self.dest / "SKILL.md").stat().st_mtime_ns)
        shutil.rmtree(self.source.parent)
        result = cli(self.dest / "scripts/setup.py", "reminder", "--frequency", "daily",
                     "--at", "08:30", home=self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("每天 08:30", result.stdout)
        self.assertNotIn("FREQ=", result.stdout)
        self.assertEqual(set(self.home.iterdir()), {self.home / "skills"})

    def test_changed_or_additional_files_are_preserved(self):
        cli(self.script, "install", home=self.home).check_returncode()
        entry = self.dest / "SKILL.md"
        entry.write_text("local custom content", encoding="utf-8")
        for flag in ((), ("--upgrade",)):
            result = cli(self.script, "install", *flag, home=self.home)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(entry.read_text(encoding="utf-8"), "local custom content")
        shutil.copyfile(self.source / "SKILL.md", entry)
        (self.dest / "notes").write_bytes(b"private")
        self.assertEqual(cli(self.script, "install", "--upgrade", home=self.home).returncode, 2)
        self.assertEqual((self.dest / "notes").read_bytes(), b"private")

    def test_missing_files_do_not_create_skill_folder(self):
        (self.source / "references/reminders.md").unlink()
        result = cli(self.script, "install", home=self.home)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.dest.exists())

    def test_never_follows_link_to_another_directory(self):
        self.home.mkdir(parents=True)
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        try:
            (self.home / "skills").symlink_to(elsewhere, target_is_directory=True)
        except OSError:
            self.skipTest("symbolic links unavailable")
        self.assertEqual(cli(self.script, "install", home=self.home).returncode, 2)
        self.assertEqual(list(elsewhere.iterdir()), [])

    def test_recognized_legacy_requires_upgrade_and_gets_backup(self):
        for f in setup.ORIGINAL:
            p = self.dest / f
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"test predecessor")
        original = setup.installed_files(self.dest)
        with patch.dict(os.environ, CODEX_HOME=str(self.home)), \
                patch.object(setup, "ORIGINAL_DIGEST", setup.fingerprint(original)):
            with self.assertRaises(ValueError):
                setup.install()
            self.assertEqual(setup.installed_files(self.dest), original)
            setup.install(upgrade=True)
        self.assertEqual(setup.installed_files(self.dest), setup.payload(SKILL, setup.FILES))
        backup, = (self.home / "skill-backups").glob("*/" + setup.NAME)
        self.assertEqual(setup.installed_files(backup), original)


class ScheduleTests(unittest.TestCase):
    def test_clock_and_weekday_matrix(self):
        weekdays = "MO TU WE TH FR SA SU".split()
        for f, gap in [("daily", 1), ("weekly", 1), ("biweekly", 2)]:
            for day in ([None] if f == "daily" else range(1, 8)):
                for at in ("00:00", "09:05", "23:59"):
                    with self.subTest(f=f, day=day, at=at):
                        draft = setup.reminder(f, day, at)
                        fields = draft["fields"]
                        parts = dict(x.split("=") for x in fields["rrule"].split(";"))
                        self.assertEqual(parts["FREQ"], "DAILY" if day is None else "WEEKLY")
                        self.assertEqual(int(parts["INTERVAL"]), gap)
                        self.assertEqual(parts.get("BYDAY"), weekdays[day-1] if day else None)
                        self.assertEqual((int(parts["BYHOUR"]), int(parts["BYMINUTE"])),
                                         tuple(map(int, at.split(":"))))
                        self.assertEqual(fields["destination"], "thread")
                        self.assertEqual(fields["kind"], "heartbeat")
                        self.assertEqual(fields["status"], "ACTIVE")
                        self.assertEqual(fields["name"], setup.TITLE)
                        self.assertEqual(fields["prompt"].splitlines()[-1], draft["message"])
                        self.assertNotIn("mode", fields)  # decide create vs update only after lookup
                        self.assertNotIn("targetThreadId", fields)

    def test_off_emits_no_request_and_no_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "uncreated"
            result = cli(SOURCE, "reminder", "--frequency", "off", "--json", home=home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("fields", json.loads(result.stdout))
            self.assertFalse(home.exists())

    def test_no_silent_defaults_and_no_extra_payloads(self):
        for freq, day, clock in [
            ("weekly", None, "12:00"), ("daily", 5, "17:00"), ("weekly", True, "17:00"),
            ("daily", None, None), ("off", None, "18:00"), ("monthly", None, "08:00"),
            ("biweekly", 0, "12:00"), ("weekly", 8, "16:00"), ("daily", None, "24:00"),
            ("daily", None, "16:60"), ("weekly", 1, "12:00\nFREQ=DAILY"),
        ]:
            with self.subTest(freq=freq, day=day, clock=clock), self.assertRaises(ValueError):
                setup.reminder(freq, day, clock)

    def test_human_and_json_previews_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = ("reminder", "--frequency", "biweekly", "--day", "5", "--at", "18:00")
            human = cli(SOURCE, *args, home=tmp)
            data = cli(SOURCE, *args, "--json", home=tmp)
            draft = json.loads(data.stdout)
            self.assertIn(draft["summary"], human.stdout)
            self.assertIn(draft["message"], human.stdout)
            self.assertNotIn("RRULE", human.stdout)
            self.assertNotIn("FREQ=", human.stdout)
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()

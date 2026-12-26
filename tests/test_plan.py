"""只使用合成清单，覆盖归类、置顶和整理后的核对。"""
import importlib.util
import unittest
from copy import deepcopy
from pathlib import Path


script = Path(__file__).resolve().parents[1] / "skills" / "codex-chat-organizer" / "scripts" / "plan.py"
spec = importlib.util.spec_from_file_location("organizer_plan", script)
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)

DAY = {"pinDate": "2025-03-21", "timezone": "Asia/Shanghai"}
MIDNIGHT = "2025-03-20T16:00:00Z"


def thread(uid="1", title="讨论", host="local", **fields):
    row = dict(id=uid, title=title, source="chatgpt" if host is None else "codex",
               projectId=None, sectionId=None)
    if host is not None:
        row["hostId"] = host
    return {**row, **fields}


def snapshot(*threads, **settings):
    projects = [
        dict(id="a", label="PaperJet", aliases=["纸飞机", "PJ", "A+B"], projectKind="local", hostId="local"),
        dict(id="b", label="海图", projectKind="local", hostId="local"),
        dict(id="r", label="灯塔", projectKind="remote", hostId="server"),
        dict(id="c", label="云杉", projectKind="chatgpt"),
    ]
    return dict(version=1, projects=projects, threads=list(threads), **settings)


class PlanTests(unittest.TestCase):
    def test_normalization_boundaries_and_literal_aliases(self):
        for title, match in [("更新ＰＡＰＥＲＪＥＴ首页", "a"), ("纸飞机 pj", "a"), ("A+B", "a"),
                             ("AAAB", None), ("fooPJ", None), ("PaperJet2", None)]:
            with self.subTest(title=title):
                row, = planner.plan(snapshot(thread(title=title)))
                self.assertEqual(row["after"]["projectId"], match)
                self.assertFalse(row["review"])

    def test_source_and_host_conflicts_even_with_explicit_target(self):
        for host, target in [(None, "a"), (None, "r"), ("local", "c"), ("local", "r"),
                             ("server", "a"), ("other", "r")]:
            with self.subTest(host=host, target=target):
                row, = planner.plan(snapshot(thread(host=host, targetProjectId=target)))
                self.assertEqual(row["before"], row["after"])
                self.assertTrue(row["review"])

    def test_ambiguous_and_existing_placement_require_review(self):
        for t in [thread(title="纸飞机 海图"), thread(title="纸飞机", projectId="b")]:
            with self.subTest(thread=t):
                row, = planner.plan(snapshot(t))
                self.assertEqual(row["before"], row["after"])
                self.assertTrue(row["review"])
                t["targetProjectId"] = "a"
                resolved, = planner.plan(snapshot(t))
                self.assertEqual(resolved["after"]["projectId"], "a")
                self.assertFalse(resolved["review"])

    def test_lock_preserves_both_fields(self):
        t = thread(projectId="a", targetProjectId="b", userAt=[MIDNIGHT], locked=True)
        row, = planner.plan(snapshot(t, **DAY))
        self.assertEqual(row["after"], {"projectId": "a", "sectionId": None})

    def test_only_verified_user_activity_within_local_day(self):
        for values, pinned in [([], False), (["2025-03-20T15:59:59Z"], False),
                               ([MIDNIGHT], True), (["2025-03-21T16:00:00Z"], False),
                               (["2025-03-19T00:00:00Z", "2025-03-21T23:59:59+08:00"], True)]:
            with self.subTest(values=values):
                row, = planner.plan(snapshot(thread(userAt=values, updatedAt=MIDNIGHT), **DAY))
                self.assertEqual(row["after"]["sectionId"], "pinned" if pinned else None)
                self.assertFalse(row["review"])
        row, = planner.plan(snapshot(thread(updatedAt=MIDNIGHT), **DAY))
        self.assertIsNone(row["after"]["sectionId"])
        self.assertTrue(row["review"])

    def test_pins_and_custom_sections_survive(self):
        pinned, grouped = planner.plan(snapshot(
            thread("1", "海图", sectionId="pinned", userAt=[]),
            thread("2", sectionId="收藏", userAt=[MIDNIGHT]), **DAY))
        self.assertEqual(pinned["after"], {"projectId": "b", "sectionId": "pinned"})
        self.assertFalse(pinned["review"])
        self.assertEqual(grouped["after"], grouped["before"])
        self.assertTrue(grouped["review"])

    def test_batch_identity_verification_and_idempotence(self):
        data = snapshot(thread("1", "海图"), thread("1", "灯塔", "server"),
                        thread("1", "云杉", None, userAt=[MIDNIGHT]), **DAY)
        original = deepcopy(data)
        rows = planner.plan(data)
        self.assertEqual(data, original)
        self.assertEqual([r["after"]["projectId"] for r in rows], ["b", "r", "c"])
        self.assertEqual(rows[2]["after"]["sectionId"], "pinned")
        after = deepcopy(data)
        for t, row in zip(after["threads"], rows):
            t.update(row["after"])
        self.assertTrue(all(r["before"] == r["after"] for r in planner.plan(after)))
        local, remote, cloud = after["threads"]
        local["title"] = "改名"
        after["threads"] = [cloud, thread("extra"), local, remote]
        self.assertEqual(planner.verify(rows, after), [])
        after["threads"].remove(remote)
        cloud["sectionId"] = None
        diff = planner.verify(rows, after)
        self.assertEqual(len(diff), 2)
        actual = {(d["source"], d["hostId"]): d["actual"] for d in diff}
        self.assertIsNone(actual["codex", "server"])
        self.assertEqual(actual["chatgpt", None], {"projectId": "c", "sectionId": None})

    def test_duplicate_ids(self):
        for field in ("projects", "threads"):
            with self.subTest(field=field):
                data = snapshot(thread())
                data[field].append(data[field][0].copy())
                with self.assertRaises(ValueError):
                    planner.plan(data)

    def test_invalid_input(self):
        for fields in [dict(title="多行\n标题"), dict(source="unknown"), dict(hostId=None),
                       dict(projectId="missing"), dict(targetProjectId="missing"), dict(locked=1),
                       dict(userAt=""), dict(userAt=["2025-03-21T12:30:00"])]:
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                planner.plan(snapshot(thread(**fields), **DAY))
        for settings in [dict(pinDate="2025-03-21"), dict(DAY, pinDate="2025-02-29"),
                         dict(DAY, timezone="Invalid/Zone")]:
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                planner.plan(snapshot(thread(), **settings))
        for field in ("projectId", "sectionId"):
            t = thread()
            del t[field]
            with self.subTest(missing=field), self.assertRaises(ValueError):
                planner.plan(snapshot(t))


if __name__ == "__main__":
    unittest.main()

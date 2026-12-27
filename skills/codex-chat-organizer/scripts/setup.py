#!/usr/bin/env python3
"""仅安装本地 Skill 或生成提醒草案。不读对话、不联网、不直接预约。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

NAME = "codex-chat-organizer"
SOURCE = Path(__file__).resolve().parents[1]
ORIGINAL = {"SKILL.md", "agents/openai.yaml", "references/desktop.md",
            "references/planner.md", "scripts/plan.py"}
FILES = ORIGINAL | {"references/reminders.md", "scripts/setup.py"}
# Only the published five-file predecessor is eligible for an in-place update.
ORIGINAL_DIGEST = "62910d80f258ec8e121d2f2d2976b45d7a18ee08cf2d5a364298348671922a32"
TITLE = "对话收纳师 · 整理 Codex 侧栏"
QUESTION = "大扫帚到岗了！多久问你一次，要不要整理 Codex 侧栏？"
CHOICES = ["每天一次", "每周一次", "每两周一次", "先不开"]
MESSAGE = "🧹 大扫帚来报到。要不要整理一下 Codex 侧栏？回「整理吧」「先预览」或「这次跳过」。"
PROMPT = ("这是「对话收纳师」的定时提醒。只在这条 Codex 对话里原样发出下面一句话，发完就结束本次运行。"
          "不读取侧栏、历史、文件或消息，不调用其他工具，不移动或删除任何内容。旧回复不代表这次同意。\n" + MESSAGE)


def payload(root, names):
    result = {}
    for name in sorted(names):
        p = root / name
        if p.parent.is_symlink() or p.is_symlink() or not p.is_file():
            raise ValueError("安装包缺少文件或含链接，请重新解压完整技能包。")
        result[name] = p.read_bytes()
        if not result[name]:
            raise ValueError("安装包里有空文件，请重新下载。")
    return result


def fingerprint(files):
    digest = hashlib.sha256()
    for name in sorted(files):
        digest.update(name.encode("ascii") + b"\0" + files[name].replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()


def installed_files(root):
    conflict = "已有同名目录，可能包含自己的改动。已保留原件，未覆盖。"
    if not root.is_dir() or root.is_symlink():
        raise ValueError(conflict)
    names = set()
    for p in root.rglob("*"):
        name = p.relative_to(root).as_posix()
        if p.is_symlink():
            raise ValueError(conflict)
        if p.is_dir() and name in ("agents", "references", "scripts"):
            continue
        if name not in FILES or not p.is_file():
            raise ValueError(conflict)
        names.add(name)
    if names not in (FILES, ORIGINAL):
        raise ValueError(conflict)
    return payload(root, names)


def install(upgrade=False):
    data = payload(SOURCE, FILES)
    if b"\nname: codex-chat-organizer\n" not in data["SKILL.md"].replace(b"\r\n", b"\n"):
        raise ValueError("技能名不匹配，未安装。")
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    if not home.is_absolute():
        raise ValueError("请先确认 CODEX_HOME 的绝对路径。")
    parent = home / "skills"
    target = parent / NAME
    if parent.is_symlink() or target.is_symlink():
        raise ValueError("技能目录是链接，未写入。请先核对安装位置。")
    old = None
    if target.exists():
        old = installed_files(target)
        if fingerprint(old) == fingerprint(data):
            return "已安装，文件一致，没有重复安装。"
        if old.keys() != ORIGINAL or fingerprint(old) != ORIGINAL_DIGEST:
            raise ValueError("已有同名技能，内容与已知原版不同。已保留原件，未覆盖。")
        if not upgrade:
            raise ValueError("发现原版对话收纳师。需要升级时使用 install --upgrade，原版会自动备份。")
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".organizer-", dir=parent) as tmp:
        staged = Path(tmp) / NAME
        for name, content in data.items():
            dst = staged / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(content)
        if installed_files(staged) != data:
            raise ValueError("复制校验未通过，未替换原件。")
        if old is not None:
            backups = home / "skill-backups"
            if backups.is_symlink():
                raise ValueError("备份位置是链接，未替换原件。")
            backups.mkdir(exist_ok=True)
            backup = Path(tempfile.mkdtemp(prefix=NAME + "-", dir=backups)) / NAME
            if installed_files(target) != old:
                raise ValueError("原文件刚刚发生变化，未覆盖。")
            target.rename(backup)
        try:
            if target.exists() or target.is_symlink():
                raise ValueError("安装位置刚刚发生变化，未覆盖。")
            staged.rename(target)
            if installed_files(target) != data:
                raise ValueError("安装后校验未通过，请检查技能目录。")
        except Exception:
            if old is not None and not target.exists() and not target.is_symlink():
                backup.rename(target)
            raise
    return ("已升级，原版保留在 skill-backups 下。" if old else "已安装对话收纳师，7 个文件校验通过。")


def reminder(frequency, day=None, at=None):
    """Build a local Codex heartbeat proposal. Scheduling is a separate host action."""
    if frequency == "off":
        if day is not None or at is not None:
            raise ValueError("选择先不开时无需星期和时间。")
        return {"summary": "先不开。未创建提醒，已有的提醒保持原样。"}
    if frequency not in ("daily", "weekly", "biweekly"):
        raise ValueError("请选择每天、每周或每两周。")
    if not at or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", at):
        raise ValueError("请提供本地时间，例如 18:00。")
    if frequency == "daily":
        if day is not None:
            raise ValueError("每天一次无需指定星期。")
        label, rule = "每天", "FREQ=DAILY;INTERVAL=1"
    else:
        if type(day) is not int or not 1 <= day <= 7:
            raise ValueError("请选星期几，1 是周一，7 是周日。")
        weekday = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")[day - 1]
        weeks = 1 if frequency == "weekly" else 2
        label = ("每周" if weeks == 1 else "每两周的周") + "一二三四五六日"[day - 1]
        rule = f"FREQ=WEEKLY;INTERVAL={weeks};BYDAY={weekday}"
    hour, minute = map(int, at.split(":"))
    return {
        "summary": f"{label} {at}（本地时间）",
        "message": MESSAGE,
        "fields": {"name": TITLE, "kind": "heartbeat", "destination": "thread",
                   "prompt": PROMPT, "status": "ACTIVE",
                   "rrule": f"{rule};BYHOUR={hour};BYMINUTE={minute};BYSECOND=0"},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    put = actions.add_parser("install", help="安装到本机 Codex 技能目录")
    put.add_argument("--upgrade", action="store_true", help="仅升级未修改过的原版并备份")
    plan = actions.add_parser("reminder", help="预览提醒，或生成本地自动化工具需要的参数")
    plan.add_argument("--frequency", choices=("daily", "weekly", "biweekly", "off"), required=True)
    plan.add_argument("--day", type=int, help="周一到周日分别用 1 到 7 表示")
    plan.add_argument("--at", help="本地时间 HH:MM")
    plan.add_argument("--json", action="store_true", help="供 Codex 调用自动化工具前读取")
    opts = parser.parse_args()
    try:
        if opts.action == "install":
            print(install(opts.upgrade))
            print(QUESTION)
            print("　·　".join(CHOICES))
            print("安装不会自动开启提醒或移动对话。")
        else:
            draft = reminder(opts.frequency, opts.day, opts.at)
            if opts.json:
                print(json.dumps(draft, ensure_ascii=False, indent=2))
            elif "fields" in draft:
                print("提醒预览 · 尚未预约")
                print(draft["summary"])
                print(draft["message"])
            else:
                print(draft["summary"])
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print("无法读写技能目录，请检查解压位置、空间和当前用户权限。", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

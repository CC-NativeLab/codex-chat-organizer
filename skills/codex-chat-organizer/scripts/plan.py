#!/usr/bin/env python3
"""从两份最小清单预演或核对聊天归类。仅使用标准库，不连接客户端。"""
import argparse
import json
import re
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    return (isinstance(value, str) and bool(value.strip())
            and all(unicodedata.category(c) not in {"Cc", "Cs"} for c in value))


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def identity(thread):
    source = thread.get("source")
    require(source in ("codex", "chatgpt"), "source 应为 codex 或 chatgpt")
    host = thread.get("hostId")
    require(label(host) if source == "codex" else host is None,
            "Codex 对话必须写 hostId，ChatGPT 对话请省略 hostId")
    return source, host, thread["id"]


def index(data, field, key):
    rows = data.get(field)
    require(isinstance(rows, list), f"{field} 必须是列表")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and label(row.get("id")), f"{field} 缺少有效 id")
        uid = key(row)
        require(uid not in result, f"{field} 中有重复标识，请先去重")
        result[uid] = row
    return result


def read_state(data):
    require(isinstance(data, dict) and type(data.get("version")) is int and data["version"] == 1, "需要 version 为 1 的清单")
    projects = index(data, "projects", lambda p: p["id"])
    threads = index(data, "threads", identity)
    for p in projects.values():
        require(label(p.get("label")), "项目需要 label")
        require(p.get("projectKind") in ("local", "remote", "chatgpt"), "项目类型无效")
        if p["projectKind"] == "local":
            require(p.get("hostId") == "local", "本地项目的 hostId 应为 local")
        elif p["projectKind"] == "remote":
            require(label(p.get("hostId")) and p["hostId"] != "local", "远程项目需要主机 ID")
        else:
            require(p.get("hostId") is None, "ChatGPT 项目请省略 hostId")
        aliases = p.get("aliases", [])
        require(isinstance(aliases, list) and all(label(a) for a in aliases), "别名需要非空字符串列表")
    for t in threads.values():
        require(label(t.get("title")), "请提供单行标题，去掉控制字符")
        for field in ("projectId", "sectionId"):
            require(field in t and (t[field] is None or label(t[field])),
                    f"必须记录 {field}，已知为空用 null")
        require(t["projectId"] is None or t["projectId"] in projects, "找不到原项目，请补全清单")
        require("targetProjectId" not in t or (label(t["targetProjectId"]) and
                t["targetProjectId"] in projects), "手动指定的目标项目不存在")
        require(type(t.get("locked", False)) is bool, "locked 只能是布尔值")
    return projects, threads


def alias_index(projects):
    # 英文名按词边界匹配，但允许中英文相邻，例如「更新PaperJet首页」。
    pairs = []
    for pid, project in projects.items():
        for alias in dict.fromkeys([project["label"], *project.get("aliases", [])]):
            key = norm(alias)
            if len(key) < 2:
                continue
            left = r"(?<![a-z0-9])" if re.match("[a-z0-9]", key[0]) else ""
            right = r"(?![a-z0-9])" if re.match("[a-z0-9]", key[-1]) else ""
            pairs.append((pid, alias, re.compile(left + re.escape(key) + right)))
    return pairs


def pin_day(data):
    if "pinDate" not in data:
        return None
    require(label(data.get("timezone")) and label(data["pinDate"]), "置顶需给出 pinDate 与 timezone")
    require(re.fullmatch(r"\d{4}-\d\d-\d\d", data["pinDate"]), "日期格式应为 YYYY-MM-DD")
    try:
        return date.fromisoformat(data["pinDate"]), ZoneInfo(data["timezone"])
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise ValueError("请检查日期、IANA 时区及系统时区数据") from exc


def active_on(thread, day):
    # 只接受已核实的本人发送记录。空列表表示查过，缺失字段表示未查清。
    if "userAt" not in thread:
        return None
    values = thread["userAt"]
    require(isinstance(values, list), "userAt 应为核实后的本人消息时间列表")
    local_dates = set()
    for value in values:
        require(label(value) and re.fullmatch(
            r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d(?:[.]\d{1,6})?)?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)", value
        ), "userAt 时间必须包含时分和时区偏移")
        stamp = datetime.fromisoformat(value.removesuffix("Z") + ("+00:00" if value.endswith("Z") else ""))
        local_dates.add(stamp.astimezone(day[1]).date())
    return day[0] in local_dates


def conflict(thread, project):
    cloud = project["projectKind"] == "chatgpt"
    if thread["source"] == "chatgpt":
        return None if cloud else "ChatGPT 对话不能直接加入本地或远程项目"
    if cloud:
        return "加入云项目需要单独核对授权和目录访问"
    if project["hostId"] != thread["hostId"]:
        return "任务与目标项目不在同一台主机"
    return None


def placement(thread):
    return {key: thread[key] for key in ("projectId", "sectionId")}


def plan(data):
    projects, threads = read_state(data)
    aliases, day = alias_index(projects), pin_day(data)
    rows = []
    for uid, t in threads.items():
        old = placement(t)
        new = old.copy()
        rec = dict(zip(("source", "hostId", "id"), uid))
        reasons, review = [], []
        rec.update(title=t["title"], before=old, after=new, reasons=reasons, review=review)
        rows.append(rec)
        active = active_on(t, day) if day else None
        if t.get("locked"):
            reasons.append("用户指定保留")
            continue
        title = norm(t["title"])
        hits = {}
        for pid, alias, pattern in aliases:
            if pattern.search(title):
                hits.setdefault(pid, alias)
        target = t.get("targetProjectId")
        explicit = target is not None
        if not explicit and len(hits) > 1:
            review.append("同时命中多个项目 " + "、".join(projects[k]["label"] for k in hits))
        elif not explicit and hits:
            target = next(iter(hits))
        if target is not None and target != old["projectId"]:
            warning = conflict(t, projects[target])
            if warning:
                review.append(warning)
            elif old["projectId"] is not None and not explicit:
                review.append("已有归属，核对是否应移动到「" + projects[target]["label"] + "」")
            else:
                new["projectId"] = target
                reasons.append("指定目的地" if explicit else "标题命中「" + hits[target] + "」")
        if day and old["sectionId"] != "pinned":
            if active is None:
                review.append("当天本人发言时间未核实")
            elif active and old["sectionId"] is not None:
                review.append("置顶可能替换当前分类，请确认")
            elif active:
                new["sectionId"] = "pinned"
                reasons.append("当天本人主动发言")
    return rows


def verify(rows, snapshot):
    """按来源、主机和 ID 对账，完全不靠标题。范围以整理前清单为准。"""
    _, actual = read_state(snapshot)
    differences = []
    for row in rows:
        uid = identity(row)
        found = actual.get(uid)
        if found is None or placement(found) != row["after"]:
            differences.append({"source": uid[0], "hostId": uid[1], "id": uid[2],
                                "expected": row["after"], "actual": placement(found) if found else None})
    return differences


def display(data, rows):
    labels = {p["id"]: p["label"] for p in data["projects"]}

    def describe(place):
        section = place["sectionId"]
        where = labels.get(place["projectId"], "未分项目")
        if section:
            where += " · " + ("置顶" if section == "pinned" else section)
        return where

    print("对话收纳师  /  只读预演")
    for row in rows:
        changed = row["before"] != row["after"]
        tag = "调整" if changed else ("复核" if row["review"] else "保留")
        print(f"\n[{tag}] {row['title']}")
        if changed:
            print("  " + describe(row["before"]) + " → " + describe(row["after"]))
        if row["reasons"]:
            print("  " + "，".join(row["reasons"]))
        for item in row["review"]:
            print("  待确认 · " + item)
    print("\n共 %d 条  /  建议移动 %d 条  /  新增置顶 %d 条  /  需核对 %d 条" % (
        len(rows), sum(r["before"]["projectId"] != r["after"]["projectId"] for r in rows),
        sum(r["before"]["sectionId"] != r["after"]["sectionId"] for r in rows),
        sum(bool(r["review"]) for r in rows)))


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("snapshot", help="整理前的最小 JSON 清单")
    cli.add_argument("--after", help="传入整理后的清单，核对项目与分类")
    cli.add_argument("--json", action="store_true", help="输出结构化结果")
    args = cli.parse_args()
    try:
        data = load(args.snapshot)
        rows = plan(data)
        if args.after:
            diff = verify(rows, load(args.after))
            if args.json:
                print(json.dumps({"differences": diff}, ensure_ascii=False, indent=2))
            else:
                print(f"已核对 {len(rows)} 条，对话位置有 {len(diff)} 处差异。")
                for item in diff:
                    print(json.dumps(item, ensure_ascii=False))
            return int(bool(diff))
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            display(data, rows)
        return 0
    except (ValueError, OSError, OverflowError) as exc:
        print(f"清单错误 · {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

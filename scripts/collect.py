#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
案例采集入口。把候选作品收集到 data/inbox.json，人工确认后再并入 works.json。

用法：
  python scripts/collect.py --source github     # 从 GitHub 代码里找 Pillowfort 作品链接
  python scripts/collect.py --source inbox      # 读取手工粘贴的候选（data/inbox.json）
  python scripts/collect.py --merge             # 把 inbox 里已确认的条目并入 works.json

各来源的可行性与限制（2026-12 实测）：
  github  —— 可用。gh 登录后 search/code 能搜到贴出 /pillowfort/title/<uuid> 的仓库，
             自动提取 UUID，去重后写入 inbox。标题需要人工在浏览器里打开确认。
  x       —— 半自动。需要浏览器登录态，用 Edge/Chrome 打开搜索页后人工导出链接；
             把帖子 URL 写进 inbox 即可，脚本会抓 og:image 作为封面。
  facebook—— 页面正文不在可读 DOM 里，只能拿到帖子链接，需人工补标题。
  dropday —— 站点公开可读，但作品多为外链，适合人工筛选。

设计原则：脚本只做「收集」与「去重」，不自动收录。
一条作品进入站点前必须有人看过：题名、作者、链接能否打开。
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKS = ROOT / "data" / "works.json"
INBOX = ROOT / "data" / "inbox.json"
UUID_RE = re.compile(r"pillowfort/title/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0"
PROXY = "http://127.0.0.1:7990"   # 本机可访问 Google 的端口；不通就置空


def load_inbox():
    if INBOX.exists():
        return json.loads(INBOX.read_text(encoding="utf-8"))
    return {"candidates": []}


def save_inbox(data):
    INBOX.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def known_ids():
    d = json.loads(WORKS.read_text(encoding="utf-8"))
    ids = {w["id"] for w in d["works"]}
    urls = {w["playUrl"] for w in d["works"]}
    return ids, urls


def collect_github():
    """从 GitHub 代码搜索里找贴出作品链接的仓库，提取 UUID。"""
    q = '"labs.google.com/pillowfort/title"'
    try:
        out = subprocess.run(
            ["gh", "api", "-X", "GET", "search/code", "-f", f"q={q}", "-f", "per_page=30"],
            capture_output=True, text=True, timeout=60,
        ).stdout
    except Exception as e:
        print("gh 调用失败：", e)
        return []
    try:
        items = json.loads(out).get("items", [])
    except json.JSONDecodeError:
        print("搜索无结果或触发限流")
        return []

    found = []
    for it in items:
        repo, path = it["repository"]["full_name"], it["path"]
        for br in ("main", "master"):
            url = f"https://raw.githubusercontent.com/{repo}/{br}/{path}"
            txt = subprocess.run(["curl", "-sL", "--max-time", "20", url],
                                 capture_output=True, text=True).stdout
            hits = UUID_RE.findall(txt)
            for h in hits:
                found.append({"uuid": h, "repo": repo, "path": path})
            if hits:
                break
    return found


def collect_inbox():
    data = load_inbox()
    pend = [c for c in data["candidates"] if not c.get("merged")]
    print(f"inbox 中有 {len(pend)} 条待确认候选")
    for c in pend:
        print(f"  - {c.get('title') or '(无标题)'}  {c.get('url','')}")
    return pend


def merge():
    """把 inbox 中标了 merged=true 的条目并入 works.json。"""
    data = load_inbox()
    works = json.loads(WORKS.read_text(encoding="utf-8"))
    have = {w["id"] for w in works["works"]}
    added = 0
    for c in data["candidates"]:
        if not c.get("merged") or c["id"] in have:
            continue
        works["works"].append({k: c[k] for k in (
            "id", "title", "author", "authorUrl", "group", "tool",
            "category", "desc", "likes", "playUrl", "tags", "image", "note", "verified") if k in c})
        have.add(c["id"])
        added += 1
    cnt = {"showcase": 0, "community": 0, "peer": 0}
    for w in works["works"]:
        cnt[w["group"]] = cnt.get(w["group"], 0) + 1
    works["meta"]["total"] = len(works["works"])
    works["meta"]["counts"] = cnt
    WORKS.write_text(json.dumps(works, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"并入 {added} 条，现有 {len(works['works'])} 条。记得重跑 scripts/build.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["github", "inbox"])
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()

    if a.merge:
        merge()
        return

    if a.source == "github":
        ids, urls = known_ids()
        found = collect_github()
        data = load_inbox()
        exist = {c["uuid"] for c in data["candidates"] if "uuid" in c}
        n = 0
        for f in found:
            if f["uuid"] in exist:
                continue
            play = f"https://labs.google.com/pillowfort/title/{f['uuid']}"
            if play in urls:
                continue
            data["candidates"].append({
                "uuid": f["uuid"], "playUrl": play, "foundIn": f"{f['repo']}:{f['path']}",
                "title": None, "note": "待确认标题与作者后填写",
            })
            exist.add(f["uuid"])
            n += 1
        save_inbox(data)
        print(f"新增 {n} 条候选，共 {len(data['candidates'])} 条，写入 data/inbox.json")
        print("下一步：在浏览器打开链接确认标题与作者，补全字段后把 merged 设为 true，再跑 --merge")

    elif a.source == "inbox":
        collect_inbox()


if __name__ == "__main__":
    sys.exit(main())

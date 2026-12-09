#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 data/works.json 生成：
  docs/data.js  -> 站点数据（内联，file:// 下不会被 CORS 拦）
  README.md     -> 中文清单
  README.en.md  -> 英文清单
单一数据源：只改 works.json，再重跑本脚本。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads(ROOT.joinpath("data", "works.json").read_text(encoding="utf-8"))
works = data["works"]
meta = data["meta"]
cnt = meta["counts"]

CAT = {
    "puzzle":  {"zh": "解谜",       "en": "Puzzle",  "color": "#4285F4"},
    "action":  {"zh": "动作",       "en": "Action",  "color": "#EA4335"},
    "shooter": {"zh": "射击",       "en": "Shooter", "color": "#EA4335"},
    "racing":  {"zh": "竞速",       "en": "Racing",  "color": "#FBBC05"},
    "explore": {"zh": "探索",       "en": "Explore", "color": "#34A853"},
    "sandbox": {"zh": "沙盒",       "en": "Sandbox", "color": "#FBBC05"},
    "sim":     {"zh": "模拟",       "en": "Sim",     "color": "#4285F4"},
    "world":   {"zh": "3D 世界",    "en": "3D World","color": "#34A853"},
    "other":   {"zh": "未分类",     "en": "Unclassified", "color": "#9AA0A6"},
}

js = "// 自动生成，勿手改。源数据：data/works.json\n"
js += "window.WORKS_META = " + json.dumps(
    {"updated": meta["updated"], "total": len(works), "counts": cnt}, ensure_ascii=False) + ";\n"
js += "window.WORKS = " + json.dumps(works, ensure_ascii=False, separators=(",", ":")) + ";\n"
js += "window.CATS = " + json.dumps(CAT, ensure_ascii=False) + ";\n"
ROOT.joinpath("docs", "data.js").write_text(js, encoding="utf-8")

showcase = [x for x in works if x["group"] == "showcase"]
community = [x for x in works if x["group"] == "community"]
peer = [x for x in works if x["group"] == "peer"]


def table(rows, lang):
    head = ("| 作品 | 作者 | 类型 | 一句话 |" if lang == "zh"
            else "| Work | Author | Type | What it is |")
    out = [head, "|---|---|---|---|"]
    for x in rows:
        t = x["title"][lang]
        d = x["desc"][lang]
        cat = CAT[x["category"]]["zh" if lang == "zh" else "en"]
        author = f"[{x['author']}]({x['authorUrl']})" if x["authorUrl"].startswith("http") else x["author"]
        out.append(f"| [{t}]({x['playUrl']}) | {author} | {cat} | {d} |")
    return "\n".join(out)


def part(lang):
    """返回某一语言的主体（不含 banner 与语言跳转）。"""
    zh = lang == "zh"
    L = {
        "count": (f"{len(showcase) + len(community)} 款作品，其中 {len(showcase)} 款来自官方展示，{len(community)} 款由玩家制作。另有 {len(peer)} 款其他工具的作品作为对照。" if zh
                  else f"{len(showcase) + len(community)} works: {len(showcase)} from the official showcase and {len(community)} made by players, plus {len(peer)} works from other tools for reference."),
        "link_note": ("作品名链接指向游戏本身；作者只发在原帖的，链接指向原帖。官方展示的作品在 Pillowfort 站内游玩。" if zh
                      else "Titles link to the game itself; where the author only shared it in a post, the link goes to that post. Official showcase works are played inside Pillowfort."),
        "h_what": "## 这是什么" if zh else "## What this is",
        "what": ("Pillowfort 是 Google Labs 在 2026 年 12 月推出的网页游戏创作画布。写一个想法、传一张草图，几分钟就能得到可玩的 2D 或 3D 游戏；"
                 "不满意就暂停，在画面上圈一处、写一句话，模型照着改。这里收集官方展示的作品，以及玩家自己做出来并公开分享的。" if zh
                 else "Pillowfort is a browser canvas for making games, released by Google Labs in December 2026. Describe an idea or upload a sketch and you get a playable 2D or 3D game in minutes; "
                      "when something feels off, pause it, circle the spot and say what to change. This page collects what Google showed off, and what players built and shared themselves."),
        "warn": ("⚠️ **开始之前**：Pillowfort 目前对美国、印度、日本、墨西哥、尼日利亚、巴基斯坦、菲律宾的 18 岁以上用户开放。" if zh
                 else "⚠️ **Before you start**: Pillowfort is open to users 18+ in the US, India, Japan, Mexico, Nigeria, Pakistan and the Philippines."),
        "h_show": f"## 一、官方展示（{len(showcase)}）" if zh else f"## 1. Official showcase ({len(showcase)})",
        "h_comm": f"## 二、玩家作品（{len(community)}）" if zh else f"## 2. Player-made works ({len(community)})",
        "comm_note": ("以下作品由玩家公开发布，作者名按原页面显示。" if zh
                      else "These games were published publicly by their makers; names are shown as the authors present them."),
        "h_peer": f"## 三、其他工具的作品（{len(peer)}）" if zh else f"## 3. Made with other tools ({len(peer)})",
        "peer_note": ("这些作品**不是用 Pillowfort 做的**，用的是另一个 AI 游戏工具。列在最后，只为对照同类工具目前能把游戏做到什么程度。" if zh
                      else "These were **not made with Pillowfort**; they use a different AI game tool. They sit at the end purely as a reference for how far a comparable tool can go today."),
        "h_rule": "## 收录标准" if zh else "## Inclusion rules",
        "rule": ("1. **作者公开发布、点开就能玩。**" + "\n"
                 "2. **官方展示的作品全部收录**，其余来自玩家的公开分享。" + "\n"
                 "3. **作者没有公开署名的，就写「未公开」。**" if zh
                 else "1. **Published by the author and playable when opened.**" + "\n"
                      "2. **Every official showcase piece**, plus games players shared themselves." + "\n"
                      "3. **Uncredited stays uncredited.**"),
        "h_sub": "## 投稿" if zh else "## Contributing",
        "sub": ("发现漏掉的作品，开 issue 带上原帖链接与作者即可。收录前会实际打开验证。" if zh
                else "Found something missing? Open an issue with the original post and author. Every link is opened before inclusion."),
        "foot": ("更新于 2026-12-08。作品版权归各作者所有。" if zh
                 else "Updated 2026-12-08. Each work stays with its author."),
    }
    s = []
    s.append(L["count"] + "\n")
    s.append(L["link_note"] + "\n")
    s.append(L["h_what"] + "\n\n" + L["what"] + "\n")
    s.append(L["warn"] + "\n")
    s.append(L["h_show"] + "\n\n" + table(showcase, lang) + "\n")
    s.append(L["h_comm"] + "\n\n" + L["comm_note"] + "\n\n" + table(community, lang) + "\n")
    s.append(L["h_peer"] + "\n\n" + L["peer_note"] + "\n\n" + table(peer, lang) + "\n")
    s.append(L["h_rule"] + "\n\n" + L["rule"] + "\n")
    s.append(L["h_sub"] + "\n\n" + L["sub"] + "\n")
    s.append("---\n\n" + L["foot"] + "\n")
    return "\n".join(s)


HEAD = f"""<div align="center">

<img src="docs/assets/banner.svg" alt="Pillowfort Arcade" width="820">

<h3>Games made with Google Pillowfort — official showcase and player-made<br>
用 Google Pillowfort 做出来的游戏：官方展示与玩家作品</h3>

[![Works](https://img.shields.io/badge/works-{len(showcase)+len(community)}-EA4335)](#) [![Official](https://img.shields.io/badge/official%20showcase-{len(showcase)}-4285F4)](#) [![Player-made](https://img.shields.io/badge/player--made-{len(community)}-34A853)](#) [![License: CC0-1.0](https://img.shields.io/badge/License-CC0_1.0-FBBC05)](LICENSE)

**[English](#english)** · **[简体中文](#zh-cn)**

网页版 / Web version：**https://midark.github.io/awesome-pillowfort/**

</div>

<a id="english"></a>

# Pillowfort Arcade
"""

MID = """

---

<a id="zh-cn"></a>

# Pillowfort Arcade · 中文
"""

readme = HEAD + "\n" + part("en") + MID + "\n" + part("zh")
ROOT.joinpath("README.md").write_text(readme, encoding="utf-8")

en_file = ROOT.joinpath("README.en.md")
if en_file.exists():
    en_file.unlink()

print(f"[build] data.js + README（英上中下）-> {len(works)} 条（官方 {len(showcase)} / 社区 {len(community)} / 对照 {len(peer)}）")

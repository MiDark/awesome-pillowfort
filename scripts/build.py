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


def build(lang):
    zh = lang == "zh"
    L = {
        "tag": ("用 Google Pillowfort 做出来的游戏：官方 showcase 全量 + X 上挖到的自制作品" if zh
                else "Games made with Google Pillowfort: the full official showcase plus self-made work found on X"),
        "lang": "[English](README.en.md)" if zh else "[简体中文](README.md)",
        "web": ("**网页版**：https://midark.github.io/awesome-pillowfort/ （也可直接打开 `docs/index.html`，中英切换内建）" if zh
                else "**Web version**: https://midark.github.io/awesome-pillowfort/ (or open `docs/index.html` locally; zh/en toggle built in)"),
        "count": (f"{len(showcase) + len(community)} 款 Pillowfort 作品（官方 {len(showcase)} · 社区 {len(community)}）"
                  f"，另有 {len(peer)} 款同类工具作品作对照。2026-12-08 整理。" if zh
                  else f"{len(showcase) + len(community)} Pillowfort works (official {len(showcase)} · community {len(community)}), "
                       f"plus {len(peer)} works from a comparable tool for reference. Compiled 2026-12-08."),
        "h_what": "## 这是什么" if zh else "## What this is",
        "what": ("Google Labs 在 2026-12-03 发布 Pillowfort，一个跑在浏览器里的游戏创作画布，靠 Gemini 4 驱动。"
                 "它没有第三方作品库，官方 showcase 只有 8 款，中文互联网上全是转载、没有一个能玩的索引。"
                 "这份清单把 8 款官方作品收全，再把 X 上真实存在、作者自己贴出来的作品挖出来，逐条标好作者与原帖。" if zh
                 else "Google Labs shipped Pillowfort on 2026-12-03: a browser canvas for making games, driven by Gemini 4. "
                      "There is no third-party gallery, the official showcase holds only eight works, and coverage elsewhere is reposted text with nothing playable behind it. "
                      "This list records all eight official pieces, then collects real self-made work that authors posted on X, each with its author and original post."),
        "warn": ("⚠️ **可用性前提**：Pillowfort 仅对美国、印度、日本、墨西哥、尼日利亚、巴基斯坦、菲律宾 18 岁以上用户开放，"
                 "中国大陆直连入口返回 HTTP 000。官方单款作品有 `/pillowfort/title/<id>` 形式的独立地址，但没有公布完整映射，"
                 "因此官方组链接指向 showcase 入口，需自行在站内查找。**所有作品我们都没有实机试玩**，玩法描述来自官方演示的媒体转述或作者自述。" if zh
                 else "⚠️ **Availability**: Pillowfort is open to users 18+ in the US, India, Japan, Mexico, Nigeria, Pakistan and the Philippines only. "
                      "The entry point returns HTTP 000 from mainland China. Individual games live at `/pillowfort/title/<id>`, but Google publishes no full mapping, "
                      "so official rows link to the showcase entry and you find the game there. **Nothing here has been play-tested by us**; descriptions come from press coverage of Google's demo or from the authors themselves."),
        "h_show": "## 一、官方 showcase（8）" if zh else "## 1. The official showcase (8)",
        "h_comm": "## 二、社区自制作品（8）" if zh else "## 2. Community work (8)",
        "comm_note": ("以下全部于 2026-12-08 在 X 搜索 `Pillowfort` 时抓取，作者名与 handle 按页面原文。"
                      "其中有 3 条未取到帖子固定链接，链接指向作者主页。" if zh
                      else "All captured on 2026-12-08 from an X search for `Pillowfort`; author names and handles are as displayed. "
                           "Three posts had no permalink captured, so those rows link to the author's profile."),
        "h_peer": "## 三、同类工具对照（12）" if zh else "## 3. Comparable tool, for reference (12)",
        "peer_note": ("这些**不是 Pillowfort 做的**，用的是 Claude Fable 5.2。放在最后只为对照「同类工具的天花板在哪」。"
                      "数据来自 awesome-fable-5.2 的公开清单快照。" if zh
                      else "These were **not made with Pillowfort**; they use Claude Fable 5.2. They sit at the end purely as a reference for where this class of tool tops out. "
                           "Sourced from a public snapshot of awesome-fable-5.2."),
        "h_rule": "## 收录标准" if zh else "## Inclusion rules",
        "rule": ("1. **必须是真的**：官方组只收 showcase 里存在的；社区组只收 X 上能点到的原帖。\n"
                 "2. **标明工具**：别家作品不写成 Pillowfort 的。\n"
                 "3. **缺口如实写**：官方没公布作者就写「未公开」，没抓到固定链接就说明指向主页。\n"
                 "4. **不排名**：点赞数是平台数据，不是我们的评分。" if zh
                 else "1. **It must be real.** Official rows exist in the showcase; community rows point to a live post on X.\n"
                      "2. **Name the tool.** Other tools' work is never credited to Pillowfort.\n"
                      "3. **Record the gaps.** Uncredited stays uncredited; a missing permalink is stated.\n"
                      "4. **No ranking.** Like counts are platform data, not our scores."),
        "h_sub": "## 投稿" if zh else "## Contributing",
        "sub": ("发现漏掉的作品，开 issue 带上原帖链接与作者即可。收前会实际打开验证。" if zh
                else "Found something missing? Open an issue with the original post and author. Every link is opened before inclusion."),
        "foot": ("整理于 2026-12-08。Pillowfort 事实来源：TechCrunch 及其更正、Google 官方口径的多家转述、X 实抓。"
                 "同类作品来源：[awesome-fable-5.2](https://github.com/fengyiqicoder/awesome-fable-5.2)。" if zh
                 else "Compiled 2026-12-08. Pillowfort facts from TechCrunch (including its correction), multiple relays of Google's announcement, and live capture from X. "
                      "Comparable works from [awesome-fable-5.2](https://github.com/fengyiqicoder/awesome-fable-5.2)."),
    }
    s = []
    s.append('<div align="center">\n')
    s.append('<img src="docs/assets/banner.svg" alt="Awesome Pillowfort" width="820">\n')
    s.append(f"### {L['tag']}\n")
    s.append(f"[![Pillowfort](https://img.shields.io/badge/Pillowfort-{len(showcase)+len(community)}-EA4335)](#) "
             f"[![Official](https://img.shields.io/badge/official%20showcase-{len(showcase)}-4285F4)](#) "
             f"[![Community](https://img.shields.io/badge/community-{len(community)}-34A853)](#) "
             f"[![License: CC0-1.0](https://img.shields.io/badge/License-CC0_1.0-FBBC05)](LICENSE)\n")
    s.append(L["lang"] + "\n")
    s.append(L["web"] + "\n\n</div>\n")
    s.append(L["count"] + "\n")
    s.append(L["h_what"] + "\n\n" + L["what"] + "\n")
    s.append(L["warn"] + "\n")
    s.append(L["h_show"] + "\n\n" + table(showcase, lang) + "\n")
    s.append(L["h_comm"] + "\n\n" + L["comm_note"] + "\n\n" + table(community, lang) + "\n")
    s.append(L["h_peer"] + "\n\n" + L["peer_note"] + "\n\n" + table(peer, lang) + "\n")
    s.append(L["h_rule"] + "\n\n" + L["rule"] + "\n")
    s.append(L["h_sub"] + "\n\n" + L["sub"] + "\n")
    s.append("---\n\n" + L["foot"] + "\n")
    return "\n".join(s)


ROOT.joinpath("README.md").write_text(build("zh"), encoding="utf-8")
ROOT.joinpath("README.en.md").write_text(build("en"), encoding="utf-8")
print(f"[build] data.js + 双语文档 -> {len(works)} 条（官方 {len(showcase)} / 社区 {len(community)} / 对照 {len(peer)}）")

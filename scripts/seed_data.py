#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 data/works.json（单一数据源）。只跑一次；之后以 JSON 为准。

分三组：
  showcase  — Google Labs 官方 showcase，8 款全量
  community — X 上公开的自制作品，2026-12-08 从用户的 Edge 会话实时抓取
  peer      — 同类工具代表作，仅作对照，页面底部折叠展示

取证口径：
- showcase：中国大陆直连不可达；玩法描述来自媒体对官方演示的转述，未实机验证。
  官方单款作品有 /pillowfort/title/<id> 形式的地址，但未公布完整映射，故链接指向 showcase 入口。
- community：逐条来自 X 搜索页实抓（query=Pillowfort，最新 + 热门）。作者名与 handle 按页面原文，
  帖子链接为 x.com 状态页。全部未实机试玩。
- peer：来自 awesome-fable-5.2 公开清单快照（data/source_fable5.2_20261208.json），
  链接为真实站点；含脱敏占位符的条目已剔除。
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PF_URL = "https://labs.google.com/pillowfort/"
PF = "Google Pillowfort"
PEER = "Claude Fable 5.2"

PF_NOTE_ZH = "官方 showcase 收录。玩法描述据媒体对官方演示的转述，未实机验证。"
PF_NOTE_EN = "In the official showcase. Description follows press coverage of Google's demo; not play-tested by us."
CM_NOTE_ZH = "X 上公开的自制作品，2026-12-08 抓取；未实机试玩，玩法以作者自述为准。"
CM_NOTE_EN = "Publicly posted on X, captured 2026-12-08. Not play-tested; gameplay as described by the author."


def w(id, zh, en, author, author_url, group, cat, dzh, den, url,
      likes="", tags=None, note_zh=PF_NOTE_ZH, note_en=PF_NOTE_EN):
    return {
        "id": id,
        "title": {"zh": zh, "en": en},
        "author": author,
        "authorUrl": author_url,
        "group": group,
        "tool": PF if group != "peer" else PEER,
        "category": cat,
        "desc": {"zh": dzh, "en": den},
        "likes": likes,
        "playUrl": url,
        "tags": tags or [],
        "note": {"zh": note_zh, "en": note_en},
        "verified": "2026-12-08",
    }


works = [
    # ================= 一、官方 showcase（8） =================
    w("prism-garden", "Prism Garden", "Prism Garden", "ustwo studios", "https://ustwo.com",
      "showcase", "world",
      "深色浮岛悬在半空，几束光线穿过岛上的装置。8 款里唯一纯靠光影与空间关系站住的作品。",
      "Dark floating islands with beams of light cutting through the installations. The one piece here that stands purely on light and space.",
      PF_URL, tags=["3D", "氛围"]),

    w("hoard", "Hoard", "Hoard", "ustwo studios", "https://ustwo.com",
      "showcase", "sim",
      "红色帷幕拉开，巨龙盘踞台面下方，骑士与障碍物散落同一张盘。把一群角色塞进一张桌子的密度型设计。",
      "A red curtain pulls back on a tabletop with a dragon coiled beneath and knights scattered across the deck. Density as a design choice.",
      PF_URL, tags=["台面", "物理"]),

    w("bloom", "Bloom", "Bloom", "plai", "https://pl.ai",
      "showcase", "puzzle",
      "像素解谜。角色在浮岛格子间移动、浇水，关卡直接写明规则：嫩芽朝角色面朝方向生长。",
      "Pixel puzzle across floating islands. The rule is stated outright: sprouts grow in the direction the character faces, so watering and facing become the puzzle.",
      PF_URL, tags=["像素", "规则可见"]),

    w("bedtime-bounce", "Bedtime Bounce", "Bedtime Bounce", "Google Labs", "https://labs.google",
      "showcase", "action",
      "Google Labs 自制的轻量跳跃原型，用来验证基础手感与镜头。",
      "A lightweight jump prototype from Google Labs, used to tune basic feel and camera.",
      PF_URL, tags=["轻量"]),

    w("great-mochi-escape", "The Great Mochi Escape", "The Great Mochi Escape", "Google Labs", "https://labs.google",
      "showcase", "explore",
      "Google Labs 自制的轻量逃脱原型，验证连续关卡与目标推进。",
      "A lightweight escape prototype from Google Labs, testing chained levels and goal progression.",
      PF_URL, tags=["轻量"]),

    w("last-light", "Last Light", "Last Light", "未公开 / Uncredited", PF_URL,
      "showcase", "other",
      "发布后补进策展。官方 About 页只列名称，无作者署名与玩法说明。",
      "Added to the curated showcase after launch. Only the title appears on the official About page; no author credit or description published.",
      PF_URL, tags=["策展"],
      note_zh="官方未公布作者与玩法，信息缺口如实标注。",
      note_en="No author or description published; the gap is recorded as-is."),

    w("knight-of-bounce", "Knight of Bounce", "Knight of Bounce", "未公开 / Uncredited", PF_URL,
      "showcase", "other",
      "发布后补进策展。官方 About 页只列名称，无作者署名与玩法说明。",
      "Added to the curated showcase after launch. Title only on the official About page; no author credit or description.",
      PF_URL, tags=["策展"],
      note_zh="官方未公布作者与玩法，信息缺口如实标注。",
      note_en="No author or description published; the gap is recorded as-is."),

    w("dimension-drift", "Dimension Drift", "Dimension Drift", "未公开 / Uncredited", PF_URL,
      "showcase", "other",
      "发布后补进策展。注意拼写是 Dimension Drift，与 Devpost 上 Meta 挑战赛的 Dimensional Drift 无关。",
      "Added to the curated showcase after launch. Note the spelling: Dimension Drift, unrelated to Dimensional Drift on Devpost.",
      PF_URL, tags=["策展"],
      note_zh="官方未公布作者与玩法；勿与 Dimensional Drift 混淆。",
      note_en="No author published; not to be confused with Dimensional Drift."),

    # ================= 二、社区自制作品（X 实抓，8） =================
    w("gravity-lift", "Gravity Lift 重力制御落ちものパズル", "Gravity Lift",
      "ぶるうす @liver_bruce", "https://x.com/liver_bruce",
      "community", "puzzle",
      "个人开发的「重力控制落物」解谜，第 2 个 AI 生成作品，附 YouTube 演示，作者自述仍在开发中。",
      "A gravity-controlled falling-block puzzle, the author's second AI-made game, with a YouTube demo and a note that it is still in development.",
      "https://x.com/liver_bruce/status/2130204366321996021", tags=["解谜", "日文"],
      note_zh=CM_NOTE_ZH, note_en=CM_NOTE_EN),

    w("brave-solar", "ブレイブソーラ～反逆のエトロイド達", "Brave Solar",
      "シグ子 @sigukoHobbyCh", "https://x.com/sigukoHobbyCh",
      "community", "action",
      "AI 生成游戏第 2 作，免费可玩。洛克人式横版动作：被洗脑的十二支战士「エトロイド」与主角对抗，击败后获取武器。",
      "The author's second AI-made game, free to play. A Mega Man-style side-scroller: twelve brainwashed zodiac warriors, each dropping a weapon when beaten.",
      "https://x.com/sigukoHobbyCh/status/2130177653441544483", tags=["横版", "日文"],
      note_zh=CM_NOTE_ZH, note_en=CM_NOTE_EN),

    w("escalator-sim", "駅エスカレーターシミュレーター 3D", "Station Escalator Simulator 3D",
      "ついはじめ @hajimetwi3", "https://x.com/hajimetwi3",
      "community", "sim",
      "车站扶梯 3D 模拟，可对比「单侧行走」与「两侧站立」两种通行规则。作者说明素材部分由 ChatGPT 生成。",
      "A 3D station escalator sim that lets you compare walking on one side against standing on both. The author notes some assets came from ChatGPT.",
      "https://x.com/hajimetwi3", tags=["模拟", "日文"],
      note_zh=CM_NOTE_ZH + " 未捕获该帖固定链接，链接指向作者主页。",
      note_en=CM_NOTE_EN + " No permalink captured for this post; link goes to the author's profile."),

    w("shuten-meikyu", "終点迷宮ノ夜", "Night of the Terminal Labyrinth",
      "チバトロナス・プライム @G0ddamn", "https://x.com/G0ddamn",
      "community", "other",
      "作者用纯对话做出来的作品，感叹「光靠对话能做到这个程度挺好玩」。具体玩法官方页未公开，未实机验证。",
      "Built entirely through conversation; the author's takeaway was that this much is achievable from dialogue alone. Gameplay not described publicly.",
      "https://x.com/G0ddamn/status/2130111205515968677", tags=["日文"],
      note_zh=CM_NOTE_ZH, note_en=CM_NOTE_EN),

    w("buggeddev-demo", "The Bugged Dev 的一句话 Demo", "The Bugged Dev one-prompt demo",
      "The Bugged Dev @thebuggeddev", "https://x.com/thebuggeddev",
      "community", "other",
      "「用几个简单提示词做出来的」，附 28 秒录屏。热门搜索结果里互动最高的一条自制内容（41 赞）。",
      "Made, in the author's words, with a couple of simple prompts; posted with a 28-second screen recording. The most-engaged self-made post in the trending results (41 likes).",
      "https://x.com/thebuggeddev/status/2128851523438567574", likes="41", tags=["录屏"],
      note_zh=CM_NOTE_ZH, note_en=CM_NOTE_EN),

    w("siyue-one-prompt", "四月的一句话直出作品", "Siyue's one-prompt build",
      "四月 siyue @GuangzhouY81070", "https://x.com/GuangzhouY81070",
      "community", "other",
      "中文创作者。「一句话直出，单论美术和动画效果已经很顶了，背景音乐也很搭」，帖子附作品地址。",
      "A Chinese creator's verdict: one prompt straight out, and the art and animation already hold up, with fitting background music. The post links the build.",
      "https://x.com/GuangzhouY81070", tags=["中文"],
      note_zh=CM_NOTE_ZH + " 未捕获该帖固定链接，链接指向作者主页。",
      note_en=CM_NOTE_EN + " No permalink captured; link goes to the author's profile."),

    w("blitast-remix", "Remix 二创：Kemonocept 原作的改编版", "Remix of a Kemonocept game",
      "BLITAST STUDIO @blitast_studio", "https://x.com/blitast_studio",
      "community", "other",
      "第一次试 Remix 功能，基于 @Kemonocept 的原作改出自己版本，并说明出于对原作者的尊重先取得同意。",
      "First try at Remix: adapted @Kemonocept's original into their own version, and noted they asked the original author first out of respect.",
      "https://x.com/blitast_studio/status/2129522032757047450", tags=["remix", "日文"],
      note_zh=CM_NOTE_ZH, note_en=CM_NOTE_EN),

    w("tenchu-casual", "適当に作ったゲーム", "A casually made game",
      "ふぐ @tenchu0314", "https://x.com/tenchu0314",
      "community", "other",
      "「在 Pillowfort 里随便做了个游戏」。作者点出它相比其他 AI agent 的优势：版本管理、发布管理、发布场所都齐了。",
      "The author made a game casually, then singled out what Pillowfort has that other AI agents do not: version control, publishing controls and a place to publish.",
      "https://x.com/tenchu0314", tags=["日文"],
      note_zh=CM_NOTE_ZH + " 未捕获该帖固定链接，链接指向作者主页。",
      note_en=CM_NOTE_EN + " No permalink captured; link goes to the author's profile."),

    # ================= 三、同类工具（对照，12） =================
    w("starry-nightrider", "Starry Nightrider 星夜骑行", "Starry Nightrider", "@ebbyamir", "https://x.com/ebbyamir",
      "peer", "explore",
      "跟着梵高骑行穿过他的《星月夜》。",
      "Ride with Van Gogh through his own Starry Night.",
      "https://starrynightrider.com", likes="17.9k", tags=["3D", "艺术"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("uno-com-escada", "Uno com Escada 车顶绑梯子", "Uno com Escada", "@ViktorKav", "https://x.com/ViktorKav",
      "peer", "racing",
      "96 款车顶绑梯子的菲亚特 Uno 跑赛道。一个 603 KB 的 HTML，没用引擎、3D 库和贴图，车、树林、天空与发动机声全由代码生成。",
      "96 Fiat Unos with ladders on the roof, racing a track. One 603 KB HTML file: no engine, no 3D library, no textures.",
      "https://viktorkav.com.br/apoio/uno-com-escada/fable/", likes="9.2k", tags=["单文件"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("oil-paint", "Oil Paint 手绘油画风", "Oil Paint", "@BlendiByl", "https://x.com/BlendiByl",
      "peer", "sandbox",
      "不到一小时做成；每帧约 150 万笔笔触，浏览器里跑到 200 帧。开源。",
      "Built in under an hour; about 1.5 million brush strokes per frame at 200 fps. Open source.",
      "https://patch.gg/blendi/oil-paint", likes="8.0k", tags=["渲染", "开源"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("orrow", "Orrow 一千六百个 Agent 建的世界", "Orrow", "@jsnnsa", "https://x.com/jsnnsa",
      "peer", "world",
      "一周里 1600 多个 Agent 一起建的超大开放世界，素材全用代码生成，几百个地点各有故事。",
      "Over 1,600 agents built this open world in a week, every asset code-generated.",
      "https://www.spawn.co/@j/orrow", likes="7.1k", tags=["Agent", "开放世界"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("emberwick", "Emberwick 像素银河恶魔城", "Emberwick", "@xikhar", "https://x.com/xikhar",
      "peer", "action",
      "像素风银河恶魔城 Demo。",
      "Pixel-art metroidvania demo.",
      "https://xikhar.github.io/emberwick-demo/", likes="6.3k", tags=["像素"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("portals-endless-worlds", "Portals 无尽传送门世界", "Portals: Endless Worlds", "@emollick", "https://x.com/emollick",
      "peer", "explore",
      "450 多个纯代码 3D 世界由传送门相连，由 25,000 个智能体建造。",
      "450+ code-only 3D worlds linked by portals, built by 25,000 agents.",
      "https://portals-endless-worlds.netlify.app/", likes="2.0k", tags=["Agent", "3D"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("mirror-earth", "Mirror Earth 镜像地球", "Mirror Earth", "@mattshumer_", "https://x.com/mattshumer_",
      "peer", "sandbox",
      "整个地球都是可破坏的游戏世界，天气与真实地球同步。",
      "The whole Earth as a destructible world, with weather synced to the real planet.",
      "https://www.spawn.co/@mattshumer/earth?room=local", likes="2.4k", tags=["地球"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("papertrails", "Papertrails 立体书世界", "Papertrails", "@xikhar", "https://x.com/xikhar",
      "peer", "world",
      "走到哪立到哪的立体书世界。",
      "A pop-up book world that assembles itself wherever you walk.",
      "https://xikhar.github.io/papertrails/", likes="2.4k", tags=["立体书"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("wu-suo-shan-men", "雾锁山门 3D 动作", "Mistbound Gate", "@op7418", "https://x.com/op7418",
      "peer", "action",
      "一个下午、45 亿 token：模型、场景、动作与优化全塞进一个 30 MB 的 HTML 文件。",
      "One afternoon and 4.5 billion tokens packed into a 30 MB HTML file.",
      "https://op7418.github.io/guizang-game-skill/", likes="1.2k", tags=["3D", "单文件"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("rome-ad320", "Rome, AD 320 古罗马", "Rome, AD 320", "@petergostev", "https://x.com/petergostev",
      "peer", "world",
      "公元 320 年的古罗马城。",
      "The city of Rome in AD 320.",
      "https://fable-rome.surge.sh/", likes="974", tags=["历史"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("walking-block", "Walking Block 会走路的公寓楼", "Walking Block", "@LexnLin", "https://x.com/LexnLin",
      "peer", "world",
      "一栋会走路的苏联公寓楼。",
      "A Soviet apartment block that walks.",
      "https://github.com/Leonxlnx/walking-block", likes="420", tags=["荒诞"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),

    w("taoist-vibe", "紫曜宫 Chill Taoist Vibe", "Taoist Vibe", "@qiqileyuan", "https://x.com/qiqileyuan",
      "peer", "world",
      "道教风格的小山场景，中文创作者作品。",
      "A small Taoist hill scene by a Chinese creator.",
      "http://taoistvibe.com", likes="252", tags=["东方"],
      note_zh="同类工具作品，来自公开清单快照，未实机验证。", note_en="From a comparable tool; sourced from a public list snapshot, not play-tested."),
]

out = {
    "meta": {
        "updated": "2026-12-08",
        "total": len(works),
        "counts": {
            "showcase": len([x for x in works if x["group"] == "showcase"]),
            "community": len([x for x in works if x["group"] == "community"]),
            "peer": len([x for x in works if x["group"] == "peer"]),
        },
    },
    "works": works,
}

ROOT.joinpath("data", "works.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

from collections import Counter
print(f"[seed] works.json -> {len(works)} 条")
print("  group:", Counter(x["group"] for x in works))
print("  cat:  ", Counter(x["category"] for x in works))

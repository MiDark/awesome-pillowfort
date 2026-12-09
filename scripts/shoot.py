#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pillowfort 游戏画面截图器。

为什么需要它：
  labs.google.com/pillowfort/title/<uuid> 必须登录才能打开，而浏览器的 tab 截图
  只能看、不能落盘。这里用 playwright 启动一个带代理和持久化 profile 的 Chromium，
  登录一次后即可反复自动截图。

用法：
  python scripts/shoot.py --login                 首次：弹出窗口，手动登录 Google
  python scripts/shoot.py --status                检查登录态是否还在
  python scripts/shoot.py <uuid> [<uuid> ...]     逐个打开、等游戏渲染、截图
  python scripts/shoot.py --from-inbox            处理 data/inbox.json 里所有缺图条目
  python scripts/shoot.py <uuid> --slug my-game   指定输出文件名

产物：
  docs/assets/shots/<slug>.jpg   640x400，可直接进 works.json 的 image 字段
  data/shots.log                 每次运行的结果记录

设计要点：
  - profile 放 ~/.pillowfort-profile，不进仓库
  - 代理走 127.0.0.1:7990（本机访问 Google 的端口），可用 --proxy 覆盖
  - 等待策略：等到 canvas 出现，再等画面静止（连续两次截图差异小于阈值），
    避免截到加载中的黑屏
  - headless 默认开启；--headful 可观察过程
"""
import argparse
import hashlib
import subprocess
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "assets" / "shots"
PROFILE = Path.home() / ".pillowfort-profile-chrome"
LOG = ROOT / "data" / "shots.log"
GAME_URL = "https://labs.google.com/pillowfort/title/{uuid}"
HOME_URL = "https://labs.google.com/pillowfort/"

PROXY = "http://127.0.0.1:7990"
VIEWPORT = {"width": 1280, "height": 800}
OUT_SIZE = (640, 400)


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def running_instances():
    """检测是否已有进程占用本 profile，避免同时拉起多个浏览器实例。"""
    try:
        r = subprocess.run(["pgrep", "-f", PROFILE.name], capture_output=True, text=True)
        return [x for x in r.stdout.split() if x]
    except Exception:
        return []


def wait_idle(timeout=30):
    """有实例在跑就等它退出，避免并发创建。"""
    t0 = time.time()
    while running_instances():
        if time.time() - t0 > timeout:
            return False
        time.sleep(2)
    return True


def launch(p, headless, proxy=PROXY):
    """用系统 Chrome 内核，免去下载 playwright 自带浏览器。"""
    PROFILE.mkdir(parents=True, exist_ok=True)
    kw = dict(
        user_data_dir=str(PROFILE),
        headless=headless,
        proxy={"server": proxy, "bypass": "localhost,127.0.0.1"},
        viewport=VIEWPORT,
        device_scale_factor=2,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-features=ChromeWhatsNewUI",
        ],
    )
    if os.path.exists(CHROME):
        kw["executable_path"] = CHROME
    else:
        kw["channel"] = "chrome"
    return p.chromium.launch_persistent_context(**kw)


def is_logged_in(page):
    page.goto(HOME_URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(2500)
    url = page.url
    if "accounts.google.com" in url:
        return False
    if page.locator("text=Leave waitlist").count() > 0:
        return "waitlist"
    return True


def wait_stable(page, timeout=45, interval=1.2):
    """等到画面稳定：连续两帧差异足够小，说明渲染完成不再变化。"""
    last = None
    t0 = time.time()
    while time.time() - t0 < timeout:
        shot = page.screenshot(type="jpeg", quality=40)
        h = hashlib.md5(shot).hexdigest()
        if last == h:
            return True
        last = h
        page.wait_for_timeout(int(interval * 1000))
    return False


def dismiss_cookies(page):
    """用 JS 点掉同意横幅，比 locator 稳（横幅常被遮挡层包着）。"""
    try:
        hit = page.evaluate("""() => {
          const want = /^(Agree|I agree|同意|No thanks|Reject all|拒绝)$/i;
          const els = [...document.querySelectorAll('button, div[role=button]')];
          const b = els.find(x => want.test((x.textContent || '').trim()));
          if (b) { b.click(); return (b.textContent || '').trim(); }
          return null;
        }""")
        if hit:
            page.wait_for_timeout(600)
            log(f"   关掉横幅：{hit}")
            return True
    except Exception:
        pass
    return False


def game_frame(page, timeout=20):
    """游戏跑在 labs-playground 的 iframe 里，返回那个 frame。"""
    t0 = time.time()
    while time.time() - t0 < timeout:
        for f in page.frames:
            if "labs-playground" in f.url or "appspot.com" in f.url:
                return f
        page.wait_for_timeout(800)
    return None


def enter_game(page):
    """在游戏 frame 里点「Play game」。按钮文案是 play_arrowPlay，只能靠 aria-label。"""
    f = game_frame(page)
    if not f:
        return None
    for sel in ['[aria-label="Play game"]', '[aria-label="玩游戏"]',
                'button:has-text("Play")', 'button:has-text("游玩")']:
        try:
            b = f.locator(sel)
            if b.count():
                b.first.click(timeout=5000)
                return f"frame:{sel}"
        except Exception:
            pass
    return None


def game_box(page):
    """返回游戏 iframe 在视口里的位置，用来裁掉 Pillowfort 的外框。"""
    best = None
    for el in page.query_selector_all("iframe"):
        try:
            b = el.bounding_box()
        except Exception:
            continue
        if not b or b["width"] < 320 or b["height"] < 200:
            continue
        area = b["width"] * b["height"]
        if best is None or area > best[0]:
            best = (area, b)
    return best[1] if best else None


def topbar_bottom(page):
    """Pillowfort 外壳顶栏（返回键、改编、头像）的底部位置，用来一并裁掉。"""
    try:
        y = page.evaluate("""() => {
          const btn = [...document.querySelectorAll('button')]
            .find(b => /改编|Remix/i.test(b.textContent || ''));
          if (!btn) return null;
          let el = btn;
          for (let i = 0; i < 8; i++) {
            el = el.parentElement;
            if (!el) break;
            const r = el.getBoundingClientRect();
            if (r.width > innerWidth * 0.85 && r.height < 160) return Math.round(r.bottom);
          }
          return null;
        }""")
        return y
    except Exception:
        return None


def shoot(page):
    """优先只截游戏画面；拿不到 iframe 就退回整页。"""
    b = game_box(page)
    if b:
        y0 = max(0, b["y"])
        h = b["height"]
        # Pillowfort 的外框顶栏由 iframe 内部绘制，DOM 取不到，按比例裁掉
        cut = int(h * 0.065)
        y0 += cut
        h -= cut
        clip = {"x": max(0, b["x"]), "y": y0, "width": b["width"], "height": h}
        return page.screenshot(clip=clip, type="jpeg", quality=90), True
    return page.screenshot(type="jpeg", quality=90), False


def luma_dark(page):
    """粗判画面是否几乎全黑。"""
    shot = page.screenshot(type="jpeg", quality=30)
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(shot)).convert("L")
        im = im.resize((80, 50))
        px = list(im.getdata())
        return sum(1 for v in px if v < 14) / len(px)
    except Exception:
        return 0.0


def save_shot(src_bytes, out):
    out.write_bytes(src_bytes)
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(src_bytes)).convert("RGB")
        w, h = im.size
        t = OUT_SIZE[0] / OUT_SIZE[1]
        if w / h > t:
            nw = int(h * t); im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
        else:
            nh = int(w / t); im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
        im.resize(OUT_SIZE, Image.LANCZOS).save(out, quality=86, optimize=True)
    except Exception as e:
        log(f"   ⚠ 压缩失败 {e}")
    return out.stat().st_size // 1024 if out.exists() else 0


def capture(page, uuid, slug=None, wait=3):
    slug = slug or uuid[:8]
    out = SHOTS / f"{slug}.jpg"
    page.goto(GAME_URL.format(uuid=uuid), wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(3500)
    dismiss_cookies(page)

    # 第一张：启动页（标题 + Play 按钮），作为回退
    page.wait_for_timeout(1500)
    cover, cover_clipped = shoot(page)

    # 点 Play 进游戏
    played = False
    got = enter_game(page)
    if got:
        played = True
        log(f"   进入游戏：{got}")
    else:
        log("   ⚠ 没找到进入游戏的按钮，保留启动页")

    if played:
        page.wait_for_timeout(wait * 1000)
        try:
            page.wait_for_selector("canvas", timeout=15000)
        except Exception:
            pass
        wait_stable(page, timeout=18)
        game, game_clipped = shoot(page)
        game_dark = luma_dark(page)
        # 游戏画面全黑或与启动页一致 → 回退到启动页
        if game_dark > 0.9:
            log("   ⚠ 游戏画面偏黑，回退到启动页")
            use = cover
        else:
            use = game
    else:
        use = cover

    kb = save_shot(use, out)
    rel = "shots/" + out.name
    tag = "游戏画面" if played and use is not cover else "启动页"
    clipped = game_clipped if (played and use is not cover) else cover_clipped
    if not clipped:
        tag += "（整页，未找到游戏区域）"
    log(f"   {tag} · {kb}KB · {rel}")
    return rel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("uuids", nargs="*")
    ap.add_argument("--login", action="store_true", help="打开窗口手动登录")
    ap.add_argument("--status", action="store_true", help="检查登录态")
    ap.add_argument("--from-inbox", action="store_true", help="处理 inbox 缺图条目")
    ap.add_argument("--refresh", action="store_true", help="重截 works.json 里所有游戏类作品（保留原文件名）")
    ap.add_argument("--slug", help="输出文件名（单条时用）")
    ap.add_argument("--wait", type=int, default=3, help="进入游戏后额外等待秒数")
    ap.add_argument("--headful", action="store_true")
    ap.add_argument("--proxy", default=PROXY)
    a = ap.parse_args()
    proxy = a.proxy

    targets = list(a.uuids)
    slug_map = {}
    if a.refresh:
        import re as _re
        d = json.loads((ROOT / "data" / "works.json").read_text(encoding="utf-8"))
        MEDIA = {"prism-garden", "hoard", "bloom", "bedtime-bounce", "great-mochi-escape"}
        for w in d["works"]:
            if w.get("kind") != "play" or w["id"] in MEDIA:
                continue
            m = _re.search(r"/(?:title|game)/([0-9a-f-]{36})", w["playUrl"])
            if not m:
                continue
            f = SHOTS / (w["id"] + ".jpg")
            # 15 分钟内刚截过的跳过，便于分批续跑
            if f.exists() and (time.time() - f.stat().st_mtime) < 900:
                continue
            targets.append(m.group(1))
            slug_map[m.group(1)] = w["id"]
        print(f"待重截 {len(targets)} 个")
    if a.from_inbox:
        inbox = json.loads((ROOT / "data" / "inbox.json").read_text(encoding="utf-8"))
        targets += [c["uuid"] for c in inbox["candidates"] if not c.get("image")]

    from playwright.sync_api import sync_playwright

    if not wait_idle():
        print("已有浏览器实例占用 profile，请先关掉那个窗口再重试。")
        return 1

    with sync_playwright() as p:
        if a.login:
            ctx = launch(p, headless=False, proxy=proxy)
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(HOME_URL, wait_until="domcontentloaded", timeout=60000)
            print("\n浏览器窗口已打开。请在窗口里登录 Google 账号。")
            print("窗口会一直保留，最长 8 分钟；登录成功后 cookie 会自动存到 profile，下次不必再登。")
            deadline = time.time() + 480
            while time.time() < deadline:
                if "accounts.google.com" not in page.url:
                    break
                page.wait_for_timeout(2000)
            st = is_logged_in(page)
            print("登录态：", {True: "可用", False: "未登录", "waitlist": "账号在等待名单里"}.get(st, st))
            try:
                n = len(ctx.cookies())
                print(f"已保存 {n} 条 cookie 到 {PROFILE}")
            except Exception:
                pass
            if st is True and targets:
                print(f"\n开始截图 {len(targets)} 个作品…")
                for i, u in enumerate(targets, 1):
                    log(f"[{i}/{len(targets)}] {u}")
                    try:
                        capture(page, u, a.slug if len(targets) == 1 else None, a.wait)
                    except Exception as e:
                        log(f"   ✗ 失败 {e}")
            ctx.close()
            return

        ctx = launch(p, headless=not a.headful, proxy=proxy)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        if a.status:
            print("登录态：", is_logged_in(page))
            ctx.close()
            return

        if not targets:
            print("没有指定 uuid。用 --login 先登录，或传 uuid / --from-inbox")
            ctx.close()
            return

        st = is_logged_in(page)
        if st is not True:
            print("登录态不可用：", st, "先用 --login 登录一次")
            ctx.close()
            return

        results = []
        for i, u in enumerate(targets, 1):
            log(f"[{i}/{len(targets)}] {u}")
            try:
                slug = slug_map.get(u) or (a.slug if len(targets) == 1 else None)
                rel = capture(page, u, slug, a.wait)
                results.append({"uuid": u, "image": rel})
            except Exception as e:
                log(f"   ✗ 失败 {e}")
        ctx.close()

        if results:
            print("\n写入 works.json 的 image 字段：")
            for r in results:
                print(f'  {r["uuid"]}  ->  {r["image"]}')


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成站点静态资源：WebP 版本图片、尺寸清单、社交封面、favicon.ico、RSS。

用法：python3 tools/build_assets.py
产物：
  */photo/*.webp        —— 每张配图的 WebP 版本（不动原图）
  photo-sizes.json      —— 图片尺寸清单，供渲染器写 width/height
  og-cover.png          —— 1200×630 社交预览图
  favicon.ico           —— 传统图标（32/48/64 多尺寸）
  feed.xml              —— RSS 订阅
  index.html            —— 首页推荐图 meta（根目录存在 Recommended.* 时写入）
"""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://mcrc.de5.net/"
SITE = "MCRC脉创气象研究基地"

SECTIONS = [
    ("article", "文章"),
    ("wiki", "知识库"),
    ("research", "研究文档"),
    ("last-year-climate", "历年气候"),
    ("lasttyphoon", "历年台风"),
    ("ElNino", "厄尔尼诺"),
    ("LaNina", "拉尼娜"),
    ("announcement", "公告"),
]

IMAGE_EXT = {".jpg", ".jpeg", ".png"}


# ---------------------------------------------------------------- WebP + 尺寸
def build_webp():
    manifest = {}
    converted = 0
    for f in sorted(ROOT.glob("*/photo/*")):
        if f.suffix.lower() not in IMAGE_EXT:
            continue
        rel = f.relative_to(ROOT).as_posix()
        try:
            with Image.open(f) as im:
                im.load()
                w, h = im.size
                manifest[rel] = [w, h]
                out = f.with_suffix(".webp")
                if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
                    continue
                fmt = "RGB" if im.mode in ("RGB", "L") else "RGBA"
                im.convert(fmt).save(out, "WEBP", quality=82, method=6)
                converted += 1
        except Exception as e:
            print(f"[跳过] {rel}: {e}")
    (ROOT / "photo-sizes.json").write_text(
        json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(f"[完成] WebP 新生成 {converted} 张，尺寸清单 {len(manifest)} 条")


# ---------------------------------------------------------------- 社交封面
def build_cover():
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#0e4f9c")
    d = ImageDraw.Draw(img)
    # 背景渐变
    for y in range(H):
        t = y / H
        r = int(14 + (22 - 14) * t)
        g = int(79 + (103 - 79) * t)
        b = int(156 + (196 - 156) * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # 右侧淡色圆形装饰
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([860, -160, 1360, 340], fill=(255, 255, 255, 18))
    od.ellipse([980, 420, 1300, 740], fill=(255, 255, 255, 14))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(img)

    font_cn = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
    font_cn_reg = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    f_title = ImageFont.truetype(font_cn, 74)
    f_sub = ImageFont.truetype(font_cn_reg, 34)
    f_domain = ImageFont.truetype(font_cn_reg, 26)
    f_en = ImageFont.truetype(font_cn_reg, 22)

    # logo
    logo_path = ROOT / "mcrc.png"
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGBA")
        logo.thumbnail((132, 132))
        card = Image.new("RGBA", (logo.width + 36, logo.height + 36), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=16, fill=(255, 255, 255, 255))
        card.paste(logo, (18, 18), logo)
        img.paste(card, (86, 92), card)

    d.text((86, 268), "MCRC · 脉创气象研究基地", font=f_title, fill=(255, 255, 255))
    d.text((90, 372), "气象科普与档案资料库", font=f_sub, fill=(214, 231, 250))
    d.text((90, 424), "Myriadic Meteorology Research Base", font=f_en, fill=(176, 205, 240))
    d.line([(90, 500), (1110, 500)], fill=(255, 255, 255, 60), width=2)
    d.text((90, 522), "mcrc.de5.net", font=f_domain, fill=(198, 220, 245))
    img.save(ROOT / "og-cover.png", "PNG", optimize=True)
    print("[完成] og-cover.png 1200×630")


# ---------------------------------------------------------------- favicon.ico
def build_favicon():
    src = ROOT / "mcrc.png"
    if not src.exists():
        print("[跳过] 没有 mcrc.png")
        return
    im = Image.open(src).convert("RGBA")
    side = max(im.size)
    canvas = Image.new("RGBA", (side, side), (255, 255, 255, 0))
    canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
    canvas.save(ROOT / "favicon.ico", sizes=[(32, 32), (48, 48), (64, 64)])
    print("[完成] favicon.ico")


# ---------------------------------------------------------------- RSS
LINE_RE = re.compile(r'\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')
DATE_RE = re.compile(r"(20\d{2})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日")


def parse_list(path: Path):
    items = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        m = LINE_RE.match(raw.strip())
        if not m:
            continue
        q = re.search(r"([^/]+)\.html$", m.group(2))
        if q:
            items.append((m.group(1), q.group(1)))
    return items


def rfc822(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")


def build_feed():
    entries = []
    for section, label in SECTIONS:
        d = ROOT / section
        for title, pid in parse_list(d / "list.txt"):
            txt = d / "txt" / f"{pid}.txt"
            if not txt.exists():
                continue
            raw = txt.read_text(encoding="utf-8-sig")
            m = DATE_RE.search(raw[:2000])
            dt = None
            if m:
                y, mo, dd = (int(x) for x in m.groups())
                try:
                    # 正文里写的是北京时间日期，取当天 09:00（UTC+8）= 01:00 UTC
                    dt = datetime(y, mo, dd, 1, 0, tzinfo=timezone.utc)
                except ValueError:
                    dt = None
            if dt is None:
                # 正文没写日期时，按栏目内 list.txt 的顺序倒推（越靠前越新）
                pos = len(entries)
                dt = datetime(2026, 12, 27, 1, 0, tzinfo=timezone.utc) - timedelta(days=pos)
            desc = re.sub(r"^//.*?//\s*", "", raw, flags=re.S)
            desc = re.sub(r"\((.+?),(#[0-9a-fA-F]{6})\)", r"\1", desc)
            desc = re.sub(r"\[\[([^\]]+)\]\]\([^)]*\)", r"\1", desc)
            desc = re.sub(r"\((?:[^()]+?),(?:https?://|/)[^()\s]*\)", "", desc)
            desc = re.sub(r"^“.*?”$", "", desc, flags=re.M)
            desc = re.sub(r"^===+.*?===+$", "", desc, flags=re.M)
            desc = re.sub(r"\s+", " ", desc).strip()[:180]
            entries.append(
                {
                    "title": title,
                    "link": f"{BASE_URL}{section}/{pid}.html",
                    "section": label,
                    "date": dt,
                    "desc": desc,
                }
            )
    entries.sort(key=lambda e: e["date"], reverse=True)
    entries = entries[:30]
    now = rfc822(datetime.now(timezone.utc))

    def esc(s):
        return (
            s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
        )

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        "<channel>",
        f"<title>{esc(SITE)}</title>",
        f"<link>{BASE_URL}</link>",
        "<description>MCRC脉创气象研究基地：气象科普、知识库、研究文档与历年气候台风档案</description>",
        "<language>zh-CN</language>",
        f"<lastBuildDate>{now}</lastBuildDate>",
        f'<atom:link href="{BASE_URL}feed.xml" rel="self" type="application/rss+xml"/>',
    ]
    for e in entries:
        parts += [
            "<item>",
            f"<title>{esc(e['title'])}</title>",
            f"<link>{e['link']}</link>",
            f'<guid isPermaLink="true">{e["link"]}</guid>',
            f"<category>{esc(e['section'])}</category>",
            f"<pubDate>{rfc822(e['date'])}</pubDate>",
            f"<description>{esc(e['desc'])}</description>",
            "</item>",
        ]
    parts += ["</channel>", "</rss>", ""]
    (ROOT / "feed.xml").write_text("\n".join(parts), encoding="utf-8")
    print(f"[完成] feed.xml：{len(entries)} 条")


RECO_META_RE = re.compile(r'<meta name="mcrc-recommended-(?:image|txt)"[^>]*>\n?')
RECO_NAMES = ("Recommended.png", "Recommended.jpg", "Recommended.jpeg", "Recommended.webp")

def widget_re(name: str) -> re.Pattern:
    return re.compile(
        rf'\n?<!-- {name} -->[\s\S]*?<!-- /{name} -->\n?'
    )


HEAD_WIDGETS = [
    (
        "MCRC_TEAM_DAYS",
        """<!-- MCRC_TEAM_DAYS -->
<script src="/team-days.js?v=20261229-2" defer></script>
<!-- /MCRC_TEAM_DAYS -->
""",
    ),
    (
        "MCRC_NEWYEAR_COUNTDOWN",
        """<!-- MCRC_NEWYEAR_COUNTDOWN -->
<script src="/newyear-countdown.js?v=20261230-2" defer></script>
<!-- /MCRC_NEWYEAR_COUNTDOWN -->
""",
    ),
]


def build_recommended():
    """按根目录实际存在的推荐素材写入所有首页/栏目首页 meta，缺失的素材完全不写、前端不请求，避免 404。"""
    img = next((n for n in RECO_NAMES if (ROOT / n).is_file()), None)
    has_txt = (ROOT / "Recommended.txt").is_file()
    tags = []
    if img:
        tags.append(f'<meta name="mcrc-recommended-image" content="/{img}">')
    if has_txt:
        tags.append('<meta name="mcrc-recommended-txt" content="1">')
    tag_str = ("\n".join(tags) + "\n") if tags else ""
    pages = [ROOT / "index.html"] + [ROOT / sec / "index.html" for sec, _ in SECTIONS]
    updated = 0
    for html_path in pages:
        if not html_path.is_file():
            continue
        html = html_path.read_text(encoding="utf-8")
        html = RECO_META_RE.sub("", html)
        if tag_str:
            anchor_tag = '<meta name="theme-color" content="#0e4f9c">\n'
            if anchor_tag in html:
                html = html.replace(anchor_tag, anchor_tag + tag_str, 1)
            else:
                html = html.replace("</head>", tag_str + "</head>", 1)
        html_path.write_text(html, encoding="utf-8")
        updated += 1
    print(f"[完成] 首页推荐区：图 {'/' + img if img else '无'}；Recommended.txt {'有' if has_txt else '无'}（同步 {updated} 个页面）")


def build_head_widgets():
    """给所有静态 HTML 注入全站前端小组件脚本。"""
    patterns = [(widget_re(name), tag) for name, tag in HEAD_WIDGETS]
    updated = 0
    for html_path in ROOT.rglob("*.html"):
        if ".git" in html_path.parts:
            continue
        html = html_path.read_text(encoding="utf-8")
        if "</head>" not in html:
            continue
        cleaned = html
        for pattern, _ in patterns:
            cleaned = pattern.sub("\n", cleaned)
        tags = "".join(tag for _, tag in HEAD_WIDGETS)
        new_html = cleaned.replace("</head>", tags + "</head>", 1)
        if new_html != html:
            html_path.write_text(new_html, encoding="utf-8")
            updated += 1
    print(f"[完成] 全站页头组件脚本：同步 {updated} 个 HTML 页面")


if __name__ == "__main__":
    build_webp()
    build_cover()
    build_favicon()
    build_feed()
    build_recommended()
    build_head_widgets()
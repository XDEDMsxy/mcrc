#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 MCRC 站点的 sitemap.xml。

扫描各内容栏目的 list.txt，输出栏目页与文章详情页的完整站点地图。
用法：python3 tools/gen_sitemap.py
更换域名：修改下面的 BASE_URL 后重新运行。
"""

import re
import sys
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

BASE_URL = "https://mcrc.de5.net/"

# 栏目目录 -> 在站点地图中的优先级
SECTIONS = {
    "article": 0.7,
    "wiki": 0.8,
    "research": 0.6,
    "last-year-climate": 0.6,
    "lasttyphoon": 0.7,
    "ElNino": 0.6,
    "LaNina": 0.6,
    "announcement": 0.5,
}

ROOT = Path(__file__).resolve().parent.parent
# 根目录下不属于任何栏目的独立页面（与 tools/prerender.js 的 ROOT_DOCS 对应）
EXTRA_PAGES = ["changelog.html", "newyear.html"]
LINE_RE = re.compile(r'\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')
# 正文里的「发布日期：2026年12月28日」，用来给 sitemap 的 <lastmod> 取真实日期
PUB_DATE_RE = re.compile(r"(?:发布日期|发布时间)\s*[：:]\s*(20\d{2})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日")


def article_date(section_dir: Path, file_id: str):
    """取文章正文里的发布日期；找不到就返回 None（不写 lastmod，而不是统一写今天）。"""
    txt = section_dir / "txt" / f"{file_id}.txt"
    if not txt.exists():
        return None
    m = PUB_DATE_RE.search(txt.read_text(encoding="utf-8-sig")[:2000])
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def parse_list(path: Path):
    """解析 list.txt，返回 [(标题, file id)]，忽略 title.txt 之类的非条目行。"""
    items = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line:
            continue
        m = LINE_RE.search(line)
        if not m:
            continue
        href = m.group(2)
        # 兼容两种写法：老链接 article.html?file=ID 与新静态链接 ID.html
        q = re.search(r"[?&]file=([^&\"']+)", href)
        if q:
            items.append((m.group(1), q.group(1)))
            continue
        s = re.search(r"([^/]+)\.html$", href)
        if s and s.group(1) not in ("article", "index"):
            items.append((m.group(1), s.group(1)))
    return items


def main() -> int:
    # 每条: (loc, changefreq, priority, lastmod or None)
    urls = []
    total_articles = 0
    latest = None  # 全站最新一篇的日期，用作首页 lastmod

    for section, priority in SECTIONS.items():
        section_dir = ROOT / section
        list_file = section_dir / "list.txt"
        if not list_file.exists():
            print(f"[跳过] {section}：缺少 list.txt", file=sys.stderr)
            continue

        sec_latest = None
        articles = []
        for _title, file_id in parse_list(list_file):
            d = article_date(section_dir, file_id)
            if d and (sec_latest is None or d > sec_latest):
                sec_latest = d
            articles.append(
                (
                    f"{BASE_URL}{section}/{file_id}.html",
                    "monthly",
                    str(priority),
                    d,
                )
            )
            total_articles += 1
        sec_latest = sec_latest or date.today()
        if latest is None or sec_latest > latest:
            latest = sec_latest
        # 栏目页排在该栏目文章前面，和原来一致
        urls.append((f"{BASE_URL}{section}/", "weekly", "0.9", sec_latest))
        urls.extend(articles)

    urls.insert(0, (BASE_URL, "daily", "1.0", latest or date.today()))

    for name in EXTRA_PAGES:
        f = ROOT / name
        if f.exists():
            urls.append((f"{BASE_URL}{name}", "weekly", "0.5", date.fromtimestamp(f.stat().st_mtime)))

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, changefreq, priority, lastmod in urls:
        lastmod_tag = f"<lastmod>{lastmod.isoformat()}</lastmod>" if lastmod else ""
        lines.append(
            "  <url>"
            f"<loc>{escape(loc)}</loc>"
            f"{lastmod_tag}"
            f"<changefreq>{changefreq}</changefreq>"
            f"<priority>{priority}</priority>"
            "</url>"
        )
    lines.append("</urlset>")

    out = ROOT / "sitemap.xml"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已生成 {out.relative_to(ROOT)}：{len(urls)} 条 URL（文章 {total_articles} 篇）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
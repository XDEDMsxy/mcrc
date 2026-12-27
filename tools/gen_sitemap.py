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
LINE_RE = re.compile(r'\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')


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
    today = date.today().isoformat()
    urls = [(BASE_URL, "1.0", "daily")]

    total_articles = 0
    for section, priority in SECTIONS.items():
        section_dir = ROOT / section
        list_file = section_dir / "list.txt"
        if not list_file.exists():
            print(f"[跳过] {section}：缺少 list.txt", file=sys.stderr)
            continue

        urls.append((f"{BASE_URL}{section}/", "0.9", "weekly"))
        for _title, file_id in parse_list(list_file):
            urls.append(
                (
                    f"{BASE_URL}{section}/{file_id}.html",
                    str(priority),
                    "monthly",
                )
            )
            total_articles += 1

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, priority, changefreq in urls:
        lines.append(
            "  <url>"
            f"<loc>{escape(loc)}</loc>"
            f"<lastmod>{today}</lastmod>"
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
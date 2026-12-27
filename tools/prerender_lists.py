#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把各栏目首页的文章列表预渲染成静态 HTML。

原来列表由页面里的 fetch('./list.txt') + JS 拼卡片，爬虫拿到的是空容器。
这里按同样的卡片结构直接写进 index.html：不执行 JS 也能看到全部链接，
执行 JS 时原脚本会把这层静态内容整体替换掉，表现完全一致。

用法：python3 tools/prerender_lists.py
"""

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = [
    ".",            # 站点根目录（首页的栏目导航卡片）
    "article",
    "wiki",
    "research",
    "last-year-climate",
    "lasttyphoon",
    "ElNino",
    "LaNina",
    "announcement",
]

LINE_RE = re.compile(r'^\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)$')
CONTAINER_RE = re.compile(
    r'(<section class="wrap card-grid" id="cardContainer">)([\s\S]*?)(</section>)'
)

CARD = """<div class="card reveal in">
<div class="card-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg></div>
<h3><a href="{url}"{extra}>{title}</a></h3>
</div>"""


def parse_list(path: Path):
    items = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        m = LINE_RE.match(line)
        if not m:
            continue
        title, url = m.group(1).strip(), m.group(2).strip()
        if title and url:
            items.append((title, url))
    return items


def main():
    total = 0
    for section in SECTIONS:
        base = ROOT if section == "." else ROOT / section
        page = base / "index.html"
        list_file = base / "list.txt"
        if not page.exists() or not list_file.exists():
            print(f"[跳过] {section}")
            continue
        items = parse_list(list_file)
        cards = "\n".join(
            CARD.format(
                url=html.escape(url, quote=True),
                title=html.escape(title, quote=False),
                extra=' target="_blank" rel="noopener noreferrer"'
                if url.startswith("http")
                else "",
            )
            for title, url in items
        )
        text = page.read_text(encoding="utf-8")
        new_text, n = CONTAINER_RE.subn(
            lambda m: m.group(1) + "\n" + cards + "\n" + m.group(3), text, count=1
        )
        if n == 0:
            print(f"[警告] {section}: 找不到 #cardContainer 容器")
            continue
        page.write_text(new_text, encoding="utf-8")
        print(f"[完成] {section}: {len(items)} 张卡片")
        total += len(items)
    print(f"[合计] {total} 张静态卡片")


if __name__ == "__main__":
    main()
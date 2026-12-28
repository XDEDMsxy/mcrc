#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把全站 URL 主动推给 IndexNow（Bing / Yandex / Seznam 等共用）。

IndexNow 不需要注册账号：只要站点根目录能访问到 <key>.txt，且文件内容就是 key 本身。
key 的取值存在 tools/indexnow.key，站点根目录里那个 <key>.txt 是同一个值。

用法：
  python3 tools/indexnow.py            # 推送 sitemap.xml 里的全部 URL（首次或大改版用）
  python3 tools/indexnow.py --only-new # 只推首页、各栏目页和每个栏目前 3 篇（发新文章后用）
"""

import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://mcrc.de5.net/"
HOST = "mcrc.de5.net"
ENDPOINT = "https://api.indexnow.org/indexnow"
BATCH = 200

SECTIONS = [
    "article",
    "wiki",
    "research",
    "last-year-climate",
    "lasttyphoon",
    "ElNino",
    "LaNina",
    "announcement",
]
LINE_RE = re.compile(r'\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')


def read_key() -> str:
    p = ROOT / "tools" / "indexnow.key"
    key = p.read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"[0-9a-f]{32}", key):
        raise SystemExit(f"tools/indexnow.key 内容不像合法 key：{key!r}")
    return key


def sitemap_urls():
    xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml)
    return [u for u in urls if u.startswith(BASE_URL)]


def latest_urls(per_section: int = 3):
    """首页 + 各栏目页 + 每个栏目 list.txt 最前面的几篇（文首即最新）。"""
    urls = [BASE_URL]
    for section in SECTIONS:
        d = ROOT / section
        urls.append(f"{BASE_URL}{section}/")
        list_file = d / "list.txt"
        if not list_file.exists():
            continue
        n = 0
        for raw in list_file.read_text(encoding="utf-8-sig").splitlines():
            line = raw.strip()
            if not line or line.startswith("//"):
                continue
            m = LINE_RE.match(line)
            if not m:
                continue
            s = re.search(r"([^/]+)\.html$", m.group(2))
            if not s:
                continue
            urls.append(f"{BASE_URL}{section}/{s.group(1)}.html")
            n += 1
            if n >= per_section:
                break
    return urls


def post(urls, key):
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{BASE_URL}{key}.txt",
        "urlList": urls,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read(300).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, e.read(300).decode("utf-8", "ignore")


def main():
    key = read_key()
    if "--only-new" in sys.argv:
        urls = latest_urls(3)
    else:
        urls = sitemap_urls()
    print(f"待推送 {len(urls)} 条 → {ENDPOINT}")
    ok = 0
    for i in range(0, len(urls), BATCH):
        chunk = urls[i : i + BATCH]
        status, body = post(chunk, key)
        print(f"  批次 {i // BATCH + 1}: {len(chunk)} 条 → HTTP {status} {body[:80]}")
        if status in (200, 202):
            ok += len(chunk)
        time.sleep(1)
    print(f"完成：{ok}/{len(urls)} 条被接受")


if __name__ == "__main__":
    main()
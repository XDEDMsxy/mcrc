#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 URL 主动推送给百度（普通收录 API）。

使用前：
1. 到 百度搜索资源平台 → 用户中心 → 站点管理 验证 https://mcrc.de5.net；
2. 在「普通收录 → API 提交」里拿到 token，写进 tools/baidu_token.txt（一行，只有 token）；
3. 再运行本脚本。

限制：百度对每个站点每天有推送配额（新站通常 10~100 条/天），超了会返回 over quota。
"""

import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://mcrc.de5.net"
TOKEN_FILE = ROOT / "tools" / "baidu_token.txt"
ENDPOINT = "http://data.zz.baidu.com/urls"


def main():
    if not TOKEN_FILE.exists():
        raise SystemExit("缺少 tools/baidu_token.txt（里面只写百度推送 token）")
    token = TOKEN_FILE.read_text(encoding="utf-8").strip()
    if not token:
        raise SystemExit("tools/baidu_token.txt 是空的")

    xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    urls = [u for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml) if u.startswith(SITE)]
    # 新文章在前：sitemap 里文章按 list.txt 顺序，取前 N 条足够
    urls = urls[:20]
    body = "\n".join(urls).encode("utf-8")
    q = urllib.parse.urlencode({"site": SITE, "token": token})
    req = urllib.request.Request(
        f"{ENDPOINT}?{q}", data=body, headers={"Content-Type": "text/plain"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"HTTP {r.status}", r.read(500).decode("utf-8", "ignore"))
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}", e.read(500).decode("utf-8", "ignore"))
    time.sleep(0.5)
    print(f"已提交 {len(urls)} 条")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成全站搜索所需的两个文件：

1. search-index.json —— 全站文章的精简索引（标题 / 栏目 / 地址 / 正文）
2. search.html       —— 搜索页，纯前端检索，不依赖任何服务端

同时给所有页面的导航栏补上「搜索」入口（幂等，重复执行不会重复插入）。

用法：python3 tools/build_search.py
"""

import json
import re
from pathlib import Path

BASE_URL = "https://mcrc.de5.net/"
ROOT = Path(__file__).resolve().parent.parent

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

BODY_LIMIT = 6000  # 单篇进入索引的正文上限（字符），控制索引体积

LINE_RE = re.compile(r'\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')


def parse_list(path: Path):
    items = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        m = LINE_RE.match(line)
        if not m:
            continue
        href = m.group(2)
        q = re.search(r"([^/]+)\.html$", href)
        if q:
            items.append((m.group(1), q.group(1)))
    return items


META_LINE = re.compile(
    r"^(编辑|责编|审核|审校|校对|编制|排版|作者|撰文|来源|供稿|发布|更新|修改|修订|"
    r"研究时段|研究时间|数据支撑|文档归属|项目归属|所属|版本号|标准编号|版本|编号|"
    r"发布日期|发布时间|更新时间|修改时间|最后更新)[：:]"
)


META_INLINE = re.compile(
    r"(?:编辑|责编|审核|审校|校对|编制|排版|作者|撰文|来源|供稿)[：:]\s*[\u4e00-\u9fa5]{1,4}\s*"
    r"|(?:发布日期|发布时间|更新时间|修改时间|最后更新)[：:]\s*20\d{2}年\d{1,2}月\d{1,2}日\s*"
)


def clean_text(raw: str) -> str:
    """把自定义标记洗成可检索的纯文本（顺手剔掉编辑/审核/发布日期这类抬头）。"""
    out = []
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if len(s) < 90 and META_LINE.match(s):
            continue
        s = re.sub(r"^//(.+)//$", r"\1", s)              # //一级标题//
        s = re.sub(r"^===(.+?)===$", r"\1", s)           # ===小标题===
        s = re.sub(r"^[-*]\s*", "", s)                   # 列表
        s = re.sub(r"^“(.*?)”[ \t]*$", r"\1", s)          # 图片行
        s = re.sub(r"\((.+?),(#[0-9a-fA-F]{6})\)", r"\1", s)   # 行内着色
        s = re.sub(r"\[\[([^\]]+)\]\]\([^)]*\)", r"\1", s)     # [[文本]](链接)
        s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
        s = re.sub(r"\(([^()]+?),(?:https?://|/)[^()\s]*\)", r"\1", s)  # (文本,链接)
        s = META_INLINE.sub("", s).strip()
        s = re.sub(r"={2,}", "", s).strip()
        s = s.lstrip("？?？、，,") if s[:1] in "？?，," else s
        if not s:
            continue
        out.append(s)
    return "".join(out)


def build_index():
    rows = []
    for section, label in SECTIONS:
        d = ROOT / section
        for title, pid in parse_list(d / "list.txt"):
            txt = d / "txt" / f"{pid}.txt"
            if not txt.exists():
                print(f"[跳过] 缺正文：{section}/{pid}")
                continue
            body = clean_text(txt.read_text(encoding="utf-8-sig"))[:BODY_LIMIT]
            rows.append([title, label, f"/{section}/{pid}.html", body])
    payload = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
    (ROOT / "search-index.json").write_text(payload, encoding="utf-8")
    size = len(payload.encode("utf-8")) / 1024
    print(f"[完成] search-index.json：{len(rows)} 篇，{size:.0f} KB")
    return rows


SEARCH_PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="theme-color" content="#0e4f9c">
<meta name="description" content="MCRC脉创气象研究基地全站搜索：输入关键词检索文章、知识库、研究文档、历年气候与台风档案、厄尔尼诺与拉尼娜资料。">
<meta name="robots" content="noindex,follow">
<meta property="og:title" content="全站搜索｜MCRC脉创气象研究基地">
<meta property="og:description" content="一键检索全站文章与档案。">
<meta property="og:type" content="website">
<meta property="og:url" content="__BASE__search.html">
<meta property="og:site_name" content="MCRC脉创气象研究基地">
<link rel="canonical" href="__BASE__search.html">
<meta property="og:image" content="https://mcrc.de5.net/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://mcrc.de5.net/og-cover.png">
<link rel="alternate" type="application/rss+xml" title="MCRC脉创气象研究基地" href="/feed.xml">
<link rel="apple-touch-icon" href="/mcrc.png">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<title>全站搜索｜MCRC脉创气象研究基地</title>
<style>
__CSS__
.search-field input{padding-right:44px}
#headerSearchInput{width:230px}
.filter-item{display:block;padding:8px 10px;margin-bottom:4px;border-radius:var(--r);color:var(--text-2);font-size:13px;cursor:pointer;transition:background var(--t-fast),color var(--t-fast)}
.filter-item:hover{background:var(--brand-soft);color:var(--brand)}
.filter-item.active{background:var(--brand);color:#fff}
.result-item{padding:14px 0;border-bottom:1px solid var(--line-light)}
.result-item:last-child{border-bottom:none}
.result-head{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px}
.result-badge{font-size:11px;color:var(--brand);background:var(--brand-soft);border-radius:3px;padding:1px 6px;white-space:nowrap}
.result-title{font-size:15px;font-weight:600;color:var(--title)}
.result-title:hover{color:var(--brand)}
.result-snippet{font-size:13px;color:var(--text-2);line-height:1.8}
.result-snippet mark{background:#fff3b0;color:inherit;padding:0 1px;border-radius:2px}
.search-empty{padding:28px 0;text-align:center;color:var(--text-3);font-size:13px}
.search-stat{font-size:12px;color:var(--text-3);padding:4px 0 10px}
.hot-words{display:flex;flex-wrap:wrap;gap:8px;padding:6px 0 2px}
.hot-word{font-size:12px;color:var(--text-2);border:1px solid var(--line);border-radius:14px;padding:4px 12px;cursor:pointer;background:#fff}
.hot-word:hover{border-color:var(--brand);color:var(--brand)}
.nav-inner > a.nav-newyear{color:#ffe8a3;background:linear-gradient(135deg,rgba(255,214,102,.18),rgba(255,138,61,.14));font-weight:700;}
.nav-inner > a.nav-newyear:hover,.nav-inner > a.nav-newyear.active{color:#fff;background:rgba(255,196,74,.27);}
.nav-inner > a.nav-newyear::before{content:"✦";margin-right:6px;color:#ffd666;font-size:12px;}
@media (min-width:901px){.nav-inner > a{padding-left:20px;padding-right:20px;}.nav-inner > a.active::after{left:20px;right:20px;}}
</style>
<!-- MCRC_TEAM_DAYS -->
<script src="/team-days.js?v=20261229-2" defer></script>
<!-- /MCRC_TEAM_DAYS -->
<!-- MCRC_NEWYEAR_COUNTDOWN -->
<script src="/newyear-countdown.js?v=20261231-1" defer></script>
<!-- /MCRC_NEWYEAR_COUNTDOWN -->
</head>
<body>
<a class="skip-link" href="#resultBox">跳转到结果</a>

<div class="top-bar">
<div class="wrap top-bar-inner">
<div class="top-links">
<a href="https://www.cma.gov.cn/" target="_blank" rel="noopener noreferrer">中国气象局</a>
<span class="sep">|</span>
<a href="https://www.nmc.cn/" target="_blank" rel="noopener noreferrer">中央气象台</a>
<span class="sep">|</span>
<a href="https://www.weather.com.cn/" target="_blank" rel="noopener noreferrer">中国天气网</a>
</div>
<div class="top-meta" id="topDate"></div>
</div>
</div>

<header class="site-header">
<div class="wrap header-inner">
<a class="site-logo-link" href="/index.html">
<img class="logo-mark" src="/mcrc.png" alt="MCRC脉创气象研究基地">
<span class="logo-txt">
<span class="logo-cn">MCRC<span class="accent"> · </span>脉创气象研究基地</span>
<span class="logo-en">Myriadic Meteorology Research Base (MCRC)</span>
</span>
</a>
<form class="header-search" action="/search.html" method="get" role="search">
<label class="sr-only" for="headerSearchInput">全站搜索</label>
<input id="headerSearchInput" name="q" type="search" placeholder="搜索全站文章…" autocomplete="off">
<button type="submit" aria-label="搜索"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg></button>
</form>
<a class="header-changelog" href="/changelog.html">更新记录</a>
</div>
</header>

<nav class="main-nav" aria-label="全站栏目导航">
<div class="wrap nav-inner" id="mainNav">
<a href="/index.html" data-nav="/index.html">首页</a>
<a href="/article/index.html" data-nav="/article/">文章</a>
<a href="/wiki/index.html" data-nav="/wiki/">知识库</a>
<a href="/research/index.html" data-nav="/research/">研究</a>
<a href="/last-year-climate/index.html" data-nav="/last-year-climate/">历年气候</a>
<a href="/lasttyphoon/index.html" data-nav="/lasttyphoon/">历年台风</a>
<a href="/ElNino/index.html" data-nav="/ElNino/">厄尔尼诺</a>
<a href="/LaNina/index.html" data-nav="/LaNina/">拉尼娜</a>
<a href="https://mcrc-fy.de5.net/" data-nav="https://mcrc-fy.de5.net/">历年台风存档</a>
<a href="/announcement/index.html" data-nav="/announcement/">公告</a>
<a class="nav-newyear" href="/newyear.html" data-nav="/newyear.html">跨年</a>
<a class="nav-search" href="/search.html" data-nav="/search.html">搜索</a>
</div>
</nav>

<div class="wrap crumb">
<a href="/index.html">首页</a><span class="sep">&gt;</span><span>全站搜索</span>
</div>

<div class="main-wrap">
<aside class="left-sidebar">
<div class="sidebar-title"><span class="bar"></span>按栏目筛选</div>
<div class="sidebar-list" id="filterBox"><div class="load-tip">加载中…</div></div>
</aside>

<div class="right-content">
<div class="search-bar">
<div class="search-field">
<label class="sr-only" for="search-input">全站搜索</label>
<input id="search-input" placeholder="搜索标题或正文，如：厄尔尼诺、副高、台风定强" autocomplete="off">
<button class="search-btn" type="button" aria-label="搜索" id="searchBtn">
<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
</button>
</div>
<div class="search-hint">支持多个关键词（空格分隔），标题命中优先</div>
</div>
<div class="content-area" id="resultBox">
<div class="hot-words" id="hotWords"></div>
<div class="search-empty">输入关键词开始检索全站内容</div>
</div>
</div>
</div>

<footer>
<div class="footer-inner">
<div class="footer-links">
<a href="/index.html">首页</a><span class="sep">|</span>
<a href="/article.html?file=introduction">介绍</a><span class="sep">|</span>
<a href="/article.html?file=about">关于我们</a>
</div>
<div class="footer-copy">
© 2026 MCRC脉创气象研究基地｜爱好者科普，非官方气象资料<br>
全部内容仅供圈内交流，防灾请以 CMA、JTWC 等官方发布为准。
</div>
</div>
</footer>

<script>
(function(){
var el=document.getElementById("topDate");
if(el){var d=new Date();var w=["日","一","二","三","四","五","六"][d.getDay()];
el.textContent=d.getFullYear()+"年"+(d.getMonth()+1)+"月"+d.getDate()+"日 星期"+w;}
})();
(function(){
var path=location.pathname;
document.querySelectorAll("#mainNav a[data-nav]").forEach(function(a){
var p=a.dataset.nav,on=false;
if(p==="/index.html"){on=path==="/"||path==="/index.html";}else{on=path.indexOf(p)===0;}
if(on){a.classList.add("active");}
});
})();

var INDEX_URL="/search-index.json";
var HOT_WORDS=["厄尔尼诺","拉尼娜","副热带高压","台风定强","寒潮","云图","极端降水","气候变暖"];
var index=null,loading=null,activeFilter="",currentQuery="";
var input=document.getElementById("search-input");
var box=document.getElementById("resultBox");
var filterBox=document.getElementById("filterBox");
var hotBox=document.getElementById("hotWords");

function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");}
function norm(s){return String(s).toLowerCase().replace(/[\\s\\p{P}\\p{S}]/gu,"");}

function tokenize(q){
var raw=q.trim().toLowerCase().split(/[\\s,，、]+/).filter(Boolean);
var out=[];
raw.forEach(function(w){
var cjk=w.replace(/[^\\u4e00-\\u9fa5]/g,"");
var rest=w.replace(/[\\u4e00-\\u9fa5]/g,"").trim();
if(cjk){
if(cjk.length<=2){out.push(cjk);}
else{for(var i=0;i<cjk.length-1;i++){out.push(cjk.substr(i,2));}}
}
if(rest){out.push(rest);}
});
return Array.from(new Set(out));
}

function loadIndex(){
if(index){return Promise.resolve(index);}
if(loading){return loading;}
loading=fetch(INDEX_URL,{cache:"force-cache"}).then(function(r){
if(!r.ok){throw new Error("索引加载失败");}
return r.json();
}).then(function(data){
index=data.map(function(row){
return {t:row[0],sec:row[1],u:row[2],b:row[3],nt:norm(row[0]),nb:norm(row[3])};
});
return index;
});
return loading;
}

function snippetRaw(item,tokens){
var body=item.b;
var low=body.toLowerCase();
var pos=-1;
for(var i=0;i<tokens.length;i++){
var p=low.indexOf(tokens[i]);
if(p>=0&&(pos<0||p<pos)){pos=p;}
}
if(pos<0){return body.slice(0,110)+(body.length>110?"…":"");}
var start=Math.max(0,pos-45),end=Math.min(body.length,pos+95);
return (start>0?"…":"")+body.slice(start,end)+(end<body.length?"…":"");
}

// 先在原文上定位命中区间，再分段转义输出，避免直接对 HTML 串做正则替换而破坏标签/实体
function highlightText(text,tokens){
var s=String(text);
if(!tokens||!tokens.length){return esc(s);}
var low=s.toLowerCase(),ranges=[];
tokens.forEach(function(tk){
if(!tk){return;}
var from=0,p;
while((p=low.indexOf(tk,from))>=0){ranges.push([p,p+tk.length]);from=p+tk.length;}
});
if(!ranges.length){return esc(s);}
ranges.sort(function(a,b){return a[0]-b[0];});
var merged=[ranges[0].slice()];
for(var i=1;i<ranges.length;i++){
var last=merged[merged.length-1];
if(ranges[i][0]<=last[1]){if(ranges[i][1]>last[1]){last[1]=ranges[i][1];}}
else{merged.push(ranges[i].slice());}
}
var out="",cur=0;
merged.forEach(function(r){
if(r[0]>cur){out+=esc(s.slice(cur,r[0]));}
out+="<mark>"+esc(s.slice(r[0],r[1]))+"</mark>";
cur=r[1];
});
if(cur<s.length){out+=esc(s.slice(cur));}
return out;
}

function search(q){
var tokens=tokenize(q);
if(!tokens.length){renderEmpty();return;}
var t0=performance.now();
var hits=[];
index.forEach(function(item){
if(activeFilter&&item.sec!==activeFilter){return;}
var score=0,all=true;
for(var i=0;i<tokens.length;i++){
var tk=tokens[i],inTitle=item.nt.indexOf(tk)>=0,count=0;
if(inTitle){score+=120;}
var from=0,c;
while((c=item.nb.indexOf(tk,from))>=0&&count<8){count++;from=c+tk.length;}
if(count){score+=Math.min(count,5)*4;}
if(!inTitle&&!count){all=false;break;}
}
if(all&&score>0){hits.push({item:item,score:score});}
});
hits.sort(function(a,b){return b.score-a.score;});
var ms=Math.round(performance.now()-t0);
if(!hits.length){
box.innerHTML='<div class="search-empty">没有找到与「'+esc(q)+'」相关的内容，换个关键词试试</div>';
return;
}
var limit=40,shown=hits.slice(0,limit);
var html='<div class="search-stat">共 '+hits.length+' 条结果'+(hits.length>limit?'，显示前 '+limit+' 条':'')+'，用时 '+ms+' ms</div>';
shown.forEach(function(h){
html+='<div class="result-item">'
+'<div class="result-head"><span class="result-badge">'+esc(h.item.sec)+'</span>'
+'<a class="result-title" href="'+esc(h.item.u)+'">'+highlightText(h.item.t,tokens)+'</a></div>'
+'<div class="result-snippet">'+highlightText(snippetRaw(h.item,tokens),tokens)+'</div>'
+'</div>';
});
box.innerHTML=html;
}

function renderEmpty(){
box.innerHTML='<div class="hot-words" id="hotWords"></div>'
+'<div class="search-empty">输入关键词开始检索全站内容</div>';
renderHot();
}

function renderHot(){
var hot=document.getElementById("hotWords");
if(!hot){return;}
hot.innerHTML=HOT_WORDS.map(function(w){
return '<span class="hot-word" data-w="'+esc(w)+'">'+esc(w)+'</span>';
}).join("");
hot.querySelectorAll(".hot-word").forEach(function(el){
el.addEventListener("click",function(){
input.value=el.dataset.w;doSearch();
});
});
}

function renderFilters(){
var counts={};
if(index){index.forEach(function(it){counts[it.sec]=(counts[it.sec]||0)+1;});}
var secs=["文章","知识库","研究文档","历年气候","历年台风","厄尔尼诺","拉尼娜","公告"];
var html='<div class="filter-item'+(activeFilter===""?' active':'')+'" data-sec="">全部栏目'+(index?'（'+index.length+'）':'')+'</div>';
secs.forEach(function(s){
if(index&&!counts[s]){return;}
html+='<div class="filter-item'+(activeFilter===s?' active':'')+'" data-sec="'+s+'">'+s+(index&&counts[s]?'（'+counts[s]+'）':'')+'</div>';
});
filterBox.innerHTML=html;
filterBox.querySelectorAll(".filter-item").forEach(function(el){
el.addEventListener("click",function(){
activeFilter=el.dataset.sec||"";
filterBox.querySelectorAll(".filter-item").forEach(function(x){x.classList.remove("active");});
el.classList.add("active");
if(input.value.trim()){search(input.value);}
});
});
}

var timer=null;
function doSearch(){
var q=input.value.trim();
currentQuery=q;
if(history.replaceState){
var url=q?("/search.html?q="+encodeURIComponent(q)):"/search.html";
history.replaceState(null,"",url);
}
if(!q){renderEmpty();return;}
box.innerHTML='<div class="search-empty">'+(index?'检索中…':'正在下载检索索引（首次约 0.6 MB，之后走缓存）…')+'</div>';
loadIndex().then(function(){
search(q);
renderFilters();
}).catch(function(){
box.innerHTML='<div class="search-empty">索引加载失败，请刷新重试</div>';
});
}

input.addEventListener("input",function(){
clearTimeout(timer);
timer=setTimeout(doSearch,160);
});
document.getElementById("searchBtn").addEventListener("click",doSearch);
input.addEventListener("keydown",function(e){
if(e.key==="Enter"){clearTimeout(timer);doSearch();}
});

renderHot();
renderFilters();
function prefetch(){
var c=navigator.connection;
if(c&&(c.saveData||/2g/.test(c.effectiveType||""))){return;}
var run=function(){loadIndex().then(renderFilters).catch(function(){});};
if(window.requestIdleCallback){requestIdleCallback(run,{timeout:2500});}else{setTimeout(run,2000);}
}

var init=new URLSearchParams(location.search).get("q");
if(init){input.value=init;doSearch();}else{prefetch();}
</script>
</body>
</html>
"""


def build_page():
    tpl = (ROOT / "article.html").read_text(encoding="utf-8")
    m = re.search(r"<style>([\s\S]*?)</style>", tpl)
    if not m:
        raise SystemExit("article.html 中找不到样式块")
    css = m.group(1)
    html = SEARCH_PAGE.replace("__CSS__", css).replace("__BASE__", BASE_URL)
    (ROOT / "search.html").write_text(html, encoding="utf-8")
    print("[完成] search.html")


def patch_nav():
    """给所有页面的导航栏补「搜索」入口。"""
    nav_anchor = '<a href="/announcement/index.html" data-nav="/announcement/">公告</a>'
    search_link = '\n<a href="/search.html" data-nav="/search.html">搜索</a>'
    changed = 0
    for f in sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("*/*.html")):
        if f.name == "search.html":
            continue
        text = f.read_text(encoding="utf-8")
        if 'href="/search.html"' in text:
            continue
        if nav_anchor in text:
            f.write_text(text.replace(nav_anchor, nav_anchor + search_link), encoding="utf-8")
            changed += 1
    print(f"[完成] 导航栏补充搜索入口：{changed} 个页面")


if __name__ == "__main__":
    build_index()
    build_page()
    patch_nav()
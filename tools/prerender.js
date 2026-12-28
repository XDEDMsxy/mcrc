#!/usr/bin/env node
/**
 * 为每篇文章生成静态页：<栏目>/<id>.html
 *
 * 为什么需要：
 *   详情页原本靠 JS 读取 txt 再渲染，搜索引擎能否拿到正文要看它愿不愿意执行 JS。
 *   这里把同一份 txt 用站点自己的渲染器（直接调用 article.html 里的 parseRawText）
 *   预先渲染成 HTML，写进静态页，爬虫不执行 JS 也能读到完整正文。
 *
 * 用法：node tools/prerender.js
 * 依赖：仅 Node.js，无第三方包；渲染逻辑始终取自 article.html，不会与线上实现分叉。
 */

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.resolve(__dirname, "..");
const BASE_URL = "https://mcrc.de5.net/";
const SITE = "MCRC脉创气象研究基地";

const SECTIONS = [
  "article",
  "wiki",
  "research",
  "last-year-climate",
  "lasttyphoon",
  "ElNino",
  "LaNina",
  "announcement",
];

/* ---------- 1. 从 article.html 里取出渲染器 ---------- */

const templatePath = path.join(ROOT, "article.html");
const template = fs.readFileSync(templatePath, "utf8");
const scriptMatch = template.match(/<script>([\s\S]*?)<\/script>/);
if (!scriptMatch) throw new Error("article.html 中找不到内联脚本");

// 一个什么都能点、什么都不报错的假 DOM，只为了让脚本能在 Node 里跑起来
function stub() {
  const target = function () {
    return stub();
  };
  return new Proxy(target, {
    get(_t, key) {
      if (key === "length") return 0;
      if (key === Symbol.iterator) return function* () {};
      if (key === "matches") return false;
      if (key === "dataset") return {};
      if (key === "textContent" || key === "innerHTML" || key === "value") return "";
      return stub();
    },
    set() {
      return true;
    },
    apply() {
      return stub();
    },
    has() {
      return true;
    },
  });
}

const sandbox = {
  document: stub(),
  window: stub(),
  location: { search: "", pathname: "/", origin: BASE_URL.replace(/\/$/, ""), hash: "" },
  history: stub(),
  console,
  URLSearchParams,
  AbortController,
  setTimeout,
  clearTimeout,
  requestAnimationFrame: (fn) => fn && fn(),
  matchMedia: () => ({ matches: false }),
};
sandbox.globalThis = sandbox;

vm.createContext(sandbox);
try {
  vm.runInContext(scriptMatch[1], sandbox);
} catch (e) {
  // 末尾的 DOM 绑定会抛错，忽略即可；渲染函数在此之前已经定义好了
}

let PHOTO_SIZES = {};
try {
  PHOTO_SIZES = JSON.parse(fs.readFileSync(path.join(ROOT, "photo-sizes.json"), "utf8"));
} catch (e) {
  console.warn("[提示] 没有 photo-sizes.json，先跑 python3 tools/build_assets.py");
}
sandbox.__PHOTO_SIZES = PHOTO_SIZES;

const parseRawText = sandbox.parseRawText;
const stripBom =
  sandbox.stripBom ||
  ((s) => (s.charCodeAt(0) === 0xfeff ? s.slice(1) : s));
if (typeof parseRawText !== "function") {
  throw new Error("未能从 article.html 取得 parseRawText，渲染器结构可能已变动");
}

/* ---------- 2. 读列表、渲染、写静态页 ---------- */

const LINE_RE = /\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)/;

function parseList(file) {
  const items = [];
  const text = stripBom(fs.readFileSync(file, "utf8"));
  for (const raw of text.split(/\r?\n/)) {
    const m = raw.trim().match(LINE_RE);
    if (!m) continue;
    const q = m[2].match(/[?&]file=([^&"']+)/);
    if (q) {
      items.push({ title: m[1], id: q[1] });
      continue;
    }
    // 兼容静态链接写法：<id>.html 或 <栏目>/<id>.html
    const s = m[2].match(/([^/]+)\.html$/);
    if (s) items.push({ title: m[1], id: s[1] });
  }
  return items;
}

// String.prototype.replace 的第二参数为字符串时，$& / $' / $$ 等序列会被当作特殊替换模式；
// 正文里一旦出现这些字符会把内容插错位置。统一包成函数，按字面量插入。
function sub(str, pattern, replacement) {
  return str.replace(pattern, typeof replacement === "function" ? replacement : () => replacement);
}

function esc(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function buildPage({ section, id, docTitle, sectionsHtml, sidebarHtml, description, prev, next, related }) {
  const url = section ? `${BASE_URL}${section}/${id}.html` : `${BASE_URL}${id}.html`;
  const fullTitle = `${docTitle}｜${SITE}`;
  const ld = {
    "@context": "https://schema.org",
    "@type": "Article",
    headline: docTitle,
    description,
    url,
    inLanguage: "zh-CN",
    isPartOf: { "@type": "WebSite", name: SITE, url: BASE_URL },
    publisher: { "@type": "Organization", name: SITE, url: BASE_URL },
  };

  let html = template;

  // 面包屑：首页 > 栏目 > 文档（根目录页面：首页 > 文档）
  const SECTION_LABELS = {
    article: "文章", wiki: "知识库", research: "研究文档",
    "last-year-climate": "历年气候", lasttyphoon: "历年台风",
    ElNino: "厄尔尼诺", LaNina: "拉尼娜", announcement: "公告",
  };
  const crumbHtml = section
    ? `<a href="/index.html">首页</a><span class="sep">&gt;</span><a href="/${section}/index.html">${SECTION_LABELS[section] || section}</a><span class="sep">&gt;</span><span>${esc(docTitle)}</span>`
    : `<a href="/index.html">首页</a><span class="sep">&gt;</span><span>${esc(docTitle)}</span>`;
  html = sub(html, /<a href="\/index\.html">首页<\/a><span class="sep">&gt;<\/span><span>知识库正文<\/span>/, crumbHtml);

  html = sub(html, /<title>[\s\S]*?<\/title>/, `<title>${esc(fullTitle)}</title>`);
  html = sub(html, 
    /<meta name="description" content="[\s\S]*?">/,
    `<meta name="description" content="${esc(description)}">`
  );
  html = sub(html, 
    /<meta property="og:title" content="[\s\S]*?">/,
    `<meta property="og:title" content="${esc(fullTitle)}">`
  );
  html = sub(html, 
    /<meta property="og:description" content="[\s\S]*?">/,
    `<meta property="og:description" content="${esc(description)}">`
  );
  html = sub(html, 
    /<meta property="og:url" content="[\s\S]*?">/,
    `<meta property="og:url" content="${url}">`
  );
  html = sub(html, 
    /<meta property="og:type" content="[\s\S]*?">/,
    `<meta property="og:type" content="article">`
  );
  html = sub(html, 
    /<link rel="canonical" href="[\s\S]*?">/,
    `<link rel="canonical" href="${url}">`
  );

  // 有配图的文章，社交预览用文章首图
  const photoMatch = sectionsHtml.match(/src="\.\/photo\/([^"]+)"/);
  if (photoMatch) {
    const img = section
      ? `${BASE_URL}${section}/photo/${photoMatch[1]}`
      : `${BASE_URL}photo/${photoMatch[1]}`;
    html = sub(html, 
      /<meta property="og:image" content="[^"]*">/,
      `<meta property="og:image" content="${img}">`
    );
    html = sub(html, 
      /<meta name="twitter:image" content="[^"]*">/,
      `<meta name="twitter:image" content="${img}">`
    );
  }
  html = sub(html, 
    /<script type="application\/ld\+json">[\s\S]*?<\/script>/,
    `<script type="application/ld+json">\n${JSON.stringify(ld)}\n</script>`
  );

  // 让页面知道该渲染哪篇（无 JS 时下面预渲染的内容直接可见）
  html = sub(html, "<body>", `<body data-file="${esc(id)}">`);

  // 侧栏目录与正文：替换掉模板里的占位块
  const sidebarPlaceholder =
    '<div class="sidebar-list" id="sidebarBox"><div class="load-tip">目录加载中…</div></div>';
  const contentPlaceholder =
    '<div class="content-area" id="contentBox"><div class="load-tip">正在读取文档 …</div></div>';
  if (!html.includes(sidebarPlaceholder) || !html.includes(contentPlaceholder)) {
    throw new Error("模板占位块已变动，请同步更新 tools/prerender.js");
  }
  html = sub(html, sidebarPlaceholder, `<div class="sidebar-list" id="sidebarBox">${sidebarHtml}</div>`);
  const navParts = [];
  if (prev || next) {
    navParts.push('<div class="article-nav">');
    if (prev) {
      navParts.push(
        `<a href="./${prev.id}.html"><span class="an-label">上一篇</span><span class="an-title">${esc(
          prev.title
        )}</span></a>`
      );
    }
    if (next) {
      navParts.push(
        `<a class="an-next" href="./${next.id}.html"><span class="an-label">下一篇</span><span class="an-title">${esc(
          next.title
        )}</span></a>`
      );
    }
    navParts.push("</div>");
  }
  if (related && related.length) {
    navParts.push('<div class="related-block"><div class="related-title">相关阅读</div><div class="related-list">');
    related.forEach((r) => navParts.push(`<a href="./${r.id}.html">${esc(r.title)}</a>`));
    navParts.push("</div></div>");
  }

  html = sub(html, 
    contentPlaceholder,
    `<div class="content-area" id="contentBox">${sectionsHtml}</div>\n${navParts.join("")}`
  );

  // 正文已经预渲染，去掉“需要 JavaScript”的提示块
  html = sub(html, /<noscript>[\s\S]*?<\/noscript>\n?/, "");

  return html;
}


function bigrams(str) {
  const set = new Set();
  const clean = String(str).replace(/[\s\p{P}]/gu, "");
  for (let i = 0; i < clean.length - 1; i++) set.add(clean.slice(i, i + 2));
  return set;
}
function similarity(a, b) {
  const A = bigrams(a), B = bigrams(b);
  if (!A.size || !B.size) return 0;
  let inter = 0;
  A.forEach((g) => { if (B.has(g)) inter += 1; });
  return inter / (A.size + B.size - inter);
}
function pickRelated(items, index, limit = 3) {
  const self = items[index];
  const scored = items
    .map((it, i) => ({ it, i, score: i === index ? -1 : similarity(self.title, it.title) }))
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit);
  const out = scored.map((x) => x.it);
  if (out.length < limit) {
    for (let d = 1; d < items.length && out.length < limit; d++) {
      [index - d, index + d].forEach((j) => {
        if (j >= 0 && j < items.length && j !== index && !out.includes(items[j]) && out.length < limit) {
          out.push(items[j]);
        }
      });
    }
  }
  return out;
}

function renderDoc({ section, id, docTitle, parsed, prev, next, related }) {
  const sectionsHtml = parsed.map((s) => s.html).join("\n");
  const sidebarHtml = parsed
    .filter((s) => s.title)
    .map(
      (s) =>
        `<div class="sidebar-item"><a href="#${s.id}" role="button" data-sec-id="${s.id}">${esc(
          s.title
        )}</a></div>`
    )
    .join("");
  const plain = sectionsHtml
    .replace(/<[^>]*>/g, "")
    .replace(/\s+/g, " ")
    .trim();
  let plainBody = plain.startsWith(docTitle) ? plain.slice(docTitle.length).trim() : plain;
  // 去掉正文开头的「编辑：X 审核：Y 发布日期：Z」这类抬头，避免污染 description / 分享摘要
  const metaRe = /^\s*(?:(?:编辑|责编|审核|审校|校对|编制|排版|作者|撰文|来源|供稿)\s*[：:]\s*[\u4e00-\u9fa5]{1,8}|(?:发布日期|发布时间|更新时间|修改时间|最后更新)\s*[：:]\s*20\d{2}年\d{1,2}月\d{1,2}日)\s*/;
  while (metaRe.test(plainBody)) plainBody = plainBody.replace(metaRe, "");
  const description =
    (plainBody || plain).slice(0, 120) || `${docTitle} —— ${SITE}收录的气象科普与档案资料。`;

  return buildPage({
    section,
    id,
    docTitle,
    sectionsHtml,
    sidebarHtml,
    description,
    prev,
    next,
    related,
  });
}

let total = 0;
for (const section of SECTIONS) {
  const dir = path.join(ROOT, section);
  const listFile = path.join(dir, "list.txt");
  if (!fs.existsSync(listFile)) {
    console.warn(`[跳过] ${section}：没有 list.txt`);
    continue;
  }

  const items = parseList(listFile);
  for (let idx = 0; idx < items.length; idx++) {
    const item = items[idx];
    sandbox.__SECTION = section;
    const txtFile = path.join(dir, "txt", `${item.id}.txt`);
    if (!fs.existsSync(txtFile)) {
      console.warn(`[跳过] ${section}/${item.id}：缺少 txt`);
      continue;
    }
    const raw = stripBom(fs.readFileSync(txtFile, "utf8"));
    const parsed = parseRawText(raw);
    if (!parsed.length) {
      console.warn(`[跳过] ${section}/${item.id}：正文解析为空`);
      continue;
    }
    const docTitle = parsed[0].title || item.title;
    const html = renderDoc({
      section,
      id: item.id,
      docTitle,
      parsed,
      prev: items[idx - 1] || null,
      next: items[idx + 1] || null,
      related: pickRelated(items, idx, 3),
    });
    fs.writeFileSync(path.join(dir, `${item.id}.html`), html, "utf8");
    total += 1;
  }
  console.log(`[完成] ${section}：${items.length} 篇`);
}

/* ---------- 3. 根目录独立页面（不属于任何栏目，源文件在 txt/<id>.txt） ---------- */

const ROOT_DOCS = [{ id: "changelog", title: "更新记录" }];
for (const doc of ROOT_DOCS) {
  const txtFile = path.join(ROOT, "txt", `${doc.id}.txt`);
  if (!fs.existsSync(txtFile)) {
    console.warn(`[跳过] 根目录 ${doc.id}：缺少 txt/${doc.id}.txt`);
    continue;
  }
  sandbox.__SECTION = "";
  const raw = stripBom(fs.readFileSync(txtFile, "utf8"));
  const parsed = parseRawText(raw);
  if (!parsed.length) {
    console.warn(`[跳过] 根目录 ${doc.id}：正文解析为空`);
    continue;
  }
  const docTitle = parsed[0].title || doc.title;
  const html = renderDoc({
    section: "",
    id: doc.id,
    docTitle,
    parsed,
    prev: null,
    next: null,
    related: [],
  });
  fs.writeFileSync(path.join(ROOT, `${doc.id}.html`), html, "utf8");
  total += 1;
  console.log(`[完成] 根目录：${doc.id}.html`);
}

console.log(`共生成 ${total} 个静态页`);

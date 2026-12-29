# MCRC 脉创气象研究基地

> 气象爱好者自发搭建的开源科普门户 —— 纯文本驱动的气象知识库。

站点地址：<https://mcrc.de5.net/> ｜ 台风存档：<https://mcrc-fy.de5.net/>

本站不是气象机构，也不发布任何官方预报。所有内容由爱好者整理、撰写与校对，仅供学习交流。

---

## 这是什么

MCRC（Myriadic Meteorology Research Base）是一个面向气象初学者与爱好者的科普知识库，收录台风档案、气候与环流分析、厄尔尼诺/拉尼娜事件复盘、气象基础知识与项目公告。

技术上它刻意做得很"旧"：

- **纯静态**：只有 HTML + CSS + 原生 JavaScript，没有框架、没有构建步骤、没有数据库，克隆下来起个静态服务器就能看。文章页已预渲染成静态 HTML，关掉 JavaScript 也能正常阅读。
- **内容与载体分离**：所有知识正文以 UTF-8 纯文本（`.txt`）保存，网页只是渲染器。网页哪天报废了，`.txt` 拿出来照样能读，也能重写渲染器复原整个站点。
- **可长期存续**：目标是把资料以最不容易损坏的形式留给下一个十年，而不是追逐新技术。

## 目录结构

```
.
├── index.html              # 首页（导航、最新文章、关于、友链）
├── article.html            # 通用文章详情页模板（?file=<id>）
├── 404.html                # 404 页面
├── changelog.html          # 更新记录（由 txt/changelog.txt 预渲染生成；唯一入口在页头搜索框右侧）
├── list.txt                # 首页栏目索引
├── favicon.svg             # 站点图标
├── mcrc.png                # 分享 / 占位图
├── photo/                  # 站点级图片
│
├── article/                # 文章（时评、气候解读）
├── wiki/                   # MCRC 知识库（基础知识、专题科普）
├── research/               # 气象研究文档（已停更）
├── last-year-climate/      # 历年大尺度天气分析总结
├── lasttyphoon/            # 历年台风汇总（1980 至今）
├── ElNino/                 # 厄尔尼诺事件档案（1950 至今）
├── LaNina/                 # 拉尼娜事件档案（1950 至今）
├── announcement/           # 站点公告
├── mcrc-fy/                # 台风路径 / 云图外部存档的跳转页
│
├── search.html             # 全站搜索页（纯前端）
├── search-index.json       # 全站搜索索引（自动生成）
├── photo-sizes.json        # 配图尺寸清单（自动生成，用于写 width/height）
├── og-cover.png            # 社交预览封面 1200×630
├── favicon.ico             # 传统图标（另保留 favicon.svg）
├── feed.xml                # RSS 订阅（自动生成，最新 30 篇）
├── robots.txt              # 搜索引擎抓取规则
├── sitemap.xml             # 站点地图
└── tools/
    ├── gen_sitemap.py      # 站点地图生成脚本
    ├── prerender.js        # 文章静态页生成脚本
    ├── prerender_lists.py  # 栏目页列表静态化脚本
    ├── build_search.py     # 搜索索引与搜索页生成脚本
    └── build_assets.py     # WebP / 尺寸清单 / 社交封面 / 图标 / RSS 生成脚本
```

每个内容栏目的结构都是一致的：

| 文件 | 作用 |
| --- | --- |
| `index.html` | 栏目列表页，读取 `list.txt` 渲染目录 |
| `<id>.html` | 该篇的静态页，正文已预渲染，不依赖 JavaScript 也能读 |
| `article.html` | 详情页模板，也支持 `?file=<id>` 直接访问（老链接兼容） |
| `list.txt` | 栏目目录，一行一篇：`("标题","<id>.html")` |
| `txt/<id>.txt` | 正文源文件（唯一的内容源头） |
| `photo/` | 该栏目的配图（可选） |

## 内容规模

| 栏目 | 篇数 |
| --- | --- |
| 文章 | 13 |
| MCRC 知识库 | 27 |
| 气象研究文档 | 10 |
| 历年台风汇总 | 46 |
| 历年大尺度天气分析 | 46 |
| 厄尔尼诺档案 | 22 |
| 拉尼娜档案 | 17 |
| 公告 | 7 |
| **合计** | **188** |

## 文本语法

正文是一套极小、已冻结的自定义标记，渲染器只需认得这几条规则：

```
//文章标题//                    一级标题（行首）
===小节标题===                 二级标题
===小节标题,右对齐===           可选对齐方式
普通段落，直接写。
- 列表项
(需要强调的文字,#b91c1c)        行内着色，颜色用十六进制
"文件名.png,图片说明"           插入图片
```

约定：`txt/` 内文件一律 UTF-8 编码；一行一段；`.txt` 里不写 HTML。

## 本地预览

纯静态，不需要任何依赖：

```bash
git clone https://jihulab.com/SXY2012/mcrc.git
cd mcrc
python3 -m http.server 8000
# 打开 http://localhost:8000
```

> 直接双击 `index.html` 也能看，但页面用 `fetch` 读取 `txt/` 和 `list.txt`，部分浏览器会拦截本地文件请求，建议用上面的方式启动。

## 新增一篇内容

以「文章」栏目为例：

1. 在 `article/txt/` 下新建 `2026010101.txt`（建议按 `YYYYMMDD+序号` 命名），用上面的语法写正文；
2. 在 `article/list.txt` **顶部**插入一行：`("文章标题","2026010101.html")`；
3. 需要配图就放进 `article/photo/`，正文里用 `"文件名.png,说明"` 引用；
4. 生成该篇的静态页：`node tools/prerender.js`（会按 `list.txt` 重新生成全部文章页）；
5. 重新生成站点地图：`python3 tools/gen_sitemap.py`；
6. 重建搜索索引：`python3 tools/build_search.py`；
7. 重新生成栏目页静态列表：`python3 tools/prerender_lists.py`；
8. 有新增配图时转 WebP 并刷新尺寸清单：`python3 tools/build_assets.py`；
9. 本地 `python3 -m http.server` 预览确认，提交并推送。

其它栏目同理，把 `article/` 换成对应目录即可。

### 首页推荐区

- 推荐图：根目录放 `Recommended.png`（也支持 `.jpg/.jpeg/.webp`），运行 `python3 tools/build_assets.py`。脚本自动给首页和 8 个栏目首页写入 `<meta name="mcrc-recommended-image" content="/文件名">`，所有首页据此显示图片。
- 推荐卡片/文字：根目录放 `Recommended.txt`（一行一条，`//` 开头为注释），运行 `python3 tools/build_assets.py`。脚本写入 `<meta name="mcrc-recommended-txt" content="1">`，首页才会请求该文件。
- 两者都不存在时，首页与栏目首页均不发起任何推荐资源请求，不会产生 404。当前 `Recommended.txt` 暂时移除，各首页只显示推荐图。

## 部署

站点以纯静态方式托管在 EdgeOne，源站即本仓库：

- 构建命令：**无需构建**（构建产物就是仓库根目录）
- 站点根目录：`/`
- 主域名：`https://mcrc.de5.net/`；台风存档子站：`https://mcrc-fy.de5.net/`

推送到 `main` 分支后，按 EdgeOne 的部署流程更新即可。

## SEO 相关文件

- `robots.txt`：允许全站抓取，屏蔽 `txt/` 原始文本目录（避免正文被当作重复内容单独收录），并声明站点地图位置。
- `sitemap.xml`：包含首页、8 个栏目页与全部文章静态页；`<lastmod>` 取自正文的「发布日期」，没写日期的文章不输出 `<lastmod>`（不再统一写成生成当天）。
- `tools/prerender.js`：把每篇 `.txt` 预渲染成 `<栏目>/<id>.html` 静态页，让不执行 JavaScript 的爬虫也能读到完整正文。渲染逻辑直接从 `article.html` 里取，与线上表现一致，不会分叉。

新增或删除文章后，依次重新生成静态页与站点地图：

```bash
python3 tools/build_assets.py    # 新配图转 WebP + 刷新尺寸清单 / 封面 / 图标 / RSS
node tools/prerender.js          # 生成/更新 188 个文章静态页（含上下篇与相关阅读）
python3 tools/prerender_lists.py # 把各栏目首页的列表写成静态卡片
python3 tools/gen_sitemap.py     # 重建 sitemap.xml
python3 tools/build_search.py    # 重建搜索索引
python3 tools/indexnow.py --only-new   # 把新页推给 Bing 等（IndexNow）
```

站点地图脚本会扫描各栏目的 `list.txt`，按 `https://mcrc.de5.net/` 生成完整 `sitemap.xml`；更换域名时，改 `tools/gen_sitemap.py` 和 `tools/prerender.js` 顶部的 `BASE_URL` 即可。

## 搜索引擎主动提交（IndexNow）

站点不靠蜘蛛慢慢爬，发完文章主动推一次。

**IndexNow**（Bing、Yandex、Seznam 等共用，**不需要注册账号**）：

- 站点根目录的 `e93d4f43261740be904b05a4d0126db1.txt` 就是密钥文件，内容即密钥本身；对应值存在 `tools/indexnow.key`，两处必须一致；
- `tools/indexnow.py` 读取 `sitemap.xml` 里的全部 URL，分批 POST 到 `https://api.indexnow.org/indexnow`：

```bash
python3 tools/indexnow.py              # 推送 sitemap 里全部 URL（一次 200 条）
python3 tools/indexnow.py --only-new   # 只推首页、各栏目页与每个栏目前 3 篇（约 33 条），发文后日常用这个
```

返回 `HTTP 200` 表示被接受（不代表已收录，只是进入待抓取队列）。首次启用时会返回 `403 SiteVerificationNotCompleted`，因为对方还没抓到你的密钥文件——部署完成后等一两分钟重试即可。

## 全站搜索

站内搜索是**纯前端**实现，不需要数据库、后端服务或第三方搜索服务：

- `search.html`：搜索页，导航栏右侧「搜索」进入，支持 `?q=关键词` 直接分享搜索结果；
- `search-index.json`：索引文件，由 `tools/build_search.py` 从各栏目 `list.txt` + `txt/` 正文生成，每条包含标题、栏目、静态页地址与正文纯文本；
- 检索方式：中文按二元组（bigram）、英文数字按词切分打分，标题命中权重最高，多个关键词用空格分隔（同时命中才返回），结果按相关度排序并高亮关键词、给出上下文摘要；
- 侧栏可按栏目筛选，首屏不预加载索引，只有真正输入关键词时才拉取 `search-index.json`（约 2 MB，gzip 后约 600 KB，浏览器会缓存）。

单篇进入索引的正文上限是 6000 字（超长文只收前 6000 字，标题与全文仍可点进原文查看），用于控制索引体积；需要调整时改 `tools/build_search.py` 里的 `BODY_LIMIT`。

搜索页本身标了 `noindex,follow`，且不写进 `sitemap.xml`——它只是工具页，不参与收录。

新增或修改文章后，除了静态页与站点地图，记得重建索引：

```bash
python3 tools/build_search.py   # 重建 search-index.json（并补齐各页导航入口）
```

## 配图与静态资源

- **WebP**：`tools/build_assets.py` 会为 `*/photo/` 下每张 jpg/png 生成同名 `.webp`（质量 82）。页面里用 `<picture>` 输出，支持 WebP 的浏览器走 WebP，不支持的自动回退原图；原图始终保留，不会被删除或覆盖。
- **尺寸清单**：同一脚本输出 `photo-sizes.json`（路径 → 宽高），渲染器据此写 `width`/`height`，避免图片加载时的布局跳动。新图入库后务必重跑一次脚本。
- **社交预览**：`og-cover.png` 是全站默认分享图；有配图的文章会自动改用该文首图。EdgeOne 项目设置里的 Social preview 也建议上传这张图。
- **RSS**：`feed.xml` 抓取各栏目最新 30 篇，日期优先取正文里的「发布日期」，读不到时用文件修改时间。页面 `<head>` 已声明该订阅源。
- **文章底部导航**：`tools/prerender.js` 会按 `list.txt` 顺序生成「上一篇 / 下一篇」，并按标题相似度为每篇挑 3 条「相关阅读」，全部是静态链接。

## 已知取舍

- 栏目页与首页的列表卡片现在已经预渲染成静态 HTML（不执行 JS 也能看到全部文章链接）；页面脚本在加载后会用同一份 `list.txt` 重新渲染，覆盖掉静态层。所以**新增文章后必须重跑 `tools/prerender_lists.py`**，否则爬虫看到的还是旧列表。
- 搜索索引按 6000 字截断长文，索引约 2.1 MB（brotli 后约 600 KB），首次检索加载一次后长缓存。
- 统计与搜索词日志目前没有接入（需要第三方统计服务或边缘函数），这也是下一步最值得补的数据来源。

## 参与贡献

欢迎指正内容错误、补充资料或改进渲染器。提交前请确认：

- 事实与数据有出处，涉及时效性的内容注明时间；
- 不发布预报、预警结论，不替代官方机构信息；
- 保持纯文本 + 冻结语法的约束，不引入构建工具与外部依赖。

## 联系

- 邮箱：mcrcmeteo@outlook.com
- QQ 交流群：1057351686
- 项目主页：<https://mcrc.de5.net/>

## 免责声明

本站为气象爱好者科普项目，不属于任何官方气象机构。站内所有内容仅供学习交流，不构成任何气象预报、灾害预警或出行建议；涉及防灾、出行等决策，请以国家气象部门（如中央气象台）及当地官方机构发布的权威信息为准。

## 使用与转载

- 站内图文版权归 MCRC 脉创气象研究基地及原作者所有，非商业转载请注明来源（MCRC 脉创气象研究基地 + 原文链接）；
- 站点代码（HTML / CSS / JS 与渲染逻辑）可自由参考、复用；
- 商业用途、批量抓取或整站镜像请先联系作者获得授权。
# 洛水研报模版 · 前端样式与页面

> **改表格 / 文字 / 配色 / 列表页 / 资料库，以及排查「样式不生效」时读这份。**
>
> - 表格与装饰样式源：**`build/block_style.css`** ＋ **`build/block_style.js`**
>   （注入器 `build/_patch_blockstyle.py`）；⚠️ `build/report_theme.css` 会被并发会话整份重写。
> - 相关：`hard-rules.md` §三（版式要求）· `deploy-verify.md`（上线纪律）

---

## 1. 纯文字模块版式（分块 + 表格色块 + 正文字色）


**三块独立标签**（不是 `report_theme.css`，2026-10-15 起注入器同时管 style + script 两块）：

| 块 | id | 生成器 | 顺序 |
|---|---|---|---|
| **阿里巴巴普惠体**（子集 base64 内嵌，约 1.67 MB） | `rpt-fontface` | `build/make_font_css.py` → **`build/block_font.css`** | 最前（document 顺序无关，先读 `@font-face` 更顺） |
| 堆叠文本分块 + **宣纸墨金表格** + 宣纸背景层 | `rpt-blockstyle` | `build/_patch_blockstyle.py`（CSS 源 = **`build/block_style.css`**，⚠️ **不要放回 `report_theme.css`**，会被并发会话整个重写） | ⚠️ **必须排在「可读性版式」之前** |
| **`**`→`<b>` + 数字列标注 + essence 分块 + 背景层注入**（⭐ 会整块被删，发完必复查 md5） | `rpt-blockscript` | `build/block_style.js` | 同一份注入产物，紧随 style |
| 正文可读性版式 | `rpt-txtstyle` | `build/_patch_txtstyle.py`（支持"已有该块 ⇒ 整体替换"） | 在后 |

### 1.1 表格终版：**宣纸 · 墨金**（2026-10-19 用户令「学习这个样式改研报的背景和表格，不要动内容」，已上线；整页 md5 `74e16065` → 目录改版后 `b040fb75`）

⚠️ **版式演进史（别走回头路）**：
`大红金块` → `现代细线·无斑马纹`（曾上线 `3359af5d`，用户观感「跟没上样式一样」）
→ `品牌装饰·斑马纹回归`（`112bcca2`）→ `全浅蓝`（`b602084c`）→ `红表头 + 浅蓝身`（`be6b41e9`）
→ **`宣纸 · 墨金`（`c25d3272` 起，现 `74e16065` 含字体/加粗/居中/小数）**。曾短暂试过粉色，未采用。

**设计依据**：用户指定参考稿 `capital-table.html`（中式复古「宣纸 · 墨金」）。
整站底色由**冷蓝**转为**暖纸**（`#f5f1e8`），表头因此**不能再亮红** ——
亮红 `#e43644` 压在米纸上会「跳」出纸面；改为**深酒红四段渐变 + 金色发丝线**，
与纸面构成「朱砂印 + 金线」的关系，同时保留「表头是唯一定位锚点」的功能色地位。

**整站色板（参考稿实测）**：

| 组 | 值 |
|---|---|
| 墨（正/次/辅） | `#14100e` / `#2a2422` / `#4a423e` / `#6b6259` |
| 纸（底/次/卡） | `#f5f1e8` / `#efe9dc` / `#fbf8f2` |
| 朱砂（主/亮/深） | `#8b1a1a` / `#a82020` / `#c0392b` |
| 金（主/亮） | `#a8862c` / `#c9a227` |
| 线（浅/深） | `#d8d0bf` / `#c4b9a3` |
| 涨 / 跌 | `#a82020`（红） / `#2e7d5b`（绿） —— **中式口径：涨红跌绿** |
| 字体 | 标题 serif `"Songti SC","SimSun"`；表头/正文 sans `"PingFang SC"` |

**保留的现代骨架七条**（从第二版继承）：只留横线去竖线 / ~~圆角收在容器靠 `overflow:hidden` 裁~~（**2026-12-07 起全站直角，见 §1.7**）/
`padding:12px 16px` + `line-height:1.72` / 表头字 11.4px + `letter-spacing:.12em` / `white-space:nowrap` /
hover 只改底色不动阴影 / 品牌红交给模块标题条与结论块。

**当前五层装饰**：

| 层 | 内容 | 色值 |
|---|---|---|
| D1 | 表头**行**整行**深酒红四段渐变** + `<th>` 底部**金色发丝线** + 米白字 | `linear-gradient(100deg,#751111 0%,#a82020 42%,#8b1a1a 74%,#6e1414)` / `th` 上 `border-bottom:1px solid rgba(201,162,39,.55)` / 字 `#f7efe1` |
| D2 | 表格容器暖灰描边 + **直角** + 暖调双层投影 | 边框 `rgba(196,185,163,.7)`，圆角 **0**（2026-12-07 全站直角），底 `rgba(251,248,242,.94)` |
| D3 | 首列宣纸渐变 + `700` 墨色 + 左侧 3px 淡朱砂小柱 | `linear-gradient(100deg,rgba(245,241,232,.98),rgba(239,233,220,.88) 62%,rgba(245,241,232,.7))` / `inset 3px 0 0 0 rgba(139,26,26,.3)` / 字 `#14100e` |
| D4 | 斑马纹（半透明米纸 ↔ 纸白） | `rgba(245,241,232,.62)` ↔ `rgba(255,253,248,.92)` |
| D5 | 行分隔线 | `rgba(216,208,191,.65)` |

**列表**：`.card > ul` 变 grid（`gap:10px`），`li` = 宣纸渐变底（`#fdfbf6 → #f9f4e9 52% → #f2ebdb`）
+ 边框 `#ded4bf` + **4px 金→朱砂渐变伪元素左柱**（`#d9b45c → #c9a227 44% → #a82020`）；
渐变做不出 `border` 渐变 ⇒ `border-left:0`、四角全 0（2026-12-07 前是右上 13px）；
列表后那段 `p` 变「小结块」（更深一档底 + 红柱 `#a82020 → #8b1a1a → #c9a227`）。

**背景＝四层叠加**（CSS 只能画出两层，另两层在渲染层）：

| 层 | 实现 | 要点 |
|---|---|---|
| ① 底色 + 三团径向柔光 | `body{background-image: radial-gradient(...)×3, linear-gradient(...)}` | `background-attachment: fixed,fixed,fixed,scroll`；**`html` 也要刷 `#f5f1e8`**（`body` 带 `overflow-x:hidden`，滚到底会露 html 底色） |
| ② 网格 | `#rpt-paper .rp-grid`：56px 双线 + 径向遮罩淡出 + `rptGridPulse` 18s | 线色 `rgba(139,26,26,.062)`；遮罩 `-webkit-mask-image` |
| ③ 光球漂移 | 复用页面已有的 `.bg-orbs`，**只换色不改定位** | 四球必须全部换：`#8b1a1a/.055` · `#c9a227/.13` · `#8b1a1a/.045` · `#a8862c/.11`；⚠️ 第 4 颗原是冷蓝 `#00b0f0`，**漏改就是满页唯一的冷色** |
| ④ 尘粒 | 渲染层 `makePaperBg()` 注入 26 颗 `.rp-pt`，随机尺寸/时长/负延迟，`rptRise` 上升 | `#rpt-paper{position:fixed;inset:0;z-index:0;pointer-events:none;contain:layout style paint}` |

⚠️ **`contain:strict` 不能用** —— 它含 size 约束，`fixed + inset:0` 在部分 WebKit 会退化成 0 高度 ⇒ 用 `layout style paint`。

**整站换色器改为可关**：③ 段 `fixGold`（HSL 判定金色 → 保持 L/S 搬到 205° 蓝）在宣纸风里**必须停用** ——
金色此时是主色，搬走会毁掉整个配色。JS 顶部加 `var RETINT = false;`，调用点写
`if (RETINT) fixGold(document.body);`（函数体与 HSL 工具完整保留，将来要换色改回 `true`）。

⚠️⚠️ **每条都要 `background-image:none`**：老规则是 `background:linear-gradient(...)` 简写，
只写 `background:<颜色>` 的话**旧渐变图会留着**（渐变优先级高于底色）—— 漏这条就会看到「改了没生效」。

⚠️⚠️ **三个必踩的坑**：
- **多层 `background-size:100% 3px,100% 100%` 在 `<tr>` 上不按预期生效**（第一层被当 100% 100% 铺满整行）
  ⇒ `<tr>` 上**只画一层背景**最稳，底线走 `inset box-shadow`（box-shadow 不吃渐变）。
  **表头渐变必须画在 `tr:first-child` 上、`<th>` 自身透明** —— 红底若每个 `<th>` 各画一遍
  100° 渐变，四列表会变成四段深浅不一。
- ★★ **金色下边框只能写在 `<th>` 的 `border-bottom`，不能写 `<tr>` 的 `inset box-shadow`**：
  本版 `border-collapse:separate` + `border-spacing:0`，box-shadow 无法跨单元格连成整条线
  ⇒ 每格各画一截，格间留 0.5px 缝，放大看是「虚线」。全表的盒子阴影用来做容器投影即可。
- ★★ **半透明斑马 + 半透明分隔线时，探针必须逐字比整串 `rgba(r, g, b, a)`**：
  本版每个色值都带 alpha，只比前三通道会漏掉「透明度被改」这种回归。
- **任何行级配色叠加前先比特异度**：斑马纹若写 `tr:nth-child(even) > td`（0,2,4）
  会盖掉首列的 `tbody td:first-child`（0,2,3）⇒ 现象是**「隔行颠倒」**（首列底色时有时无）。
  修法：斑马纹写 `td:not(:first-child)` 排除首列，首列升到 `tbody tr > td:first-child`。
- ★★★ **未闭合的 `<style>` 会连带吞掉后面所有 CSS（含本块）**：
  线上曾出现 `<style` 3 个 / `</style>` 1 个，病根是别的块在注释里写了
  `<style id="rpt-txtstyle">` **字面量**而没闭合 ⇒ 浏览器按「第一个 `</style>` 收尾」，
  从那里往后 8.8 万字符（含本块）全被当成第一张表的 CSS。
  症状：`getElementById('rpt-txtstyle')` 返 null **且本块样式永远不生效**。
  `_patch_blockstyle.py` 的 `heal_unclosed_style()` 只在**缺口恰为 1 且能找到
  `rpt-txtstyle` 界标**时补闭合，否则不动（交还对方会话）。

### 1.2 ★★ `**` 星号：渲染层修，**零写库**（2026-10-15）
全库曾有 **1,693 处未渲染的 Markdown 粗体 `**`**（`000762` 1,449 / `600392` 244 / 共 56 个模块；
`002408` 另有 2208 处）—— 页面上**直接显示星号**，是「土」的头号来源。
`build/block_style.js` 在渲染层把 `**文字**` 换成真 `<b>` ⇒ **研报数据一个字不动**。
效果：`<b>` 121 → 837，`**` 残留 0。附带：纯数字单元格打 `is-num` → 右对齐 + `tabular-nums`。
**写新研报时**：内容里的强调直接写 `<b>`，别写 `**`。

★★ **白名单 `SKIP` 绝不能含 `B` / `STRONG`**（2026-10-15 踩死一次）：
研报数据里粗体是**嵌套包裹**的（`<b><p>**…**</p></b>`、整张表被裹进 `<b>`），
`badParent()` 一旦在祖先链上遇到 `<b>` 就整节点跳过 ⇒ **002408 m6 的 104 个星号一个都没换掉**
（此前误判成「数据固有现象」，其实是 bug）。
**诊断法**：遍历含 `**` 的文本节点，打印**祖先链**（`P > B > DIV.card`），一眼看出是谁挡的。
**修法**：`SKIP` 去掉 `B/STRONG` + `convert(txt, plain)` 加参数 ——
父节点已是 `<b>/<strong>` 时 `plain=1`，**只去星号留纯文本**（粗体由外层提供，不再套一层 `<b>`）。

### 1.3 ★ 一句话本质（`.essence`）：长段 → 分块卡片（2026-10-15，已上线 md5 `8f85f2b9`）

用户给两张图：图1 `.essence`「看着太乱」、图2 `.verdict` 是目标版式。
⇒ **通则：遇到「A 太乱，要 B 那种」先判断病根是配色还是结构** —— 这次是**结构**
（一整块 19px/700 白字长段，700+ 字零层次），解法不是调色，是**抄 `.verdict` 的骨架**。

**最终版式**：白底 `#fffdf9` + 顶部 3px 红→金渐变压条（与 `.verdict::before` 同一条）
+ 左侧 4px `#c8102e` 柱 + 直角（2026-12-07 前 14px 圆角）；`.et` 13px 红字 + 红小方柱；
`.ec` 从 **19px/700 白字降到 14.6px/500 深墨 + lh1.98**（长段可读的前提）；
`.ebk:first-child` = 浅粉导语块 + 左红柱（对应 `.vlead`）；
`.ebk + .ebk` = 米底卡片 + **红色圆形序号**（对应 `.vlist>li::before`）。

**渲染层 `splitEssence()`（零写库）**：把 `.ec` 顶层 inline 序列切成 `.ebk`。
- ★ 切点 = **顶层 `<strong>`/`<b>` 的起始位置**。强标记是数据作者自己标的**语义转折点**
  （「而 2025 年…」「这个反差就是…」「可证伪命题是：」「本报告已能回答…」）⇒ 天然边界。
  **绝不按句号硬切** —— 会把「…的央企资源公司：扎布耶盐湖独占 298.5 km²」这类固定搭配拦腰截断。
- ★ **短段合并**（MIN=26 字）：连续强标记会产出碎片段（「西藏矿业是」5 字、「——」），
  规则 = 不足 MIN 且非末段 ⇒ **并入下一段**；末段不足 ⇒ 回并上一段。
  **只拼 DOM 节点，文字必须逐字守恒**（探针要量 `全文字数 == 各块字数之和`）。
- 守卫三条：`data-ebk="1"` 幂等 / 总长 ≥180 字 / 顶层强标记 ≥2 且**顶层只有 inline 标签**
  ⇒ 没容器的**裸 `<b>` 形态**（002408 / 603599 的 essence 没有 `.essence` 容器）自动跳过，不越界。
- ★ **调度顺序**（2026-10-19 终版）：
  `fixBold` → `markNum` → `markTxt` → `splitEssence` → `fixDecimals` → `[fixGold 仅当 RETINT]`
  · `fixBold` 必须最先（`**`→`<b>` 落地后，essence 才有切点）
  · `markTxt` 必须在 `markNum` 之后（靠 `is-num` 排除数字格）
  · `fixDecimals` 必须在 `markTxt` 之后（它会把文本改短，打标要看原文）
  · `fixGold` **默认已关**（`var RETINT = false;` —— 宣纸风里金色是主色，搬色相会毁配色）。

⚠️ **深色 banner 改浅色卡要关三样**：`background-image:none`（老规则是渐变简写，
只写 `background:<色>` 会残留渐变图）、`animation:none`（底色漂移）、
`::after{content:none}`（白色高光扫过）。打印需 `print-color-adjust:exact`。

**实测切分**（`shell.essence` 全长守恒）：000762 → 5 块（104/40/114/306/133）、
600392 → 5 块、601958 → 4 块、603977 / 601118 → 各 2 块。
修后 m6 星号 104 → 0。

**正文字色终版 `#4a423e`（暖墨灰）**（宣纸版，落在 `.card > p:not(.src):not(.muted)`、
`.card > ul > li`、`.logic .lv`），深字 `#14100e`（首列 / 时间轴标题）。
⚠️ 上一版是冷蓝灰 `#4d5f6d`（`#243642` 深字）—— 换宣纸风时**必须一起换**，
否则暖纸底上会浮一层冷色字，整页像拼贴。小标题也是同理：`.card > h3` 由蓝改
`color:#8a5a12` + 米金底 `linear-gradient(120deg,rgba(201,162,39,.13),rgba(201,162,39,.025))`
+ `border-left:3px solid #a8862c`。

选择器边界：
- 列表一律 `.card > ul`（**直接子代**，28 处）；`.grid2` 内 10 处 / `m3 .sh3-ul` 11 处**不碰**
- 表格 `.card table`（后代）；全站 547 张表 / 38 处 `<ul style>` 内联 ⇒ **全要 `!important`**
- 导语块选择器**只能** `.card > .rpt-ops + p`（`p:first-child` 匹配不上）+ 必须 `:not(.muted):not(.src)`
- ★ 覆盖并发会话的硬编码色时**靠重复选择器抬特异度**（`.card.card > h3` = 0,0,2,1）

工具：选色 `_preview_bodycolor.py`（**必须给克隆节点套 `.pv0` 包裹层**，漏了 = 假绿）、
对比出图 `_shot_gray_ba.py` / `_shot_list_ba.py` / `_sheet_list_ba.py` / `_shot_block_ba.py`、
普查 `_scan_lists.py` / `_dump_near_black.py` / `_scan_text_colors.py --paths`。
验收：`probe_blockstyle.py` / `probe_txtstyle.py`（量**计算样式**）。
⚠️ **`probe_blockstyle.py` 要跑 PIL 的脚本请用 venv**：
`$PYV`（系统 `python3` 没 PIL；`$PYV` 见 `SKILL.md` ★ 环境配置）。

★★ **`probe_blockstyle.py` 换配色版要同时改三处**：**期望值常量区 + JS 采集段 + 断言/输出**，
只改常量区 ⇒ 跑出来全红（还会因引用已删常量直接 `NameError`）。

⚠️ 探针**等待时间要 9s**（不是 5s）：模块是**异步**渲染的，
`DOMContentLoaded` 时 `#mods` 已存在但**还是空的**，实测首屏要 3~4 秒才灌进 341 个模块。

⚠️ **三条读数纪律**（写断言前必须知道，否则必误报）：
- **渐变底色下 `getComputedStyle().backgroundColor` 返回透明**（渐变在 `background-image` 上）
  ⇒ 判底色必须看 `background-image`。表头行与首列都是这个情况；
- 半透明阴影读数是 `rgba(45,129,190,.55)` 而非纯 rgb ⇒ 断言匹配 rgb **前三通道**；
- 本站表格是**裸 `<tr><th>`（没有 `<thead>`）** ⇒ 表头只能靠 `tr:first-child`，
  且 `th` 自身必须透明（底色与底线都画在 `tr` 上）⇒ 断言 `th` 的 `background-color` 为透明。
  取「第二列」用 `tb.querySelectorAll('tbody td')[1]`，
  **不能**用 `tbody tr:first-child td` —— 表头那行是 `<tbody>` 第 1 个子元素且用 `<th>`。

⚠️ **环境噪声（不是 bug，别去越界修）**：线上 `<style` 3 个但 `</style>` **只有 2 个** ——
模板自带那个无 id 的 `<style>` 未闭合，把 `rpt-txtstyle` 整块当 CSS 文本吞了
⇒ `getElementById('rpt-txtstyle')` 返回 **null**（探针里 `rpt-txtstyle=0` 属正常），
但样式**仍生效**（被解析进同一张表）。属并发会话的地盘。
★ 但若本块样式也因此**不生效**，就不是噪声了 —— 用 `heal_unclosed_style()` 补上闭合。

★★ **并发会话会整块删掉已上线的 `<style>`/`<script>`**（本项目发生过多次，
最狠一次把 `rpt-blockstyle` + `rpt-blockscript` 全删 ⇒ 页面所有装饰与 `**` 修复一起失效）。
**诊断抓手**：量 `window.__rptBlockApi` —— `undefined` 就说明脚本块不存在或没执行，
**别去查 CSS**（那时 CSS 也是一起没的）。
**每次部署后 / 下次开工第一步都要 `curl` 复查 md5**，光看探针「全绿」不够
（探针只查本块在不在，查不出「谁把它删了」）。

### 1.4 全站字体 = 阿里巴巴普惠体（2026-10-19 用户令「所有字体帮我改成阿里巴巴那个字体」）

**为什么要内嵌而不是外链**：研报是**单文件离线页**（拖进浏览器 / 邮件发 / U 盘拷）。
外链 CDN 一断网就掉回宋体，等于没改。

**为什么要子集化**：普惠体原文件 Regular 4.85 MB + Bold 5.09 MB，base64 后 13 MB，页面直接废掉。
按「全库实际用字 + GB2312 一级常用字」裁到 **4,191 字**后各 **626 KB**，
base64 合计约 **1.67 MB**（页面 2.2 MB → 3.9 MB，实测首屏 1.7 s）。

| 环节 | 做法 |
|---|---|
| 取字 | 原字体走 `api.github.com` 的 `Accept: application/vnd.github.raw`（`raw.githubusercontent.com` 在本机被墙，curl 退 16） |
| 裁字 | `fonttools.subset --text-file=charset.txt --flavor=woff2 --no-hinting` |
| 字符集 | 全库 `build/seed/report_*.json` + 模板 HTML + **GB2312 一级 3,755 字**（兜新研报的生僻人名/地名）→ `build/font/charset.txt`（**能自举**：缺了会自己重建，新研报生僻字多时 `--charset` 强制重算） |
| 生成 | `build/make_font_css.py` → `build/block_font.css`（两个 `@font-face` + 一条全局规则） |
| 注入 | 独立块 **`rpt-fontface`**，`_patch_blockstyle.py` 的 `extract_font_block()` |
| 版本 | `build/font/`（含 charset）与 `block_font.css` **都 `.gitignore`**；换机器 `$PY build/make_font_css.py --fetch` 一条命令搞定（字符集自建，不用手工准备） |

```css
*,*::before,*::after{font-family:"Alibaba PuHuiTi","Alibaba PuHuiTi 3.0",
  "AlibabaPuHuiTi","PingFang SC","Hiragino Sans GB","Microsoft YaHei",
  system-ui,-apple-system,"Segoe UI",sans-serif !important;}
```

★★ **必须 `!important`**：主题里有 4 处 `font-family`（含首列的宋体），
不加就压不住 ⇒ 首列还是宋体、和正文两种字形并排。
★★ **必须单独成块**：`swap()` 对「已存在块」有 `len(old) < 400000` 保护，
1.67 MB 塞进 `rpt-blockstyle` 会让**下一轮注入直接断言失败**。
★★ 代价是**全站没有衬线体了**（首列原本是宋体）。用户要的就是"全部换成阿里"，别再给首列单独留 serif。

### 1.5 加粗 = 亮朱砂；表格一律居中（2026-10-19 同批需求）

**加粗 `#c0392b`**：
```css
#mods b,#mods strong,.card b,.card strong,
.essence b,.essence strong,#verdict b,#verdict strong{color:#c0392b !important;}
#hero b,#hero strong,
.card table tr:first-child > th b,
.card table tr:first-child > th strong{color:inherit !important;}  /* 深底例外 */
```
★ 先试的是 `#8b1a1a`（主朱砂），但**整句加粗时整行读起来像黑字**，实测后换 `#c0392b`。
★ 例外只有两处：页首 `#hero` 横幅与表头行（都是深酒红底）。实测 209 个加粗的宿主容器全浅底。
★ 别用 `body b` 兜底 —— 压不住 `.h-txt b{color:#d0202f}` 这类带类名的规则。

**正文不出现 `★` 强调标记（2026-10-19 用户裁定「全部删掉，只留加粗」）**：

说明：加粗已经承担「重点」，星号是重复表达，而且事实包里习惯按 `★★★ / ★★ / ★` 分三档，
渲染后每段开头都是星号 + 加粗 ⇒ 三档层级反而读不出来（600328 一篇 562 个星、密度 12 个/千字）。

- 事实包 `f_<code>.py` **仍可**写星号当「写稿时的重点草稿」，但成品不许出现；
- 三处闸全走 `build/_strip_star.py` 的 `strip()`：`report_build_v31.build()`（写 seed 前）、
  `build_report_single`（注入前）、`push_reports_v31.push_one()`（写库前）；
- 存量清理：`python build/_strip_star.py --all`（改 seed）/ `--db`（只 PATCH `html` 字段，不整行覆盖）；
- 删除规则很保守：只删 `★+` 与紧跟的一个空白，再把「标签后多余空格」压掉，**不改任何其他字符**，
  所以可以按行 PATCH 回库而不会动到图槽与 `<b>` 配对。

**加粗「只包短语」，不包整句（2026-10-19 用户令「这里有的公司样式不对了」）**：

现象：`核心结论` / `一句话本质` 整段变成朱砂粗体。根因**不是**标签失衡，是**加粗覆盖太长** ——
2026-10-19 这批新稿把整句塞进 `<b>`（单段中位 24—26 字、>40 字占 32%—36%），
而母本 `<b>` 只包 6 字（「宝钛集团」「上交所上市」）；删掉 `★` 之后邻接的粗体块连成一片。

| 指标 | 母本 600456 | 600459 | 本批新稿（已修） |
|---|---|---|---|
| 正文加粗字占比 | 5% | 10% | 5%→**11%** |
| 单个 `<b>` 中位长度 | 6 字 | 8 字 | 24—26 → **8 字** |
| 核心结论 / 一句话本质 | 22% / 23% | 27% / 23% | 92% / 100% → **9% / 7%** |

写法：`<b>` 只给**短语**（名词、数字、判断短句）；`trim()` 的切点优先级 =
`：`（保留冒号）→ `。` → `，/、/；`（标点留给正文）→ `——`；都没有就**只加粗带单位的数字**。
渲染层 `report_build_v31.build()` / `build_report_single` 自动走 `_debold.trim()` + `cap(0.30)`；
存量用 `python build/_debold.py <code> [--db]` —— 只改「粗/不粗」，一个字不动、标签不增删。


**模块 31「一句话结论」与核心结论同构（2026-10-20 用户令「把这个也改成这种样式」）**：

- 结构：`.vbox > .vlead + .vlist > li`（导语浅金底 + 左金柱；卡片 1./2./3. 纯数字序号）；
- 去掉渲染器前置的模板句「一句话结论：估值处于中性区间…营业收入…」，只留真正的结论当导语；
- 只处理「含『一句话结论』且 ≥200 字」的 `<p>`，其余长段落**不**卡片化（全库 448 段长段落，只有这段是结论体）。

**卡片的切点规则（2026-10-20 用户令「把一句话乱拆开」）**：

- 切点必须有**句末标点**（`。！？；：`）打底，前面那个可见字符不是这些就绝不切；
- 段落先拍平 `<p>`，再切；
- 单卡 >170 字只按「加粗深度为 0 的句号」再均分（`_split_long`），不切进 `<b>` 内部；
- 全文 <140 字不切卡；
- 自查：每张卡的首字不能是「的 / 了 / 着 / 过」这类残句。

**不用装饰符号（2026-10-20 用户令）**：

正文里不出现 `★ ☆ 「 」 『 』 【 】`（`●` 除外 —— 它是 ECharts 图例 glyph）。要强调就加粗 + 分级色；`「」` 只是排版噪声，且会与卡片/编号抢视觉。
实现上**不是 CSS 能解决的**（CSS 选不中文本节点里的某两个字符），只能数据层删：
`build/_strip_quote.py`（只删 `「` `」` 两个字符，标签、标点、空格全不动 ⇒ 样式不受影响）；
内层 `『』`、方头括号 `【】` 同样删除（2026-10-20 第二批：用户要求「这些符号全部隐藏」）；`●` 保留（ECharts 图例 glyph）。

**加粗三色分级 + 结论分块（2026-10-19 用户令）**：

用户口径：「要分级，最重要的是红色，其次是蓝色，最后是紫色三种颜色；我之前的样式文字多的是这种
（西藏矿业：导语 + ①②③ 卡片），不是一堆文字堆起来的这种」。

| 级别 | 颜色 | 用法 | 标记 |
|---|---|---|---|
| 一级 | 朱砂 `#c0392b` | 结论、判断、风险、转折（「不是…而是」「已经」「尚未」） | `<b>` / `<strong>`（无类） |
| 二级 | 靛蓝 `#1f5fa8` | 带单位的数字与事实（`3.52 亿元`、`−15.52%`） | `class="hl2"` |
| 三级 | 黛紫 `#6b3fa0` | 专名、短词、产品名 | `class="hl3"` |
| — | 正文墨色 | 其余**取消加粗**（三色之外不再有强调） | 纯文本 |

结构（两条硬约束）：

1. **核心结论**：`.vc` 里必须是 `<p class="vlead">导语</p>` + `<ul class="vlist"><li>…</li></ul>`；
   CSS 计数器画序号 —— **当前是「1. 2. 3.」朱砂纯数字**（2026-10-20 用户令「改成 123 那个」，此前的红底白字圆形徽章已弃用）。
2. **一句话本质**：`.essence > .et + .ec`，`ec` 内**不许有 `<p>` 等块级子节点** ——
   页面 `splitEssence()` 只在纯 inline 序列上切卡，见到块级就放弃（实测 000962 因此一直不切）。
3. 每张卡的**第一处强调强制一级红**（`promote_blocks()`）—— 否则会出现「整卡没有红」的反层级。

实现：`build/_debold.py` 的 `shell_fmt()`（cap → card_inline → paint_numbers → grade → promote_blocks）
与 `essence_fmt()`；CSS 在 `block_style.css` / `report_theme.css` 的「加粗三色分级」段。
★ 离线单文件已在 `build_report_single.py` 里注入 `block_style.css + .js`，与线上同一套观感。

#### ★★ 三色是「类」，所以「编辑器改色」必须按类的规矩来（2026-10-20）

用户报「颜色改不进去，编辑里也获取不到，颜色不一致」，根因就一条：**颜色存在 class 上，不在 style 上**。

| 事实 | 后果 |
|---|---|
| 色规全是 `#mods b.hl2` / `.card b.hl2` / `.essence b.hl2` / `#verdict b.hl2` 这类**页面作用域** | 编辑弹层 `.rte` 一条都不匹配 ⇒ 编辑区整块黑字 |
| `#mods b{color:#c0392b !important}` 是 `!important` | `execCommand('foreColor')` 产的普通内联样式会被压掉 ⇒ 改了不生效 |

因此给编辑器加颜色功能时，三条一起做（实现见 `build/rte_tools.js` / `rte_tools.css`）：

1. **编辑区补同色规则**：`.rte b` / `.rte b.hl2` / `.rte b.hl3` 三色 —— 只作用于编辑弹层，成品页零影响。
2. **改色 = 换类**，不是加样式：选朱砂 → 去掉 `hl2/hl3` 回到裸 `<b>`；选靛蓝 → `class="hl2"`；选黛紫 → `class="hl3"`。
3. **三色之外的任意色**才包 `span[data-c]` 并写**行内 `!important`**（行内 important 是唯一能压过样式表 important 的写法；
   底色同理 `span[data-b]`）。点「默认」= 拆 span / 去类，回到裸 `<b>`。

★ 选区纪律：`focus()` 会丢 Range，但**不能无脑还原记忆里的 Range** —— `selectionchange` 是异步的，
旧 Range 会把新选区顶掉，颜色落到「你没选中的那块」。正确写法：当前选区已在框内就不动，不在才回填（`_ensureSel()`）。

**表格居中（横 + 竖，2026-10-19 两轮）**：
```css
#mods .card table th,
#mods .card table td,
#mods .card table tbody tr > td.is-num,
#mods .card table td.is-txt{text-align:center !important;vertical-align:middle !important;}
.card table td.is-num{font-variant-numeric:tabular-nums;/* 只留数位特性，别再写 text-align */ }
```
★★ **必须用 `#mods .card table`（id 计 1 分）**：主题 `report_theme.css` 里有同特异度的
`.card table td{vertical-align:top !important}`，且运行期还会 append 样式表 ⇒ 同特异度必被盖回。
实测：改前 1240 格有 **1066 格 vertical-align=top**；抬到 id 级后 0 格例外。
★★ **垂居中的可见价值在「折行格」**：62 个 ≥60px 的高格里，改前 39 个偏离中心最多 **35.8px**
（旁边一格折三行，短的那格贴顶），改后最大偏差 1.2px。
⚠️ **表格本来就在卡片里水平居中**（实测 card 1060 / table 1010，左右 gap 都是 25px），
用户说的「居中」是**格内文字**，别去改 `margin:0 auto`。

**数字一律两位小数（2026-10-19）**：渲染层 `fixDecimals()`，**零写库**，范围 `td/th`。
带小数点的四舍五入到 2 位（`3.1→3.10`、`1.4333→1.43`、`0.006→0.01`），**纯整数原样不动**（「没有就不加」）。
三个绕过：千分位先剥后补 · 点分串靠 `(?![\d.])` 挡住（否则 `1.2.3`→`1.20.3`）· 4 位年.月（1900~2099）跳过。
正文与脚注 `.src` **不动**：脚注是审计链，`1.4333 亿元 ← 143,333,261.70 元` 不能圆。
实测：全页 1240 格 143 格文本变化，全部是 1 位/3 位小数补/缩到 2 位，0 误伤。

### 1.6 左侧竖排目录 = **现代白玻璃 · 方角 · 每行下划线**（2026-10-20 第七版）

源：**样式** `build/report_theme.css` 的 `nav.toc` 段 ＋ **壳** `deploy/report.template.html` 的 `renderToc()` / `tocSpy()`，
另加一处**全局让位**：`.wrap{max-width:1100px → 1060px}`。
上线 md5 `7c92809c`（上一版 `0b66ff74`、再上一版 `b13fdd8a`），走**三段定点替换**（CSS 段 / renderToc 段 / tocSpy 段）。
★★ **要照着重建 / 抄整段代码，去 `toc-final-source.md`**（CSS 段 + `renderToc()` + `tocSpy()` 三段逐字取自线上快照，含三档断点速查）；本节只讲**规范与坑**。

★★ **七版演进，别走回头路**：
① 亮红实色「太塑料」→ ② 墨玉金箔「还是太丑」→ ③ 纯白玻璃「太素」→ ④ 参考稿壳（136）「不够大」
→ ⑤ 178 宽 + 序号列虚线「像一串横点」→ ⑥ 连续竖线 + hover 光带「竖线不要了」
→ ⑦ **本版**：四角改方、**删掉竖线**、改由**每行标题下的红金渐变下划线**分隔

| 项 | 值 |
|---|---|
| 宽 | **178px**，`left:max(10px,calc(50% - 704px))`，与正文恒定 **10px** 间距 |
| 高 | `max-height:88vh`；**标题 13px / 行高 1.4** / 条目 `padding:10px 12px`、`text-align:center`（**标题居中**）；**序号 15px / 700**，绝对定位在左 11px；`gap:0` |
| 圆角 | **全 0**（卡 / 条目 / 回到顶部按钮都方角） |
| 顶栏 | 金点 7px + `目录` 11px/字距 .16em + `01 / 10` 10px（当前号金 `#b08a1f`） |
| **每行下划线** | `nav.toc a` 的**第一层**背景：`linear-gradient(90deg,朱砂 .80 → 赭红 .62 → 金 .52 → 淡金 .16)`，`size:calc(100% - 24px) 2px`、`position:50% calc(100% - 8px)` —— **2px**、左右各留 12px 对称、**上移 8px**（贴着自己的文字，不贴行底） |
| **hover** | 第二层背景金色光带 `background-size:0% → 100%`（.4s 快出慢收）+ 左侧 3px 金柱（inset 阴影）+ 序号变金放大 1.12；**不再位移** |
| 选中 | 深墨 `#241d19→#15100e` + 暖白字 + 金序号 + 右侧 5px 金点（方角通栏） |
| 底栏 | `阅读进度` + 金百分比 + 3px 进度条 + `↑ 回到顶部` |

★ **字号层次：序号必须比标题大**（2026-10-20 用户令「序号大一点，文字小一点」）——
序号 15px/700、标题 13px/500，一眼就能顺着 01→10 数下去；两者**拉开 2px 以上**才有层次。
1427 断点同步收成 **标题 12 / 序号 13**，胶囊展开回全卡时标题 13、**序号 15**（与主档一致，别写成 14 / 10）。
★★ 胶囊**展开态**那条 `nav.toc:hover a::before` 最容易漏：留在 10px 就比 13px 的标题还小，层次整个反转
（2026-10-20 修过一次，原来 10px/12px 时看不出，序号放大到 15px 后一眼就露馅）。
探针按「`numSize == 15px`、`aFontSize == 13px`、且 序号 > 标题、且**媒体块内展开态也含 15px**」四条一起断言。

★★ **`.wrap` 1100 → 1060 是 ⑤ 版做的唯一全局改动**（为目录多借 40px，之后沿用）。
正文内容宽 1060 → 1020（-3.8%）；实测全页 **43 张表格 0 张溢出**，`probe_blockstyle.py` 全绿。
⚠️ 若以后还想把目录做得更宽，**别再加宽目录**——先算 `left = 正文左缘 − 间距 − 宽度`，否则会压住正文。

★★ **下划线的三个坑**：
① **必须写两层背景 + 两条 `background-size`**：hover 只改第二层宽度，第一层钉死 `calc(100% - 24px) 2px`；
   写成单层或给 `background-size:100% 100%` 会把下划线拉成整块灰底（模拟 hover 时踩过）。
② 线**左右对称**（`position:50% calc(100% - 8px)`、`size:calc(100% - 24px) 2px`）—— 文字居中后不要再按「文字起点 34px」
   去偏移，否则一边长一边短；1427 断点 padding 收成 8 ⇒ 那里对应 `calc(100% - 16px)`。
   ★★ 线贴到行底（`100%`）会与**下一行选中深墨块的顶边贴死**，看着像被压掉一截 ⇒ 必须上移 8px，
   既贴着自己文字又在下面留 6px 呼吸。
   ⚠️ 选中项原来写 `padding-right:23px` 给金点让位，会破坏居中，已一并去掉（金点在右 10px，4 字标题碰不到）。
③ **最后一条不画线**（`a:last-of-type{background-image:none}`）：下面紧接「阅读进度」区已有分隔线，会成双线。
   胶囊态（≤1360）与手机底部条也要 `background-image:none`，否则只剩序号时变一串短横。

★ **竖线已整体下线**（用户令「竖线不要了」），`--tc-lt/--tc-lh/--tc-step` 三个几何变量一并删除。
  历史教训留档、别再试：4/9px 小段＝一串横点；24px 段＝一列断横；`mask-image` 是唯一能做出「整条红→金」的写法。

★ **hover 为什么写 `background-size` 而不是换底色**：换底色是「瞬间跳变」，`background-size:0→100%` 才有「光带推开」的动感；
配 `cubic-bezier(.22,.8,.36,1)`（前段快、尾段收）。⚠️ `a.on` 用 `background` 简写会重置 `background-size`，
必须显式再写 `background-size:100% 100%`，否则选中项 hover 时会被撑歪。

★ **目录条目不要写 `title`**（用户令：「那个悬浮的投资核心不要」）——浏览器原生提示条会在 hover 时弹出一条
黑底模块名横在列表上，比条目本身还显眼；截断一律靠 CSS `ellipsis`，不要用 `title` 兜底。

★ 断点三档：`≥1428px` 178 宽 → `1361~1427px` 回退 136（`left:calc(50% - 656px)`，下划线起点 30px）
→ `≤1360px` 序号胶囊（无下划线，悬停展开回 178 并恢复）。

**验收脚本（可复跑）**：`python build/_toc5_mk.py`（生成 `_work/p5.html` + 严格超集自检）
→ `python build/_toc5_probe.py _work/p5.html`（34 项：方角 / 下划线双层 / 竖线已移除 / 字号层次 / 胶囊展开字号 / 三档断点 / tocSpy 读数 / 43 表溢出）
→ `python build/_toc5_shot.py`（1440 特写 / hover 模拟 / 1200 胶囊 / 390 横排）。
⚠️ 探针量条目背景时**必须挑非 `.on` 的条目**：第一条默认选中，深墨是单层背景，拿它测会四条断言全假红。
⚠️ headless 里别依赖 `scroll` 事件派发（`--virtual-time-budget` 下时有时无），**直接调 `tocSpy()` 再读**；
   也**不能真 hover**，只能「读规则在不在位」＋「把 :hover 终值写进探针副本」两种办法看观感。
⚠️ `/tmp` 会被会话清空（工作文件一律放 `_work/`），`live.html` 每次改版前重新 `curl` 一份（md5 对齐线上再动手）。

### 1.7 ★ 全站直角（2026-12-07，线上 md5 `d00eea4c`）

用户令：「整个研报里的全改直角」→「图表里面的也改成直角」。**除了圆，全部 0**。
分两轮：**第一轮 CSS**（盒子）→ **第二轮图表 + SVG**（画出来的东西）。

| 项 | 规范 |
|---|---|
| 所有 CSS `border-radius` | **0**（卡片 / 表格容器 / KPI 小卡 / 标签 / 按钮 / 图表容器 / hero / 操作条 / 目录 / 折叠块…） |
| 图表系列 `itemStyle.borderRadius` | **0**（柱头 / 横向条 / 饼块 / 逐项色那批） |
| 内联 SVG `<rect rx>` | **0**（股权结构图、流程图等） |
| 唯一例外 | **真圆**：CSS `50%`（圆点 / 圆环 / 环形图 / 时间轴节点 / 光斑，实测 44 个）与 SVG 里「宽高相等且 `rx*2 ≥ 宽`」的 rect |

#### 1.7.1 第一轮：CSS 盒子（84 + 50 + 19 处）

| 位置 | 处数 | 说明 |
|---|---|---|
| `build/report_theme.css` | 84 | 主体：卡 / 表 / KPI / hero / 徽标 / 各模块专属块 |
| `deploy/report.template.html` | 50 | 壳：`.rbar` 操作条全家、`.rbtn`、`.rsel`、目录、页脚 |
| `build/block_style.css` | 19 | 注入层的「半边圆」（`0 13px 13px 0`、`13px 0 0 13px`） |
| 内联兜底（见下） | — | 种子数据与图表 tooltip 把圆角写在内联 `style` 里，CSS 选择器碰不到 |

★★ **兜底规则必须加，否则「全改」是假的**：种子数据里带
`extraCssText:"box-shadow:…;border-radius:10px;padding:8px 12px;"`（ECharts tooltip）、
`<i style="…;border-radius:2px;…">`（图例小色条）——这些是内联样式，改 CSS 没用。
`!important` 能压过内联，所以：

```css
[style*="border-radius"]:not([style*="border-radius:50%"]):not([style*="border-radius: 50%"]){
  border-radius:0 !important;
}
```

★ 两个 `:not()` 都要写：内联串里 `border-radius:50%` 与 `border-radius: 50%`（带空格）都可能出现。

★★ **三个坑**
① 线上页面里**主题 CSS 有两份完全相同的副本**（hero / badge 各命中 2 次），操作条 CSS 只有 1 份
   （模板内联，`block_style` 只覆盖它的颜色）⇒ 写替换脚本时**锚点命中数不能假设为 1**。
② `border-radius:0 13px 13px 0` 这种「半边圆」要**整条**改成 0，只替换第一个数会留下右半边弧。
③ `50%` 千万别压平：金点、时间轴节点、环形图会变成小方块（本次保留 44 个圆形）。

#### 1.7.2 第二轮：图表 + 内联 SVG（改 `beauty()` 与 `render()`）

**柱子 / 饼块**（`deploy/report.template.html` 的 `beauty()`）：

```js
/* bar 分支：原 isTop ? [7,7,0,0] : 0 —— 柱顶 7px 圆头是全站方角的最后一个例外 */
s.itemStyle.borderRadius = 0;
/* pie 分支：原 6 —— 白色描边（扇区间隙）保留，只切角 */
s.itemStyle.borderRadius = 0;
```

★ 顺带撤掉了 `lastStack`（原本只为「堆叠柱只给最上面一条加圆角」而存在，圆角没了它就没用了）。

**逐项圆角**（藏在 `data[i].itemStyle` 里，分支代码碰不到）⇒ `beauty()` **末尾统一扫一遍**：

```js
ser.forEach(function(s2){
  if(!s2 || typeof s2 !== 'object') return;
  if(s2.itemStyle) s2.itemStyle.borderRadius = 0;
  if(s2.label) s2.label.borderRadius = 0;
  var d2 = s2.data || [];
  for(var z = 0; z < d2.length; z++){
    var it2 = d2[z];
    if(!it2 || typeof it2 !== 'object') continue;
    if(it2.itemStyle) it2.itemStyle.borderRadius = 0;
    if(it2.label) it2.label.borderRadius = 0;
  }
});
```

★★ **为什么必须扫末尾而不是逐分支改**：库里到处写着 `borderRadius`——柱顶 `[7,7,0,0]`、
横向条 `[0,4,4,0]`、饼块 `6`、逐项色那批 `[3,3,0,0]`，而**逐项对象是数据带的**，
`beauty()` 的 bar/pie 分支只碰得到系列级。只改分支 = 改不干净（实测还剩 11 处）。

**内联 SVG 的 `rx`**（股权结构图这类图，CSS 的 `border-radius` 完全管不到）：

```js
function sqSvg(){
  var rs = document.querySelectorAll('svg rect[rx], svg rect[ry]');
  for(var i = 0; i < rs.length; i++){
    var el = rs[i];
    var w = parseFloat(el.getAttribute('width'));
    var h = parseFloat(el.getAttribute('height'));
    var rx = parseFloat(el.getAttribute('rx') || el.getAttribute('ry') || '0');
    if(w && h && Math.abs(w - h) < .01 && rx * 2 >= w - .01) continue;   /* 真圆 */
    el.setAttribute('rx', '0');
    el.setAttribute('ry', '0');
  }
}
```

在 `render()` 里 `renderMods();` 之后调用一次（**必须在这个位置**：模块 HTML 是渲染时
才注入的，早于它 DOM 里还没有那些 `<rect>`）。

★★ **两个坑**
① **CSS 管不到 SVG**：`<rect rx="8">` 是**属性**不是样式，`border-radius` 写了也没用。
   上一轮「全站直角」漏的就是这一批——股权结构图的方框与百分比小胶囊全是圆的。
② **别把圆点压成方块**：SVG 图例点常写成 `<rect width="10" height="10" rx="5">`，
   一刀切 `rx=0` 会变成小方块 ⇒ 判据用「宽高相等且 `rx*2 ≥ 宽`」跳过真圆。
③ 种子数据里的 SVG 标记在 JSON 字符串里是 `rx=\"8\"`（转义引号），**别拿正则去改源码**，
   改运行时 DOM 才靠谱。

#### 1.7.3 验收

```bash
python build/_radius_probe.py <html>        # CSS 层：非圆形残留必须 0
python build/_chart_radius_probe.py <html>  # 图表层：系列级 + 逐项 + SVG rx 必须 0
```

`_chart_radius_probe.py` 读的是**渲染后**的 `echarts.getInstanceByDom(el).getOption()`，
不是源码文本——库里改没改到、逐项有没有漏，只有它看得见。
真库数据要验，把线上 `report.html` 存到 `_work/`、起 `http.server` 从 `127.0.0.1` 打开
（`file://` 会被 CORS 挡住取不到库数据，只能读到内嵌种子，读数是假的）。

`probe_blockstyle.py` 里的 `EXP_RADIUS`（表格容器 12 → **0**）与 `EXP_LI_RADIUS_R`（列表 13 → **0**）已同步。

⚠️ 以后新写模块：**不要写 `border-radius`、不要写 `rx`**，写了也会被兜底压平，不如一开始就不写。


### 1.8 ★ 来源脚注默认收起（2026-12-07，线上 md5 `5fa0e0d4`）

用户令：「帮我把所有的来源全部收起来，默认收起，点击可以展开显示」。

**改在渲染层，不改库**：`<p class="src"><b>来源：</b>…</p>` 是**库里的正文**（000792 共 38 段），
逐份去改等于把历史报告全重写一遍；`btFoldSrc()` 在 `render()` 里 `renderMods()` **之后**跑一遍，
现存 11 份 + 以后新做的每一份都自动生效。

```js
/* 折成两段：开关 + 正文 */
p.innerHTML = '<span class="src-t">来源</span><span class="src-b">：正文…</span>';
p.setAttribute('data-fold', '1');      /* 已折标记（幂等，重复调用不套娃） */
p.setAttribute('data-open', '0');      /* 默认收起 */
p.setAttribute('role', 'button');
p.setAttribute('tabindex', '0');
p.setAttribute('aria-expanded', 'false');
```

| 态 | 显示 | 样式 |
|---|---|---|
| 收起（默认） | `▸ 来源` | `.src-t` 朱砂 `#8b1a1a` + 1px 虚线底边；`::before` 三角 `▸` |
| hover | `▸ 来源` 变亮红 | 三角转金、下划线加深 |
| 展开 | `▾ 来源：iFinD 年度财务报表（合并口径，单位：亿元）。` | 三角翻成 `▾`，`.src-b` 由 `display:none` → `inline` |

**只折「来源」类 —— 这是最容易做错的一处**

`p.src` 不只放来源，**口径说明、权益乘数公式、评分说明、填写说明、免责声明都用它**。
一律折掉等于把口径和免责声明藏起来，读者再也找不到。判据只用开头三个字：

```js
var pre = /^\s*(?:<b[^>]*>\s*)?((?:数据|资料|图表)?来源)\s*[：:]\s*(?:<\/b>)?/.exec(html);
if(!pre) continue;          /* 不是「来源」类 ⇒ 原样留着 */
```

实测 000792：38 个 `p.src` → **折 30 / 留 8**（口径 ×5、权益乘数、评分说明、免责声明）。

★★ **折叠只改 `display`，正文一个字不删**：DOM 里仍在，复制、检索、`Ctrl+F`、打印都还在。
打印另加一条，别让 PDF 丢来源：

```css
@media print{
  .src[data-fold="1"] .src-b{display:inline !important;}
  .src[data-fold="1"] .src-t::before{content:none !important;}
}
```

★ 方角：`.src-t` 不写 `border-radius`（全站直角，§1.7 / #101）；
★ 不给 `p` 加 `title` —— 会弹浏览器原生黑底提示条（2026-10-20 目录条目踩过，#86）。

**验收**：`python build/_srcfold_probe.py _work/ax1.html 000792`（八项）
① 有来源被折 ② 默认展开数 = 0 ③ 每个都折对且 computed `display:none`
④ 正文仍在（`kept == folded`）⑤ 非来源类误折 = 0 ⑥ 点击展开 ⑦ 再点收回 ⑧ `aria-expanded` 同步

---

### 1.9 ★ 三色强调条：红 / 蓝 / 紫（2026-12-07，线上 md5 `2a39a123`）

用户令：「@image#1 这种方框左边都加个红色/蓝色/紫色条用于突出显示；
@image#3 这种渐变色也都改成红/蓝/紫，突出条分开用，协调整体色彩」。

**两件事，一件是加法、一件是减法**

| 动作 | 对象 | 原来 | 现在 |
|---|---|---|---|
| 加 | 页首 KPI 八格 `#kpis > .stat` | 无左条 | `::before` 4px 纯色条 |
| 减 | 7 处渐变左条 | 金→红 / 红→金 渐变 | 同一条纯色 |

渐变条清单（**只换 `background`，位置/宽度/动画原样不动**）：
`.card > ul > li::before`（4px，金→红）、`.card > ul + p::before`（4px，红→金）、
`.dcards .dcard::before`（3px，金→暗红）、`.hist .h-card::before`（3px，红→红）、
`.sc-total::after`（4px，金→透明）、`.peer-wrap::before`（4px，红→金→红）、
`.grid2.gr-stack > .gr-txt::before`（3px，红→金）、`.essence .et::before`（4×13px，红→金）。

**配色（与「宣纸·墨金」同族深色，压得住米纸又不抢正文）**

```css
:root{ --acc-r:#a82020; --acc-b:#1f4e79; --acc-p:#5c3a6e; --acc:var(--acc-r); }
```

红 `#a82020` 与表头深酒红**同源**（不是另起一个红），蓝 `#1f4e79` 靛、紫 `#5c3a6e` 黛。
★ 别用亮蓝/亮紫：米纸底上会「跳出纸面」，与 §1.1 的暖纸口径打架。

**「分开用」= 容器级轮转，不是随机撒**

| 容器 | 规则 | 效果 |
|---|---|---|
| `#kpis > .stat` | `nth-child(3n+1/3n+2/3n)` 三色轮转 | 八格成对角波：R B P R / B P R B |
| `.dcards .dcard` | 同上 | 一排小卡 R B P R |
| `#mods > .card` | 按模块序号定 `--acc`，**卡内所有条同色** | 一个模块一种身份色，扫页面能靠颜色认模块 |

```css
#mods > .card{--acc:var(--acc-r);}
#mods > .card:nth-child(3n+2){--acc:var(--acc-b);}
#mods > .card:nth-child(3n){--acc:var(--acc-p);}
```

★★ **模块内的条必须同色，不能一行一个彩虹**：`.card > ul > li` 动辄 6 条，
逐条轮转会让整页变成彩带。轮转只放在「成排的同类卡」（KPI / dcards）上。

★ 特异度：`.dcards .dcard:nth-child(3n+2)::before` 是 (0,3,0)，压得住原 `.dcards .dcard::before` (0,2,0)，
不需要像 §1.7 那样重复类名；但**必须带 `!important`** —— 原规则写在 `block_style.css` 里带 `!important`。

★ 位置：这段**追加在 `build/block_style.css` 末尾**（该文件是页面里最后一个含模块样式的块），
不要再放进 `report_theme.css`（位置在它之前，会被 `rpt-blockstyle` 压回去）。
线上定点注入用 `<style id="rpt-accent">` 插在 `</head>` 前，只发 `report.html` 一个文件。

★ **这段只准存在一份**：2026-12-07 我先把它注入成独立 `<style id="rpt-accent">`，
紧接着另一个会话从 `build/block_style.css` 重 build，同一段规则被烘进了
`rpt-blockstyle`（并在其后加了 ⑧ 要点卡，复用 `--acc-r/b/p` + 补 `--acc-g:#3f6b4a` 松绿）。
两份完全相同的规则不影响渲染，但会让后续 grep 找不准源 ⇒ 已删掉注入的那份，
**以 `rpt-blockstyle` 里那份为唯一源**。以后再加规则只改源文件、别再注入独立块。

**验收**：`python build/_acc_probe.py 000792`
判据：竖条总数 > 0、`background-image` 全为 `none`、颜色集合含三种。
实测 000792 / 600456 均 **35 根、渐变 0 根、三色齐**（R10/B16/P9 与 R8/B14/P13）。

★ 同时要改 `probe_blockstyle.py` 的 C 项断言（原来写「期望 linear-gradient 蓝色柱」）：
换成 `li_pf_bgcolor ∈ EXP_ACC` 且 `li_pf_bgimage === 'none'`，并补采 `li_pf_bgcolor` 字段。
—— 这正是该文件开头那句「换配色要三处一起改（常量区 / JS 采集段 / 断言）」的又一次实例。

---

### 1.10 ★ 清爽色系「雪白 · 朱」（2026-12-07，线上 md5 `155c4c74`）

用户令：「整个研报页面黄色的全改成奶白色系；@image#2 这种渐变的暗红色改成红色，
整体色系帮我选清爽色系，让人一眼看上去就很清爽舒服那种」。

**这是全站换色，不是局部调色** —— 686 处颜色替换 + 1 个运行时兜底函数。

#### 1.10.1 色板对照（旧 → 新）

| 角色 | 旧 | 新 | 说明 |
|---|---|---|---|
| 纸底 | `#fcfcfc → #f0efed` 渐变 | `#fdfcfa → #f4f2ec` | 提亮、去灰 |
| 饱和金（装饰条/数字/描边） | `#c9a227` 一族 | **雾蓝 `#5b8ba8`** 一族 | 见下方「为什么不换成奶白」 |
| 浅米黄底（卡底/条纹/高亮块） | `#fdf6dd` 一族 | **奶白 `#fbfaf6`** 一族 | 这才是用户说的「奶白色系」 |
| 暗红渐变（表头/hero/essence/面板头） | 4~3 段深酒红渐变 | **纯朱红 `#c0392b`** | 与正文加粗同源，全站只剩一个红 |
| 洋红 | `#d0202f` | `#c0392b` | 原色偏洋红、艳，改砖红更沉 |
| 图表调色板 | `['#d0202f','#00b0f0','#c9a227','#0b8a5c','#7a5bb5','#e0803a']` | `['#c0392b','#2f7fa6','#5b8ba8','#3f7f5f','#7a5bb5','#c97a4a']` | 前 6 个家族仍互异 |

雾蓝四档（按明度分配，不要乱用）：
`#33586e`（最深，暗金）→ `#3f6b85` → `#4a7a96` → `#5b8ba8`（主）→ `#7aa6c0`（亮金）。

奶白四档：`#fdfcf9`（最浅）→ `#fbfaf6`（主）→ `#f6f4ee` → `#f0ece3`（深米）。

#### 1.10.2 ★ 为什么金色换雾蓝、而不是换成奶白

用户原话是「黄色全改成奶白色系」，但**金色有一半是前景色**（小标题、数字、装饰条、描边）。
把 `#c9a227` 直接改成奶白 `#fbfaf6`，在奶白纸底上等于消失。

所以拆成两件事：
- **背景性质**的浅黄（卡底、条纹、浅金描边底）→ 奶白 ✅ 完全按用户说的做
- **前景性质**的饱和金（条、点、字、边框）→ 雾蓝：同样「不再是黄」，且在奶白底上清晰

这条口径已跟用户确认过效果（截图核对「无肉眼可见金黄」）。

#### 1.10.3 实现：三步替换 + 反向还原自检

脚本 `build/_fresh_theme.py`（收在 `build/` 前的工作副本），对目标文件跑三遍替换：

1. **整段渐变**（46 处）：`linear-gradient(...)` → 纯色。**必须先于单色替换**，
   否则渐变串被拆散成单色、就再也匹配不上整段了。
2. **单色**（480 处）：`#[0-9a-f]{6}` 按三张表（GOLD / CREAM / RED）查。
3. **rgba**（161 处）：只换三色分量、保留 alpha。

★★ **自检：反向还原必须逐字节相同**。这里踩了两个坑，都写进脚本注释了：

```python
# 坑 1：位置基准必须统一为「该步输入文本」的坐标
#   grad 步最初记录了「替换后」的位置（加了 offset），revert 时坐标对不上
# 坑 2：还原必须从前往后、且直接用 pos，不要累积 delta
#   每还原一处，该处长度变化被撤销，后面各处的坐标自动回到输入文本坐标系
#   （从后往前才需要 delta，且方向极易写反）
```

跑法：`python build/_fresh_theme.py <in> <out>`，输出「替换 N 处，反向还原逐字节一致 ✓」。

#### 1.10.4 ★ 库里内联旧色兜底 `btRepaint()`

报告正文存在 PostgREST 库里，个别节点自带 inline style 的旧配色
（实测：`<span style="color:#c9a227;">→</span>`，来自 `report_build_v31.py` 第 509 行的箭头拼接）。
**CSS 改不动内联色** ⇒ 渲染后扫一遍 `[style]` 按色板替换。

```js
function btRepaint(){
  var MAP = {'#c9a227':'#5b8ba8', '#b08a1f':'#4a7a96', '#e6c558':'#7aa6c0',
             '#d0202f':'#c0392b', '#c8102e':'#b32d22', '#a8111f':'#9e2a1f',
             '#a30f24':'#96281e', '#c81a33':'#b8322a', '#e43644':'#d4553f',
             '#8b1a1a':'#9e2a1f', '#fdf6dd':'#fbfaf6', '#f0e6c4':'#f4f1e9',
             '#e0cfae':'#dbe7ee', '#e8d5a2':'#f0ece3'};
  var all = document.querySelectorAll('[style]');
  for(var i = 0; i < all.length; i++){
    var el = all[i], st = el.getAttribute('style') || '', n = st;
    for(var k in MAP){ if(n.toLowerCase().indexOf(k) >= 0) n = n.replace(new RegExp(k,'gi'), MAP[k]); }
    n = n.replace(/rgba\(201,\s*162,\s*39/g,'rgba(91,139,168')
         .replace(/rgba\(230,\s*197,\s*88/g,'rgba(122,166,192')
         .replace(/rgba\(208,\s*32,\s*47/g,'rgba(192,57,43');
    if(n !== st) el.setAttribute('style', n);
  }
}
```

调用点在 `render()` 里、`btFoldSrc();` 之后（`sqSvg()` / `btFoldSrc()` / `btRepaint()` 三条依次）。
★ 只改颜色值、不动其它声明；幂等。

#### 1.10.5 要一起改的源文件（否则下次 build 打回原形）

| 文件 | 替换数 | 备注 |
|---|---|---|
| `build/report_theme.css` | 252 | 主题 |
| `build/block_style.css` | 110 | 模块块（含三色条） |
| `deploy/report.template.html` | 138 | 页面模板 + `btRepaint` |
| `build/report_build_v31.py` | 45 | 图表 series 色 + 那个箭头 span |

★ **三色强调条（§1.9）的 `--acc-r:#a82020` 故意没动**：它是深砖红，与蓝 `#1f4e79`、
紫 `#5c3a6e` 明度更接近；换成亮红 `#c0392b` 会破坏三色平衡。全站两个红（亮红正文/深红条）是**有意分层**。

#### 1.10.6 验收

`python build/_fresh_probe.py <code> [页面]` —— 遍历渲染后全部元素的 computed 色 + 图表系列色，
按 HSV 判「偏暖黄」。判据：
- 色相 18~72、饱和 > 0.18、明度 > 0.25
- **放行**：`v < 0.45 且 s < 0.35`（深褐灰正文文字，不是「黄」）、`v > 0.93 且 s < 0.10`（奶白）

实测 000792（3760 元素）/ 600456（3911 元素）：**偏黄 0 / 渐变停靠点 0 / 图表系列 0**。

回归项同时要跑：`_acc_probe`（35 根三色条、渐变 0）、`_radius_probe`（44 圆 / 0 矩形）、
`_srcfold_probe`（8 项）、`_zeroaxis_probe`（6 张双轴偏差 0）。

### 1.11 ★ 蓝改浅蓝 + 表格红线白底（2026-12-07 第二轮，线上 md5 `9e5e3e45`）

用户令：「蓝色改成浅蓝色，@image#1 表格下边框线这些都换成红色，背景色改成白色」。

三件事，都在上一轮「雪白·朱」的延长线上 —— 上一轮把金换成雾蓝，这一轮把雾蓝**再提亮**成浅蓝。

#### 1.11.1 蓝 → 浅蓝（205 处：hex 143 / rgba 62）

| 角色 | 旧（雾蓝族） | 新（浅蓝族） |
|---|---|---|
| 主色（条/点/链接/圆点/光斑） | `#5b8ba8` | **`#7cb6de`** |
| 亮端（渐变另一端） | `#7aa6c0` | **`#a3d1ee`** |
| 深档 | `#4a7a96` | `#5d9fc9` |
| 更深（卡片 `h3` 标题色） | `#3f6b85` | `#4a8cba` |
| 正文/声明文字 | `#33586e` | `#3a729b` |
| 三色条 `--acc-b` | `#1f4e79`（靛） | **`#5aa7dd`** |
| 图表系列蓝 | `#2f7fa6` | `#5aa9d4` |
| 极浅（底/描边/高亮块） | `#dbe7ee`/`#cde0eb`/`#bed8e5`/`#9dc0d4`/`#8fb6cc` | 各提亮一档 `#e8f4fc`/`#ddeefa`/`#d6e9f6`/`#bfdcf0`/`#b3d5ec` |
| 高亮蓝（`hl2`）/ 文档图标 / 光斑 | `#1f5fa8`/`#2b5fc7`/`#00b0f0` | `#2e8ac9`/`#4a95d9`/`#7fd0f5` |

★ **正文类蓝（`#33586e`）只提到 `#3a729b`，不再往上** —— 13px 声明文字在白底上要 4.5:1 对比度，
`#7cb6de` 只有 2.1:1，正文会糊。**「浅蓝」只对装饰元素生效，文字色要留深度。**
★ `--acc-b` 从 `#1f4e79` 提到 `#5aa7dd` 后，4px 竖条仍可辨（明度 0.87 vs 白底），三色平衡没破。

#### 1.11.2 表格线 → 红，表格底 → 白

| 位置 | 旧 | 新 |
|---|---|---|
| 表格外框 | `rgba(196,199,204,.7)` 冷灰 | `rgba(192,57,43,.42)` |
| 行分隔线 | `rgba(206,209,214,.65)` 冷灰 | `rgba(192,57,43,.32)` |
| 表头下沿 | `rgba(91,139,168,.55)` 雾蓝发丝线 | `rgba(226,104,84,.92)` 亮朱红（深红底上要能看见） |
| 末行上沿（`inset`） | `rgba(91,139,168,.35)` 雾蓝 | `rgba(192,57,43,.32)` |
| 斑马纹 odd/even | `rgba(245,241,232,.62)` / `rgba(255,253,248,.92)` | **都是 `#fff`** |
| 首列（行标签） | 米色三段渐变 | `#fff` |
| hover 行 / 首列 | 米白 | `rgba(192,57,43,.045)`（极淡红） |
| 基础段（打印用） | `#e8e7e5` / `#f2f2f2` / `#fbfbfb→#fdfdfd` | `rgba(192,57,43,.38)` / `.26` / `#fff` |

★ **斑马纹没了，行感全靠红线**：`#fff` + `.32` 红线在 13.6px 字号下够用（截图确认）；
若以后要加深，只动 `.32`，别把 even 行改回灰底（用户明确要「白色」）。
★ **表头下沿不能用同一个 `#c0392b`**：表头本身就是 `#c0392b`，同色等于没有线 ⇒ 用亮一档的 `#e26854`。
★ 顺序：**先改表格（把 `rgba(91,139,168,.35)` 变红），再做全局蓝映射** —— 反了会先把那条末行线染成浅蓝，
后面按蓝值找不到。

#### 1.11.3 纸底 → 近白

| 位置 | 旧 | 新 |
|---|---|---|
| `body` 基础渐变 | `linear-gradient(180deg,#fdfcfa,#f4f2ec)` | `linear-gradient(180deg,#ffffff,#f6f6f8)` |
| `body` 覆盖（生效） | `#faf9f5` + `linear-gradient(...#faf9f5,#f6f4ee...)` | `#fcfcfd` + `linear-gradient(...#ffffff,#fafafb...)` |
| `html` 底色 | `#faf9f5` | `#fcfcfd` |

★ 只改 `body`/`html` 三处渐变，**不碰卡片底**（已是 `#ffffff→#fefefe`）——
否则卡片和纸底同白，卡片就"浮"不起来，只能靠阴影硬撑。
★ `#faf9f5` 这个值还兼作**表头白字色**（`color:#faf9f5`）与 `.fl .fi.k-zip` 底色 ⇒
**不能全局替换**，只定点改 `background-color:` 与渐变里的那几处。

#### 1.11.4 验收与脚本

`build/_blue_red_white.py <src> <dst>` —— 四步（纸底 → 表格 → hex 蓝 → rgba 蓝），
每步独立坐标系、**逐字节反向还原自检**。实测：纸底 4 / 表格 20 / 蓝 205。

★★ **反向还原的坐标系**（连踩两次）：
- 一次性 `pat.sub` 记录的是**替换前**位置，替换变长后失效；
- 逐条 `find` 顺序替换，不同 `old` 会落在不同坐标系（第 2 条可能命中第 1 条匹配点**之前**）；
- 正解：**一次性扫描 + 构建输出时累计 `cur`**，记录的是最终文本坐标，从后往前还原成立。
- `hex` 组新旧都是 7 字符（长度不变）才能与其它组共用坐标系；`rgba` 会变长，必须**单独成步**。

回归：`_fresh_probe` 偏黄 0、`_acc_probe` 35 根（蓝变 `rgb(90,167,221)`）、`_radius_probe` 44 圆/0 矩形、
`_srcfold_probe` 8 项、`_zeroaxis_probe` 6 张偏差 0。

★★ **`_acc_probe.py` 有个藏了很久的 bug**：`PAGE` 写 `_acc_probe.html`，`url` 却拼 `probe.html`
⇒ 浏览器读的是**另一个脚本留下的旧文件**，读数永远是上一版。已修成 `os.path.basename(PAGE)`。
教训：探针"数字没变"时先怀疑它读错了文件，别急着改页面。

### 1.12 ★ 蓝收成宝蓝 + 首屏 kicker 改金（2026-12-07 第三轮，线上 md5 `d5b74bf6`）

用户令：「@image#1 改成这个蓝色；@image#2 这里的蓝色改成金色」。
图 1 是股东结构环图，蓝 `#4084ca`；图 2 是首屏红横幅，那行 `EQUITY RESEARCH` 小字是浅蓝 `#a3d1ee`。
⇒ 全站蓝从上一轮的浅蓝 `#7cb6de` **收深到宝蓝 `#4084ca`**，只有 hero kicker 单独改金。

#### 1.12.1 蓝 → 宝蓝（hex 132 / rgba 57）

| 角色 | 旧（浅蓝族） | 新（宝蓝族） |
|---|---|---|
| 主色（条/点/图标/装饰） | `#7cb6de` | **`#4084ca`** |
| 浅档（浅底/要点块标题/渐变亮端） | `#a3d1ee` | `#8fbde8` |
| 深档（边框/英文小标/小标题柱） | `#5d9fc9` | `#3d7cbe` |
| 更深（卡片 `h3` 标题色） | `#4a8cba` | `#2f6da8` |
| 正文/声明（13px） | `#3a729b` | `#2a5f96` |
| 三色条 `--acc-b` | `#5aa7dd` | **`#4084ca`** |
| 图表系列蓝 | `#5aa9d4` | `#4084ca` |
| 残留青蓝（光球/旧图） | `#7fd0f5` | `#5b9bd5` |
| 极浅档 | `#bfdcf0`/`#e8f4fc`/`#ddeefa`/`#d6e9f6` | `#b3d2ee`/`#e4effa`/`#d8e9fa`/`#cfe3f7` |

★ **层次不能压平**：`#4084ca` 白底对比 4.0:1，只够 16px 粗体；`h3` 标题与 13px 正文必须再深一档
（`#2f6da8` 5.4:1 / `#2a5f96` 7:1），否则"清爽"变成"发灰"。
★ rgba 三元组同步：`(124,182,222)→(64,132,202)`、`(163,209,238)→(143,189,232)`、
`(93,159,201)→(61,124,190)`、`(160,197,232)→(64,132,202)`。**变长必须单独成步。**

#### 1.12.2 首屏 kicker → 金 `#f2d18c`

`header.hero .kicker` 是红底上的 13px 加粗小字，浅蓝改**暖金 `#f2d18c`**（对比 3.7:1，字母间距 2px 够读），
`text-shadow` 同步从 `rgba(163,209,238,.45)` 改 `rgba(242,209,140,.42)`。

★ **只改 hero 的 kicker**：`.essence .et` 同为 `#a3d1ee`，但它在**浅底**上，金会糊 ⇒ 必须留在蓝族。
★ 红底上要"金"就得亮：`#c9a227` 这类饱和金对比只有 2.4:1，等于看不清。

#### 1.12.3 图表侧三处定点（★ 顺序不能反）

1. `btRetint()` 蓝族三档 → `#7fb2e0` / `#4084ca` / `#2a5f96`（含注释里的色值）
2. `BT_MAP` 蓝族行 → `'#7fd0f5':'#4084ca', '#4a90d9':'#4084ca', '#215f9e':'#2a5f96', '#4a8cba':'#2f6da8'`
3. `BT.pal` → `['#c0392b','#5b9bd5','#4084ca','#0b8a5c','#7a5bb5','#0e7490']`
   （第 2 色青蓝改浅宝蓝、第 6 色橙 `#e0803a` 改深青，否则偏黄探针永远报警）

★★ **必须"先定点、后全局 hex 映射"**：`btRetint` 的"主档"如果跟着全局映射走，
会被写成 `#5b9bd5`（浅宝蓝），与 `pal` 第 2 色撞色，图表两系列同色。

#### 1.12.4 ★ 补齐第 18 轮漏掉的图表金色

第 18 轮「黄色全改奶白」只改了 CSS 层。**图表系列色走 `btRetint()`，而金色在那里的分支是
「原样保留」（`return h`）** ⇒ 全站图表仍有金线金柱：ROE、管理费用、资产负债率、WACC、毛利柱
（`#c9a227` / `#d9a05a` / `#c8791a` 一族）。补一个金族分支：

```js
if(S >= 0.35 && H >= 30 && H <= 62){   /* 金族（历史暖黄）→ 宝蓝 */
  if(L >= 0.68) return '#8fbde8';
  if(L >= 0.42) return '#4084ca';
  return '#2a5f96';
}
```
放在红族 `if(redish)` 之后、蓝族 `if(blueish)` 之前（色相区间不重叠，位置只为可读）。

#### 1.12.5 探针两个真 bug（这次才暴露）

1. **`_fresh_probe.py` 的 `hsv()` 只解析 `rgb()/rgba()`，不认 `#rrggbb`** ——
   而 ECharts `getOption()` 返回的系列色**全是 hex** ⇒ 图表整块从来没被检测过，
   "偏黄 0"是假绿。必须补 hex 分支（含 `#rgb` 三位简写）。
2. **只判 `itemStyle.color` 是否字符串** —— 柱状图/面积图用的是渐变对象
   （`{colorStops:[...]}`），不是字符串 ⇒ 同样漏检。改成**递归收集**对象里所有颜色字符串。

★ 教训：**探针报"0"先证明它能报"非 0"**（拿一个已知偏黄的元素试一次）。
和上一轮 `_acc_probe` 读错文件是同一类错误 —— 工具本身没被验证过。

#### 1.12.6 顺手修一个无效声明

`.card table tr:first-child` 里 `background-image:#c0392b !important;` 是**非法值**（纯色不能给
background-image），浏览器直接丢弃。视觉靠 `background-color` 撑着没错，但写法留隐患
（别处的渐变底图会盖上来）⇒ 改 `background-image:none !important;`。
`probe_blockstyle` 的期望值也一并从「宣纸·墨金」更新到第 19 轮口径（朱红表头/红线/全白斑马）。

#### 1.12.7 验收与脚本

`build/_blue_royal.py`（线上→新文件）+ `build/_sync_src_royal.py [--go]`（回写三个源文件）。
实测：kicker 2 / baddecl 1 / js 10 / hex 132 / rgba 57，逐字节反向还原通过。

回归全绿：偏黄 0/0/0（000792 3760 元素、600456 4208 元素）、三色条 35 根（蓝 `rgb(64,132,202)`）、
直角 44 圆 / 0 矩形、来源折叠 8 项、0 轴 6 张偏差 0、`probe_blockstyle` 两模块全绿。

### 1.13 ★ 背景改纯白 + 表格右框取消 / 下框加粗浅红（2026-12-07 第四轮，线上 md5 `a7b9417d`）

用户令：「研报这个背景色改成单纯白色；所有表格右边框取消，下边框加粗，颜色用浅红色」。

#### 1.13.1 「背景不白」有四个来源，缺一个都不行

| # | 来源 | 原值 | 处理 |
|---|---|---|---|
| a | `html` / `body` 底色 | `#fcfcfd`（冷调近白） | → `#ffffff` |
| b | `body` 四层 `background-image` | 含 `rgba(64,132,202,.10)` 蓝光斑 | → `background-image:none` |
| c | `#rpt-paper` 固定层 | 56px 网格 + 柔光 + 暗角 + 26 颗浮尘 | → `display:none` |
| d | `.bg-orbs` 四个 `blur(60px)` 光球 | 红/蓝各二 | → `display:none` |

★ **只改 a、b 会剩网格和光球；只改 c、d 会剩 `#fcfcfd` 冷调底**。
用户截图里右下角那团淡蓝就是 b 里第三层 `radial-gradient(… rgba(64,132,202,.10) …)`。
★ 用 `display:none` 关层而不是删节点 —— 回滚只改一行。

#### 1.13.2 卡片必须同步转纯白

`.card` 原来是奶白渐变 `linear-gradient(180deg,rgba(253,251,246,.97),rgba(251,248,242,.94))`。
**奶白卡压在纯白纸上会像贴纸** ⇒ 一并改 `#fff`，边框从 `rgba(196,199,204,.55)` 提到 `.85` 补回分层。
`#verdict` 同色系同处理；`.rbar` 顶部工具条从奶白玻璃 `rgba(251,248,242,.94)` 改白玻璃 `rgba(255,255,255,.96)`
（否则纯白页顶会留一条奶油胶带）。

★ 剩余暖白（`.stat` 的 `rgba(253,251,246,.98)`、`#fdfcf9` 之类）**不要一起刷白** ——
它们是内容强调块，全白会让层次彻底消失。

#### 1.13.3 表格：右框取消 / 下框 2px 浅红 `#eba9a2`

- **右边框只有一条**：表格容器自己的 `border`。**单元格本来就没有 `border-right`** ——
  截图里那条竖线是容器右边框，不是分隔线。所以只需 `border-right:none !important`。
- 行分隔线：`1px rgba(192,57,43,.32)`（≈ `#ebc0bb`，很淡）→ **`2px solid #eba9a2`**
- 表头下沿：`1px rgba(226,104,84,.92)` → **`2px solid #eba9a2`**（跟同一口径）
- 容器三边：`1px solid #eba9a2`，底边 **2px**
- ★ **末行必须去掉 inset 补线**：原来末行 `border-bottom:none` + `box-shadow:inset 0 1px 0 0 rgba(192,57,43,.32)`，
  容器已有 2px 底框 ⇒ 会叠成双线。改成 `box-shadow:none`（首列的 `inset 3px 0 0 0` 红柱要留）。
- 主题层（`.card` 之外的表格）同步：`table{border:1px solid #eba9a2;border-right:none;border-bottom:2px solid #eba9a2}`、
  `td{…border-bottom:2px solid #eba9a2}`、`th{border-bottom:2px solid #eba9a2}`。

★ `#eba9a2` 是**实色**不是 rgba —— 2px 下要看清，用半透明会被白底吃掉一半。

#### 1.13.4 ★★ 反向还原：别逐条 `replace`

本轮第一次写成「逐条 `txt.replace(old,new)`，反向按 `new→old` 倒序还原」，**自检直接失败**：
`border-bottom:2px solid #b8322a` 换成 `#eba9a2` 时，会把前面几步刚写进正文的同名产物一起吃掉，
反向 `new→old` 就连带改错别处（报错位置离真正的冲突点很远，很难看出因果）。

**正解＝一次性扫描 + 记录最终坐标**（和 §1.9 同一条纪律）：

```python
ordered = sorted(range(len(PAIRS)), key=lambda i: -len(PAIRS[i][0]))  # 长串优先
pat = re.compile('|'.join(re.escape(PAIRS[i][0]) for i in ordered))
out, recs, last, cur = [], [], 0, 0
for m in pat.finditer(src):
    idx, rep = lookup[m.group(0)]
    out.append(src[last:m.start()])
    recs.append((cur + (m.start() - last), m.group(0), rep))   # ★ 记的是**输出**坐标
    out.append(rep)
    cur += (m.start() - last) + len(rep)
    last = m.end()
```

还原时 `for pos, old, new in reversed(recs)`，先断言 `txt[pos:pos+len(new)] == new` 再替换。
**前提：所有 `old` 在原文里都存在**（本轮的都成立，先验一遍再跑）。

#### 1.13.5 探针同步

`probe_blockstyle` 新增 `out.tbl_br = cs(tb,'border-right-width')` + 断言 `0px` ——
把「右边框取消」这条用户令钉成回归项，别只靠肉眼。
期望值：`EXP_LINE='rgb(235, 169, 162)'`；th/td 的 `border-bottom` 断言宽度 `2px`、容器上边框 `1px`。

#### 1.13.6 验收与脚本

`build/_white_lightred.py`（线上 → 新文件，16 条 × 19 处）+ `build/_sync_src_white.py [--go]`
（block_style.css 12 条 / report_theme.css 4 条，按 `old` 是否存在于该文件自动分派）。

实测：背景 7 条 + 表格 9 条；`#fcfcfd`/`.42`/`.32`/`.38`/`.26`/`#b8322a` 全 0；`#eba9a2` 13 处。
回归全绿：偏黄 0/0/0（3760 元素）、三色条 35 根（蓝 `rgb(64,132,202)`）、直角 44 圆 / 0 矩形、
来源折叠 8 项、0 轴 6 张偏差 0、blockstyle 两模块全绿。

---

### 1.14 ★ 暖白纸底 + 徽标金框 + 表格线深红 + 股东卡色条 + 卡片去框（2026-12-07 第五轮，线上 md5 `926a6c2d`）

用户令（六条，来自六张截图）：

> ① 纸底色改成这个颜色（暖白块 `#f9f8f4`）② 这个边框改成金色（首屏徽标）③ 表格下边线改成这个红色
> （环图国资扇区 `#bd152b`）④ 股东结构里面的卡片也要做左边的色条，股权特点解读这块内容也做成卡片条的形式
> ⑤ 研报的这个大的边框线去掉

#### 1.14.1 纸底：纯白 → 暖白 `#f9f8f4`

第 21 轮把纸底刷成纯白（`#ffffff`），这一轮又调回暖白。**只改 `html` / `body` 两处**，
卡片继续 `#ffffff` —— 白卡压暖白纸，层次自己就出来了，不需要边框辅助。

```css
html{background-color:#f9f8f4 !important;}
body{background-color:#f9f8f4 !important;background-image:none !important;}
```

★ **`html` 与 `body` 必须同色**：`body` 带 `overflow-x:hidden`，长页滚到底时露出来的是 `html` 的底色。
只刷一边 ⇒ 页面尾部出现一条白边断层。

#### 1.14.2 首屏徽标边框：浅蓝 → 金

`.badge` 原边框 `rgba(143,189,232,.55)`（半透明浅蓝）。**在红横幅上叠出来的实际颜色是灰紫 `#ae8b9a`**
—— 直接采样截图会以为那是「粉灰」，别被误导。

```css
.badge{ ... border:1px solid rgba(242,209,140,.80); ... }
```

`.80` 而不是实色：保留原设计的半透明质感 + `backdrop-filter:blur(4px)`，
在 `#bd3f31` 红底上呈现香槟金 `#e7b178` 左右。

#### 1.14.3 表格线：浅红 `#eba9a2` → 深红 `#bd152b`

`#bd152b` 取自股东结构环图国资扇区（原图 `#b91027`~`#c82238` 渐变的中位）。

**必须一次全换**（`report.html` 13 处 / `report_theme.css` 4 处）：

| 位置 | 改法 |
|---|---|
| 容器三边 | `border:1px solid #bd152b` + `border-right:none` + `border-bottom:2px solid #bd152b` |
| 表头下沿 | `.card table tr:first-child>th{border-bottom:2px solid #bd152b}` |
| 行分隔 | `.card table td{border-bottom:2px solid #bd152b}` |

★ 只换行线、留容器浅红 ⇒ 同一个表格出现两种红，比原来的浅红更难看。

#### 1.14.4 股东结构：卡片左色条 + 解读改卡片条

```css
.sh3-leg .it{border:1px solid #e8e7e5;border-left:3px solid #c0392b; ...}
.sh3-leg .it:nth-child(2){border-left-color:#2f6fb5;}     /* 其他流通股东 */
.sh3-stats .it{border:1px solid #e8e7e5;border-left:3px solid #c0392b; ...}
.sh3-stats .it.gold{...;border-color:#f4f1e9;border-left-color:#2f6da8;}
/* 股权特点解读：去圆点，每条独立成卡 */
.sh3-ul{list-style:none;margin:10px 0 0;padding:0;font-size:13px;line-height:1.72;}
.sh3-ul li{background:linear-gradient(160deg,#fff,#fcfcfc);border:1px solid #e8e7e5;
  border-left:3px solid #c0392b;border-radius:0;padding:9px 13px;margin-bottom:8px;}
```

★★ **`.it.gold` 的 `border-color` 会把左边条一起覆盖** —— 必须补一行 `border-left-color`
（顺序不能反，`border-left-color` 要写在 `border-color` 之后，或用 `border-left` 简写重设）。
色条颜色跟语义走，不轮转：国资红、其他流通蓝、gold 格（蓝字）蓝。

#### 1.14.5 卡片大边框去掉 —— **有两处，漏一处等于没改**

```css
/* ① 主题原始定义 */
.card{ border:none; border-radius:0; padding:22px 24px; margin-bottom:20px; }

/* ② 第 21 轮补的覆盖块（这条才是截图里那条 #cdcfd3 的「画框」） */
.card{ background:#ffffff !important; background-image:none !important; border:none !important; }
```

`rgba(196,199,204,.85)` 叠白底 = `#c6c9cd`，与用户截图里的 `#cdcfd3` 对得上。

★ 去掉边框后**只留 `box-shadow`** 做轻浮起：
`0 1px 2px rgba(20,16,14,.04), 0 14px 34px -22px rgba(20,16,14,.18)`。
不要用「半透明白框」替代 —— 在暖纸底上会变成一圈脏边。

#### 1.14.6 排查：截图看着「还有框」时先跑 computed-style

改完 `.card{border:none}` 截图仍像有框，**别急着再加规则**。写个探针读 `getComputedStyle`：

```
data-probe=[{"bw":"0px","bc":"rgb(33, 31, 34)","bl":"0px","bg":"rgb(255,255,255)"}]
```

`bw=0px` 就说明边框真没了，看到的是 `box-shadow` + 暖纸底对比形成的视觉边界。
放大到 4 倍看像素，也能确认中间是米色→白色的直接过渡，没有灰线。

#### 1.14.7 验收

- 探针 `probe_blockstyle.py` 的 `EXP_LINE` 改 `'rgb(189, 21, 43)'`（`#bd152b`），
  th/td 的 `border-bottom` 仍断言 `2px`、容器 `1px`、右边框 `0px` —— 全绿。
- 线上两次 `no-cache` 回读 md5 一致（`926a6c2d`）。
- 视觉核对四点：纸底米白 / 徽标金框 / 表格深红 / 卡片无框；股东结构看左色条与解读卡条。


### 1.15 ★ 表格去左边框 · 全站阿里巴巴字体 · KPI 间距 · kv 色条 · 评分三色（2026-12-07 第六轮，线上 md5 `070f1f47`）

用户令（六条）：

> ① 表格左边框细的红色线条去掉 ② 研报所有字体改成阿里巴巴字体 ③ KPI 下面那块留得和上面一样宽，别紧贴
> ④ 这里的卡片也加突出线条 ⑤ 蓝色块小一点、有点溢出 ⑥ 评分 <60 绿 · >68 红 · 60~68 蓝

#### 1.15.1 表格左边框：两处 border + 一处 inset

```css
/* 通用 table{} 与 .card table{} 各一句，都要补 */
border:1px solid #bd152b; border-left:none; border-right:none; border-bottom:2px solid #bd152b;

/* 首列那条浅粉带（容易被当成「没改干净」） */
.card table tbody tr > td:first-child{
  box-shadow:none !important;   /* 原 inset 3px 0 0 0 rgba(139,26,26,.3) */
}
```

★ 只去 `border-left` 不去 inset ⇒ 表格左边还是一条 3px 浅粉带，和深红 1px 并排看着更脏。
★ 行线左端会「悬空」（没有左框收口），这是正常的 —— 用户要的就是这个干净效果。

#### 1.15.2 字体：`*` 的 `!important` 压不住高特异性

```css
/* 全局（3967 行，特异性 0） */
*,*::before,*::after{font-family:"Alibaba PuHuiTi",… !important;}

/* 但这两条特异性更高，各自带 !important，全局那条压不住 ↓ */
.card table tr:first-child > th{ … font-family:"PingFang SC",… !important; }   /* 表头 */
.card table tbody tr > td:first-child{ … font-family:"Songti SC",… !important; } /* 首列宋体 */
```

改法：把这两处的 font-family 换成 `"Alibaba PuHuiTi","PingFang SC",…` 打头。

★ 排查口径：`getComputedStyle(el).fontFamily.split(',')[0]` 必须是 `"Alibaba PuHuiTi"`。
页面里另有 2 处 `monospace`（`.rtxt` 编辑框、`.rpt-vbox pre` 预览），**只在编辑弹层，不进成品页**，不用动。

#### 1.15.3 KPI 八格与下方卡片的间距

`.grid4` 没有下边距 ⇒ KPI 八格紧贴下一张卡（用户截图 2 位置明显窄于 1 位置）。

```css
#kpis{margin:0 0 20px;}   /* 与 .card 的 margin-bottom:20px 对齐 */
```

#### 1.15.4 `.kv` 小卡加左色条

```css
.kv{…; border-left:3px solid var(--acc-r);}
.kv:nth-child(3n+2){border-left-color:var(--acc-b);}
.kv:nth-child(3n){border-left-color:var(--acc-p);}
```

与 `#kpis > .stat::before` 同一套三色（`--acc-r/#a82020`、`--acc-b/#4084ca`、`--acc-p/#5c3a6e`）。

#### 1.15.5 `.gauge-badge` 收小

环 168px、`::before` inset 13px ⇒ 内圈 142px。原 badge `font-size:12.5 / padding:4px 15px / letter-spacing:1`
实测宽 ~100px，视觉上顶到环。改 `11px / 3px 9px / .4px` ⇒ 74px，留出两侧余量。

#### 1.15.6 评分三色（核心）

规则：**< 60 绿 · 60~68 蓝 · > 68 红**。

```js
var SC_COLORS = {
  low:  { c:'#2f8f5b', c2:'#6fbf90', bg:'rgba(47,143,91,.13)'  },
  mid:  { c:'#2f6da8', c2:'#7cb6de', bg:'rgba(47,109,168,.13)' },
  high: { c:'#c0392b', c2:'#e0684f', bg:'rgba(192,57,43,.12)'  }
};
function scTone(v){ if(v<60) return SC_COLORS.low; if(v>68) return SC_COLORS.high; return SC_COLORS.mid; }
```

一处定义、四处生效：

| 位置 | 写法 |
|---|---|
| 环形刻度 `.gauge` | `conic-gradient(c 0 X%, bg X% 100%)` |
| 环内数字 `.gauge-num` | `backgroundImage = linear-gradient(180deg,c2,c)` |
| 环内徽标 `.gauge-badge` | `backgroundImage = linear-gradient(135deg,c,c2)` |
| 总分条 `.tn` / `.tt` | 数字同渐变；评级框 `borderColor/color = c` |

★★ **绝对不能用 `style.background` 简写**：它会重置 `background-clip:text` 为 `border-box`，
而 `.gauge-num` / `.sc-total .tn` 正是靠 `-webkit-text-fill-color:transparent` + `background-clip:text` 做渐变字的
⇒ 渐变铺满整块、文字全透明，环中间变成一个**白方块**（本轮实测踩中）。只能写 `style.backgroundImage`。

★ 剩余弧的底色用各档自己的 `bg`，不要沿用 `#f6e6e9` 浅粉 —— 绿档会拖一条粉尾巴。

挂载：`scoreLive(box)` 之后 `scPaintAll(box)`（模块渲染完才有点分卡）；再挂 `window.load` 兜一次（异步取库会二次渲染）。
写库路径 `scCopyScore()` 里的 conic-gradient 字符串也要同步用 `scTone`，否则「复制到模块」写回去的还是红色。

#### 1.15.7 验收

- 探针 `probe_blockstyle.py`：新增 `tbl_bl` 断言 `0px`；首列 `firstcol_shadow` 期望从「含 139,26,26」改为 `none`。全绿。
- 三档实测：70.5 红 / 65.4 蓝 / 55.0 绿（把 `.gauge-num` 文本改值后调 `scPaintAll()` 复验）。
- 字体实测：`th_ff` / `td1_ff` / `body_ff` 均为 `"Alibaba PuHuiTi"`。


### 1.16 ★ 表格斑马纹 白↔暖白 · 首列 3px 米色突出条 · 表头 13.2/700（2026-12-07 第七轮，线上 md5 `a997496c`）

用户令（三条）：

> ① 表格颜色改成一行白色一行 `#f9f8f4` ② 表格左边加一个卡片那种突出的线条，也用 `#f9f8f4`，
> 悬浮显示的颜色不改 ③ 表格的标题行字体加大加粗

#### 1.16.1 斑马纹：奇白 / 偶暖白，首列必须跟着走

```css
.card table tbody tr:nth-child(odd)  > td:not(:first-child){background:#fff    !important;}
.card table tbody tr:nth-child(even) > td:not(:first-child){background:#f9f8f4 !important;}
/* ★ 首列单独一条：不加它，首列整列纯白，左边会突出一条白带、和斑马纹错位 */
.card table tbody tr:nth-child(even) > td:first-child{background:#f9f8f4 !important;}
```

特异度：斑马纹 `(0,3,4)` > 首列基础规则 `(0,2,4)`，所以首列那条**必须写 `nth-child(even)` 抬到同档**。

★ 表头是 `tbody` 的第 1 个子元素（没有 `<thead>`），所以**第一条数据行落在 `nth-child(2)` = 偶数 = 暖白**。
若希望首行是白，把奇偶两条对调即可 —— 两种都符合「一行白一行米」。

#### 1.16.2 首列突出条：inset box-shadow，不是 border-left

```css
.card table tbody tr > td:first-child{
  box-shadow:inset 3px 0 0 0 #f9f8f4 !important;
}
```

为什么不写 `border-left:3px solid`：

| 写法 | 后果 |
|---|---|
| `border-left` | `border-collapse:separate` 下每格各加 3px ⇒ 整列右移、与横向行线的交接处出现断口 |
| `inset box-shadow` | 画在格子内部，不占布局、不打断行线，与 `.kv` 的 `border-left:3px` 视觉等价 |

#### 1.16.3 四处红色小柱要一起清（漏一处就闪红线）

| 位置 | 原值 | 现值 |
|---|---|---|
| `tr > td:first-child`（常态） | `rgba(139,26,26,.3)` | `#f9f8f4` |
| `tr:last-child > td:first-child`（末行） | `rgba(139,26,26,.3)` | `#f9f8f4` |
| `tr:first-child:not(:has(> th)) > td:first-child`（无 th 兜底） | `#9e2a1f` | `#f9f8f4` |
| `tr:hover > td:first-child` + 末行 hover | `#9e2a1f` | `#f9f8f4` |

第 24 轮只清了第一条，末行与 hover 两条一直留着 —— 所以「表格左边还有条淡粉带」这类反馈要四处一起查。

#### 1.16.4 hover：只改色条、不改底色

用户令「悬浮显示的颜色不改」⇒ `tr:hover > td{background:rgba(192,57,43,.045)}` 原样保留。
但 hover 时首列柱要从 `#9e2a1f` 收回米色，否则鼠标一过就跳一条深红竖线、和常态断档。

#### 1.16.5 表头：11.4px/600 → 13.2px/700 → 14.8px/700（两轮）

```css
.card table tr:first-child > th{
  font-weight:700 !important; font-size:14.8px !important; letter-spacing:.04em;
}
```

`letter-spacing` 从 `.12em` 收到 `.06em`，二次加大后再收到 `.04em`：字号一放大，原来那点字距会显得松散。
表体 `13.6px`，表头 `14.8px` —— **表头比表体大一档**（13.2px 时几乎等大，用户反馈「再大些」）。
★ 二次加大后已实测全部 43 张表：**零横向溢出**（最宽 972px = 容器宽），`nowrap` 不会撑破卡片。

#### 1.16.6 ★ 米色条在白行上只差 6 个色阶

`#f9f8f4` = `rgb(249,248,244)`，白行 = `rgb(255,255,255)` ⇒ 每通道只差 6~11。
3px 宽度上这个差**肉眼基本不可辨**，在暖白行上更是完全融合。这是「用户指定纸色做线条」的必然结果，
**不是没生效**。判定只能靠探针读 `box-shadow` 字符串：

```
首列 左柱=rgb(249, 248, 244) 3px 0px 0px 0px inset
```

想让它真的「突出」，同色系深一档用 `#ece7db`（差 ~20），或干脆用朱红 `#c0392b`（与卡片色条同族）。

#### 1.16.7 ★★ 源文件漂移：`build/block_style.css` 落后线上四轮

第 21–24 轮都只改 `deploy/report.html` 里那份 `<style id="rpt-blockstyle">`，
`build/block_style.css` 仍停在 `#eba9a2` + 宋体 + 淡红小柱 ⇒ **一旦跑 `_patch_blockstyle.py` 就会把四轮改动全 revert**。

本轮已把页面里的样式块**整块反写回源文件**（选择器零丢失，52955 字节），此后：

> 改 `deploy/report.html` 的 `rpt-blockstyle` 块 ⇒ **必须同时改 `build/block_style.css`**，
> 或改完源再跑一次 `_patch_blockstyle.py` 注入。

自检：`页面块内容 == 源文件内容`（`re.search(r'<style id="rpt-blockstyle"[^>]*>([\s\S]*?)</style>')` 后比字符串）。

#### 1.16.8 验收

- 探针 `probe_blockstyle.py` 新增/更新四条：`row2_bg` 期望 `rgb(249,248,244)`；
  首列 `box-shadow` 必须含 `inset` + `249, 248, 244`；`th_fs` `14.8px`；`th_fw` `700`。
  斑马纹色阶差断言从「允许 0」改为「必须 > 0」。
- 本地与线上各跑一次全绿；线上两次 `no-cache` 回读 md5 `a997496c`。


## 2. 样式注入顺序（改 CSS 前必须知道）


`report_theme.css` 由 `/*__REPORTCSS__*/` 占位符注入，**位置在模板自带样式之前**：

```
/*__REPORTCSS__*/   ← build/report_theme.css 注入在这里（最前）
…模板自带的 .rpt-* 规则…   ← 在后面
⇒ 同特异性时，模板自带的规则赢
```

**要覆盖模板自带样式，`report_theme.css` 里的规则必须更高特异性或加 `!important`。**

### ★★ 两块「不进模板、只能靠 patch 存在」的东西（2026-10-16 固化）

线上 `report.html` 里叠着两块**模板里没有**的内容 —— 只有 `build/_patch_blockstyle.py` 会写：

| 块 | 来源文件 | 内容 |
|---|---|---|
| `<style id="rpt-blockstyle">` | `build/block_style.css` | 模块堆叠文本分块 + 表格「**宣纸 · 墨金**」+ 宣纸背景层 |
| `<script id="rpt-blockscript">` | `build/block_style.js` | Markdown 粗体 / 数字列右对齐 / 长文块分拆 |

⚠️ **直发未补的 `build.py` 产物 ⇒ 两块一起消失**（少 **39 753 字符 / 928 行**），
**12 份研报的表格样式与粗体渲染同时失效，而且页面不报错**（只是全体「没样式」）。

★ 自 **2026-10-16** 起 `build.py` 末尾**自动补**（`patch_blockstyle()`，紧跟 `build_report()`）——
看它打印的「已补 rpt-blockstyle + rpt-blockscript：… md5=64e6ad9a…」；
出现「! blockstyle 注入失败」⇒ **别发布**。手工兜底与「为什么严格超集查不出来」见 `deploy-verify.md` §3。

---

## 3. 研报列表页（`research.html`）的评分块


用户令：「这种显示帮我改成研报里评分那套，加简单介绍包括当年营业收入净利润这些」。

- 卡片底部原来是「verdict 摘要文字」（`.sum`，3 行截断），现换成**评分块 `.scard`**：
  左＝环形总分（`conic-gradient` 外圈 + `::before` 白内圆遮罩，与研报内 `.gauge` 同源）、
  右＝评级胶囊 `.srate`（按档位换色）+ 三行关键财务（营收 / 归母净利 + 同比 / 毛利率·ROE）
- **无评分数据时回落**成原来的摘要文字 ⇒ 老研报不受影响
- ★★ **2026-10-15 三处修正**（用户报「右边两个评分显示不全 / 左边这个不规范」，
  **两个问题两个完全不同的根因，都不是 CSS**）：
  1. **「显示不全」= 关键词精确匹配整格落空**。`kpiOf(r,'营业收入')` 走
     `label.indexOf(...)` 精确匹配，但各研报 label 口径不统一 ——
     老研报写「营业收入（2025）」、**000731 / 000830 写「2026H1 营收」**（只有「营收」两字）
     ⇒ 整格消失（出来 2 格 / 1 格，混在一排 4 格里就是"显示不全"）。
     ⚠️ 顺带发现 **600456（母本）也缺毛利率 / ROE 两格**，只是没人提。
     **修法**：`KPI_KW` **同义词表**（rev / npf / gm / roe 各一组词，**长词必须排前面**）
     + `canonLabel()` 把磁贴标签**强制归一**成四个标准名
     （否则一排卡片上并存三种写法，数值起始位置对不齐）
     + 指标格**恒定 4 格**，缺项渲染 `.kv.na`（虚线浅底 + 淡「—」）⇒ 位置永远对齐。
  2. **「不规范」= 该研报根本没评分，被当成"解析失败"**。m29 **存在 ≠ 已评分** ——
     000762 的 m29 内容里是 `<span class="tn">—</span>` / `<span class="tt">待评分</span>`，
     `parseScoreHtml` 的正则要求数字 ⇒ 匹配不上 ⇒ `return null` ⇒ 卡片回落到 `.sum` 长摘要
     ⇒ **被 `-webkit-line-clamp:3` 拦腰截断**（末行只露上半截）。
     **修法**：识别「无数字但写着待评分」⇒ 返回 `{total:0, rating:'待评分', pending:true}`，
     出**灰环骨架**（`conic-gradient(#e6d5d9 0 100%)` + `—/100` + 「尚未评分」），
     `.scard.pend` 降饱和。★ **不改库、不伪造分数** —— 它确实没评分，那是数据的真实状态。
  3. 两者叠加才像"显示不全"：格数不足 + 长摘要被截 + 灰环退场。
- ★ 探针 `build/probe_research_score.py`（**46 项**，量真实 DOM；`SRC=` 换被测文件）。
  判据：① 有评分卡的格数分布必须是 `{4: N}`；② 四格标签严格等于
  `['营业收入','归母净利','毛利率','ROE']`；③ 值是「—」的格必须带 `na` 类；
  ④ 待评分卡必须 `hasSum=False` + 灰环 + 4 格；⑤ 已评分卡红刻度必须在（防改过头）；
  ⑥ 无 m29 的仍走摘要回落（向后兼容）。
  **正反对照**：修复前字节 → `格数分布 {4:8, 2:1, 1:2}`、**恰好 4 项红**；修复后 → `{4:12}` 全绿。
- ★ **评分不存库、不加冗余列**：前端**并行补拉 m29** 解析
  `fetch(REST + 'wb_report_mods?select=report_id,html&no=eq.29')`，
  用 `parseScoreHtml()` 取 `sc-total` 块里的 `.tn` / `.tt`。
  失败不拖垮列表（内部 catch 成空数组）。**加冗余列必然与 m29 打架。**
- ⚠️ **改 `research.html` 必须同步 `deploy/research.template.html`**；
  `build_research()` 会覆盖产物，**批量替换前先另存 `/tmp`**。

---

## 4. 研报页「📂 公司资料库」（上传 / 查看 / 下载 / 删除）


- 前端入口：`Rpt.files()`
- 对象存储：pgstore 桶 `company-files`（公开读、匿名可写）
- 元数据：`public.wb_company_files`（**只授 SELECT/INSERT/UPDATE，删一律软删**，
  走 RPC `wb_del_company_file`）
- 上传流程：大文件预检（`F_MAX` 80MB）→ 密码门 → **串行**传（才有逐项进度）
- **CSS / DOM / JS 全在模板里**（`deploy/report.template.html`，**不在 `report_theme.css`**）

⚠️ **改这块必须同时发 `report.html`**（`.vpdf/.vhint` 与 `Rpt.closeView/closeFiles` 都在页面里）。
⚠️ 空柜时 `fStat('')` 会剩一圈空红边 ⇒ 靠 `.rpt-fbox .hd .stat:empty{display:none}` 整枚收掉。
⚠️ pgstore 对象**已存在时 POST 返 409，用 PUT 覆盖**；匿名 key **删不掉**对象（DELETE→403）。
⚠️ 验「匿名能不能删对象」不能拿一个**不存在的** key 试（网关先查存在性回 404，走不到 RLS）；
要先传一个一次性对象再拿匿名身份删。
⚠️ 素材规格 `FILES` 是 **Python 单一来源**，注入成 `__FILES__` 给页内 JS，断言读同一份。
⚠️ 探针 `probe_comfiles.py`（86 项；`WB_PW=xxx --full`），截图 `_comfiles_shots.py`。

---

## 5. ★★★ 样式表「腰斩」——一个不报错、只能靠实测才发现的坑（2026-10-15 已上线修）


### 现象
解读块（`.logic`）**点标题展不开**：胶囊从「展开 ▾」变成「收起 ▴」，但正文不出来。
`getComputedStyle(lv).display` 恒为 `none`。**页面不报任何错**，控制台干净。

### 根因
`build/report_theme.css`（**唯一整份注入页面样式表块的源文件**）里一句**注释**写了
带尖括号的标签名：

```css
/* ⚠️ 这里故意不写 color —— 正文色统一由 report.html 里那支独立的
   `<style id="rpt-txtstyle">` 的 `.logic .lv{color:…}` 定 */
```

这段注释被原样注入样式表块后，浏览器处于 RAWTEXT 状态，遇到游离的收表标记
就**提前结束这张样式表**；注释与紧随其后的

```css
.logic.on .lv{ display:block; ... }
```

被当作「表外文本」，**该条规则连同声明块被解析器整体丢弃**（下一条规则起恢复正常）。
巧合的是被丢的正好是「展开态」那一条 ⇒ 表现成「只有折叠块坏、别处都正常」。

### ★★ 最容易走错的一步：别按行数估损害
我一度按「腰斩点之后剩 1080 行 / 占全文 73%」推断**386 条规则全失效**，**是错的**。
CSSOM 实测（`build/probe_cssom_diff.py`）：线上实际解析到 **803** 条、
修复后 **810** 条 ⇒ **真实伤害只有 1 条**。
原因：被截断的 CSS 文本会**另起一张样式表重新解析**，规则并没有整段丢失。
⇒ **受损条数只能用 CSSOM 实测，「行数 / 字节占比」不是判据。**

### 修法 + 守门
1. 该注释改写成**不带尖括号**的说法：「文本色样式块（id=rpt-txtstyle）」。
2. 守门工具 `python3 build/check_raw_tags.py` —— 扫 `report_theme.css` 与各
   `*.template.html` **注释里**的裸 `style` / `script` 标签名（正常开闭标签成对，放过）。
   **正反都验过**：故意写回裸标签 → 报红并指出行号；改回 → 绿。
3. 铁律：**这个文件里绝不允许出现裸的 style / script 标签名**。

### 顺带记牢：`_patch_txtstyle.py` 的取材范围
它只从 `report_theme.css` 的 MARK「模块正文「可读性」版式」**抽到文件末尾**。
⇒ **写在 MARK 之前的 CSS 永远不注入线上**（`build.py` 的产物里有、线上没有）。
本次 `is-txt` 规则我第一次就写在了 MARK 之前（第 1400 行，MARK 在 1452 行），
探针量到「打标成功但 `align` 还是 `start`」才发现，已搬到 `build/block_style.css`。
**判定口诀：改动要上线，先问「这段在不在取材范围内」。**

---

## 6. ★★ 三条「观感类」需求的处置（2026-10-15 用户令，均已上线）


| 用户原话 | 真实情况 | 做法 |
|---|---|---|
| 「这里右边溢出了，一行的文字太多了就还行居中」 | 表**没溢出**（`scrollWidth == clientWidth`）。是长文本折行后**顶到列边缘**的观感 | 渲染层给「中文 ≥14 字」且非数字的格打 `is-txt` → `text-align:center`（`block_style.js` 的 `markTxt`）。**数字格保持右对齐**（要对齐小数点），实测 57 格居中 / 576 格不变 |
| 「1 位置重复了」 | **不是 bug**。模块 23 用 `grid2` 并排两张图（chart4 海绵钛价格 / chart8 全球海绵钛产量），点数都 ≥5 ⇒ 各插一组「3年/5年/10年/全部」；窄屏塌成单列后上下紧贴 | 只加**视觉分隔**：`border-bottom` 淡线 + 组间距。判据：`chart4@N` 与 `chart8@N` 的 toolbar top 完全相同、`St.slots` 无重复 key ⇒ 两组都该在 |
| 「收起展开不显示了」 | 见 §5 样式表腰斩 | 修注释 |

**教训：用户的「观感描述」不等于「技术事实」**。「溢出了」要先量
`scrollWidth/clientWidth`、「重复了」要先查是不是两个真控件 ——
量完再决定「修 bug」还是「改观感」，别照着描述直接改代码。

### 相关探针（可复跑）
`build/probe_three.py`（表溢出 + 长文本居中 + 工具栏重复）·
`build/probe_logic.py`（折叠块 22 项，含打印模式）·
`build/probe_istxt.py`（`markTxt` 判据分流）·
`build/probe_toolbar_dup.py`（工具栏归属）·
`build/probe_cssom_diff.py`（CSSOM 级 A/B）·
`build/probe_style_diff.py`（逐元素 computed style A/B）·
`build/check_raw_tags.py`（裸标签守门）。

---

## 7. ★★★ 表格「右边溢出 + 行高虚高」——判据与修法（2026-10-15 已上线）


### 现象（用户原话）
「这个溢出还是没有解决，而且这个表格行高太高了，**选择换行显示**」
（模块 17「三大募投项目详细对照表」：4 列宽表，标签列逐字竖排、整表顶出卡片右侧）

### ★★ 教训 1：先确认真溢出，别信直觉也不要信旧判据
**旧判据 `t.scrollWidth > t.clientWidth` 会静默漏报。**
表格 box 被容器约束到 1058、内容 min-content 1070 时它能报；
但 box 本身就是 1070（容器 1030）时 `scrollWidth == clientWidth == 1070` ⇒ 报 0。
**正确判据 = 表右边界 vs 含块内容框右边界**（`getBoundingClientRect().right` 减去父级 `paddingRight`）。
工具：**`build/probe_table_fit.py`**（一次量：全表真实溢出 / 格内被裁 / 列宽 / 行高 /
真实文本行数 / 卡片级溢出真凶 / 竖排检测）。

本次实测：表宽 **1003** / 容器 **889** ⇒ **右溢 115px**；表 min-content **979** > 889。

### ★★ 教训 2：行高虚高常常与「内容多」无关
本案 12 行行高 = **(标签字数 + 1) × 24px**，完全线性（9 字 235px / 6 字 165px / 4 字 119px / 3 字 95px）。
根因是 auto 布局按 min-content 分配列宽，把**标签列压到 59px**（作者写的 `.mi-dim{width:150px}` 不生效），
净宽 27px ⇒ 一个汉字一行 ⇒ 标签竖排把行高顶起来。
⇒ **先量「哪一列被压扁 / 哪一格在逐字竖排」，再谈缩字号减 padding**；否则一定治错方向。
判据：`t.querySelectorAll('td')` 用 **Range 的 `getClientRects()` 去重行框**数真实行数
（`td.getBoundingClientRect().height / lineHeight` 量到的是**行高**，不是文本行数，会误报一片）。

### ★★ 教训 3：溢出的推手往往是**表头不能换行**
全局「现代细线风」规则 `.card table th{…white-space:nowrap;}` 特异性 **(0,1,2)**，
压过模块自带的 `.mi-card th{white-space:normal}` **(0,1,1)**
⇒ 长表头各锁一行，单格 max-content 达 278/387/278px ⇒ 表 min-content 979 > 容器 889。
**用户说的「选择换行显示」就是让表头换行**（不是让表格缩字号，也不是改成横向滚动）。

### 修法（4 条，全在 `build/block_style.css`，只 scoped 到 `.mi-card` ⇒ 零副作用）
```css
.card .mi-card > table{table-layout:fixed !important;width:100% !important;max-width:100% !important;}
.card .mi-card > table > thead th:first-child{width:160px !important;}   /* 标签列一行放得下 */
.card .mi-card > table > thead th{white-space:normal !important;line-height:1.45;}  /* 放开表头换行 */
.card .mi-card > table > tbody td{padding-top:9px;padding-bottom:9px;}    /* 12 行省 72px */
@media(max-width:860px){ .card .mi-card > table > thead th:first-child{width:104px !important;} }
```
- `table-layout:fixed` + `width:100%` ⇒ 表宽恒等于容器宽，**没有 min-content 地板**，物理上不可能溢出。
- ⚠️ **固定布局下只有第一行（thead）的宽度生效** ⇒ 列宽必须写在 `th` 上。
  `.mi-dim{width:150px}` 写在 tbody 的 `td` 上，固定布局**不认**——这就是它一直没生效的原因。
- ⚠️ 表头换行**只放开 `.mi-card` 内的表**：其余表格表头（年份「2025E」）靠 nowrap 保持单行是**对的**。
- ⚠️ 只改 `.mi-card > table`（直接子表），不碰 `.mi-sum-box` 里嵌套的表。

### 验收基线（可复跑）
`T-bad=0/43` · 行高合计 **835px**（修前 1702px）· 右溢 **−1px**（修前 115）
· 首列行数 **全 1** · 列宽 **160/242/242/242**（修前 59/278/387/278）
· `is-txt 57 / is-num 576` 不变 · 全量探针零回退 · 000762 换标的 `T-bad=0/46`。

---

## 8. ★ 探针自身的三个坑（写新探针必查，2026-10-15 全踩过）


1. **`?code=` 必须带在「浏览器 URL」上**，不能只带在抓字节的 `urlopen` 上。
   漏了 ⇒ 页面回落硬编码的 `window.RPT_SEED`（600456 母本），600456/000762/600459
   三份测出来**数字一模一样**——看着像"全库一致"，其实是"全是同一份"。
   （`probe_report_mac.py` 是对的，可照抄：`http://127.0.0.1:<port>/report.html?code=<code>`）
2. **headless `--screenshot` 不吃 scroll**：滚到目标再截 = **白图 5888B**。
3. **截图不能 `document.body.innerHTML = 目标`**：目标会**失去 `.card` 祖先**，
   `.card xxx` 这类后代选择器全部不匹配 ⇒ 「修复前 / 修复后」两张图**一模一样**（假象，尺寸 md5 都相同）。
   正解：**沿祖先链向上逐层删掉链外的兄弟节点**（类名层级全保留，目标自然落到页面顶部）。
   ⚠️ 前提：要保留的样式块在 `<head>`（`rpt-blockstyle`/`rpt-blockscript` 都是注入 `</head>` 前的，
   所以安全；若哪天改成注入 body 就会跟着被删）。

### 伴生工具
- **`build/probe_table_fit.py`**（新）：表格溢出/行高/竖排/卡片级溢出真凶，支持
  `RPT_SRC=<file>`、`--win=W,H`、`--shot=<png>`、`--all`、`--key=<标题关键词>`。
- `probe_three.py` 的 `P1-table-overflow` **判据已过时**（见 §7 教训 1），
  量溢出请用 `probe_table_fit.py`。
- `card-overflow`（`probe_report_mac.py`）量的是「卡片 scrollWidth > clientWidth」：
  本案遗留的 `card-overflow=1` 真凶是同模块**时间轴装饰色带**
  `div.mi-tl-era.mi-tl-era-climb`（`left:96.7% + width:10% = 106.7%`），越界 ~6px、肉眼不可见、
  **改动前就在** —— 不是表格问题，别误判。

## 9. ★★ 长表格折叠（10 行 / 每次 +10 / 可收起）—— 2026-10-20 上线

用户令：「表格最多显示十行，多的部分需要点击展开，然后再展开十行不能全部展开，然后也要有收起」。

### 9.1 参数与位置

| 项 | 值 |
|---|---|
| 阈值 | `TBL_FOLD = 10`（≤10 行不动，不加按钮） |
| 步长 | 每次 **+10**；剩余不足 10 时一次放完（否则永远放不完） |
| 按钮 | `展开更多（+N）` + `收起`；到底后「展开更多」**自动隐藏** |
| 文案 | `共 34 行 · 已显示 10 行` |
| 函数 | `deploy/report.template.html` 的 `foldLongTables()`，在 `render()` 里 `renderNotes()` 之后、`renderCharts` 之前 |
| 样式 | `build/block_style.css` 的 `.tbl-fold` / `tbody.tf-rest` |
| 验收 | `build/probe_tablefold.py <code>` |
| 发壳 | 走 `build/_mk_ctype_report.py`（它已包含折叠的注入），**别直发 `build.py` 产物** |

### 9.2 ★★ 为什么用「第二个 tbody」而不是 `style.display:none`

斑马纹是 `tbody tr:nth-child(odd/even) > td` —— 按**原始索引**算。
逐行隐藏后，剩下的行仍占着索引 ⇒ 会出现「连续两行同色」的条纹断裂。

做法：把第 11 行往后的整批 `appendChild` 到一个新的 `tbody.tf-rest`（`display:none`），
两个 tbody **各自从 1 数**；因为步长 10 是偶数，rest 的首行永远落在奇数位，条纹接得上。
展开就 `tb.appendChild(rest.rows[0])` 搬回；收起就倒着搬回 `rest` 头部（`insertBefore(..., rest.firstChild)`），
顺序不会乱（探针 `order-stable` / `order-after-collapse` 双向断言）。

### 9.3 ★ 必须 IIFE 包裹

`paint()` 与两个 `onclick` 都要闭包住「这张表」的 `tb` / `rest`。
直接写在 `for` 循环里，`var` 是函数作用域 ⇒ **所有按钮都指向最后一张表**
（和图表类型切换器踩的是同一个坑，见 `chart-specs.md` §7.4）。

### 9.4 顺带处理

- **打印**：`@media print` 里 `.tbl-fold{display:none}` + `tbody.tf-rest{display:table-row-group}` ——
  纸上不该出现「展开更多」，也不该少几行。
- **插入位置**：`tab.parentNode.insertBefore(bar, tab.nextSibling)` ⇒ 折叠条紧贴表格、
  在 `.src` 来源脚注之前。
- **重绘幂等**：`render()` 会重建 `#mods`，靠 `data-fold` 标记避免同一次渲染里重复处理。

### 9.5 验收读数（2026-10-20 线上 md5 `5013a7bc`）

```
000762（最长表 35 行）
  bars-total=14  vis-initial=10  rest-hidden=ok  rest-n=25
  more-text=展开更多（+10）  vis-after-1=20  step1-ok=ok
  vis-all=35  all-eq-total=ok  more-gone=ok  clicks=2
  less → vis-collapsed=10  rest-back=ok  more-back=ok  order-after-collapse=ok
600961（16 行，测「一次放完」边界）
  more-text=展开更多（+6）  vis-after-1=16  all-eq-total=ok  verdict=OK
```


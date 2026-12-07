---
# ===== 平台必填字段（WorkBuddy 开放平台 / SkillHub 上架用）=====
name: luoshui-report-template
display_name: 洛水研报模版
display_name_en: Luoshui Report Template
description: 洛水研报模版 —— 按「宝钛股份 600456」母本生产 31 模块 / 十节的深度研究报告（单文件离线 HTML），并推送到线上研报库。当用户说「用洛水研报模版帮我写一个 XX 的深度研究报告」「用洛水研报模版做 XX 的研报」「按洛水研报模版写新研报」「补全某只股票的研报」「改研报的某个模块」「改研报图表 / 表格样式」时使用。覆盖取数（iFinD + 发现研报 + 通达信）、组装、渲染、模块级版式统一、写库、上线与验收全流程。需配合随包分发的项目仓库（构建脚本 / 模板 / 种子数据），非独立工具。
description_zh: 洛水研报模版。把一家 A 股公司做成 31 模块 / 十节的单文件离线深度研究报告（母本＝宝钛股份 600456 的线上版，结构逐字复刻）：取数口径 → 组装 → 渲染 → 模块级版式统一 → 数据形状契约 → 写库 → 上线 → 探针验收。触发：「用洛水研报模版帮我写一个 XX 的深度研究报告」「按洛水研报模版写新研报」「用宝钛的模板做 XX 的研报」「补全某只股票的研报」「改研报的某个模块 / 图表 / 表格样式」「把某个模块统一成宝钛那样」。不适用于：非 A 股标的、只想要一段文字结论、没有项目仓库的环境。
description_en: Luoshui Report Template. Produce a 31-module, ten-section single-file offline deep-dive research report on an A-share company, mirroring the reference build (Baoti 600456) structure word for word, end to end — data sourcing, assembly, rendering, per-module layout standards, data-shape contracts, database write-back, deployment and probe-based acceptance. Triggers on phrasings like "write a deep-dive research report with the Luoshui template". Not for non-A-share targets or snippets of prose. Requires the companion project repository (build scripts, templates, seed data); it is not a standalone tool.
version: 1.0.0
author: 洛水
category: 数据分析

# ===== 本地 / 可选字段（平台会忽略，不影响上架）=====
agent_created: true
compatibility: 需配合项目仓库（`build/` 构建脚本 + `deploy/` 模板 + `seed/` 种子数据 + CloudBase 凭据）；Python 3.13+ / Node 20+；上线需 CloudBase CLI；入口见包内 INSTALL.md
---

# 洛水研报模版 · 31 模块深度研究报告生产流水线（宝钛母本）

> 中文名 **洛水研报模版** ｜ 技术标识 `luoshui-report-template` ｜ 用户级 skill，跨项目可用
> 用法：说「**用洛水研报模版帮我写一个 XX 的深度研究报告**」即可启动
> ★ **第一次拿到这个 skill（换机器 / 别人使用）**：先读 **`INSTALL.md`**（安装 + 首次配置），
> 再把下面「★ 环境配置」的变量换成自己机器的；跑一次 `python3 scripts/check_env.py` 可自动体检。

> ★★★ **「写完了」只认一条：`python3 scripts/preflight.py <code>` 退出码 = 0**
> （2026-10-21 用户令「skill 老是出问题，总是少写地图或者 eps」，规则 #97）。
> 这个脚本是**闸门，不是清单** —— 一次查完 **23 项**（`--live` 25 项）：31 模块 / m25 两张地图 / m29 EPS 图 /
> 图槽配对 / m3·m11·m22 规格 / 空系列 / 装饰符号 / **字段 repr 泄漏**（`[{'label': …}]` 印上页面）/ 图表 opt 符号 / seed↔库 同步 / 线上探针，
> **哪项红了直接打印「该跑哪条命令」**。
> ★★ `probe_report_mac` 全绿 **不等于** 完整 —— 它只数槽位，不认「该有的图有没有」；
> 漏掉 `mapcharts` 与 `chart_eps` 时它**照样全绿**，这就是这两件事老是漏的机制性原因。
> 交付前 `preflight <code> --live`；批量核查 `preflight --all`；说「已完成」必须贴判定行。

> ★★★ **同一议题反复修改 ⇒ 只认用户「最后一次确认」的那一版**（2026-10-20 用户令，规则 #82）。
> 动手前先读 `hard-rules.md` 开头的**「裁定台账」**：议题已有终版 ⇒ **直接按终版执行**，不重新权衡、
> 不端出已被否决的方案；用户口径前后矛盾 ⇒ **以时间更晚的那次为准**；每轮修订必须把旧条号标进
> 「已废弃（勿复活）」列。校验：`python3 scripts/check_rules.py`（条号连续 / 台账引用有效 / SKILL 条数一致）。

## 用途

生产**洛水研报模版**格式的深度研究报告：**单文件离线 HTML**，**31 个模块**分属**十节**，
结构、标题、目录一律以**宝钛股份 600456 的线上版为母本逐字复刻**，交付到
`https://liuchaowang.cn/report.html?code=<code>`（数据落 CloudBase PostgreSQL）。

## ★ 当前视觉定稿（2026-10-19 · 改样式前先看这 8 行）

线上 `report.html` md5 `87a493f8`。**只记结论，细节以 `frontend-style.md` 为准**（§1.1 / §1.4 / §1.5 / §1.6）；
**左侧目录要抄整段源码去 `references/toc-final-source.md`**（三段逐字取自线上快照）。

| 项 | 定稿 | 细节 |
|---|---|---|
| 底色 | **暖白纸 `#f9f8f4`**（2026-12-07 五轮：奶白→近白→纯白→暖白；`html`/`body` 同色，卡片仍 `#ffffff` 保持层次）+ 无网格无尘粒（纸纹层已关） | §1.1 / §1.14 / #109 / #110 |
| 圆角 | **全站直角（两轮）**：CSS `border-radius` = 0 + 图表 `itemStyle.borderRadius` = 0（柱头/横向条/饼块/逐项）+ 内联 SVG `<rect rx>` = 0；唯一例外＝真圆（CSS `50%` 44 个、SVG 图例点） | §1.7 / #101 |
| 色系 | **「暖白·朱 · 宝蓝」**：纸底 **暖白 `#f9f8f4`**（五轮：奶白→近白→浅蓝改宝蓝→纯白→暖白）；饱和金 → **宝蓝 `#4084ca`**；暗红渐变 → 纯朱红 `#c0392b`；首屏 kicker 与徽标边框用金 `#f2d18c`；图表调色板同步 | §1.10 / §1.11 / §1.12 / §1.13 / §1.14 / #105 / #107 / #108 / #109 / #110 |
| 表格 | 表头纯朱红白字、**14.8px/700**；左右边框取消、行线与表头下沿 **2px 深红 `#bd152b`**；**斑马纹 白 ↔ 暖白 `#f9f8f4`**；首列 **3px `#f9f8f4` 左色条**（inset shadow，非 border）；hover 底色不变 | §1.13–§1.16 / #109–#112 |
| 卡片 | **无边框**：白卡 + `box-shadow` 直接浮在暖纸底上（五轮去掉「画框」；`.card` 有两处 border 定义，都要清） | §1.14 / #110 |
| 字体 | **全站阿里巴巴普惠体**：`*` + `!important`，但表头/首列两条高特异性规则各自带 `!important` 会盖掉它 ⇒ 那两处必须直接写 Alibaba | §1.15 / #111 |
| 评分色 | **< 60 绿 `#2f8f5b` · 60~68 蓝 `#2f6da8` · > 68 红 `#c0392b`**：环/环内数字/徽标/总分条四处同色（`scTone` + `scPaintAll`） | §1.15 / #111 |
| 股东卡 | 图例卡 / 指标格 / 解读条**统一左色条 3px**：国资朱红、其他流通宝蓝；「股权特点解读」每条独立成卡（去圆点） | §1.14 / #110 |
| 强调条 | **红 `#a82020` / 蓝 `#4084ca` / 紫 `#5c3a6e` 三色纯色条**：KPI 八格加左条、7 处金→红渐变条改纯色；成排的卡三色轮转，模块内同色 | §1.9 / #104 |
| 来源脚注 | **默认收起**：`p.src` 里以「来源」开头的折成 `▸ 来源`，点一下展开（正文不删，打印自动展开）；`口径：`/`评分说明：`/`免责声明：` 不折 | §1.8 / #103 |
| 表头 | **纯朱红 `#c0392b`** + `<th>` **亮朱红下沿 `rgba(226,104,84,.92)`**（2026-12-07 二轮由雾蓝发丝线改红）+ 奶白字 `#faf9f5` | §1.1 / §1.10 / §1.11 |
| 表身 | **纯白底 + 红分隔线**（外框 `rgba(192,57,43,.42)`、行分隔 `.32`、无斑马纹；2026-12-07 二轮由米纸斑马+暖灰线改）+ 首列 `700`；**格内文字横竖都居中** | §1.1 / §1.5 / §1.11 |
| 字体 | **阿里巴巴普惠体 3.0**（子集 base64 内嵌 `rpt-fontface`，1.67 MB，`*` + `!important`） | §1.4 |
| 加粗 | `<b>/<strong>` → **亮朱砂 `#c0392b`**；深底（`#hero` / 表头行）`inherit` | §1.5 |
| 数字 | 表内**两位小数**，整数不加 `.00`；脚注 `.src` 不圆 | §1.5 / #72 |
| 正文 | 暖墨灰 `#4a423e`，深字 `#14100e`（**别再用冷蓝灰 `#4d5f6d`**） | §1.1 |
| 左侧目录 | **现代白玻璃 · 方角 · 每行下划线**：宽 178、**四角全方**、顶栏「● 目录 01/10」、两位序号（**15px/700**，大于标题 13px；胶囊展开同样 15px）+ **无竖线**（每行标题下 **2px 红金渐变**下划线、上移 8px、标题居中）、hover 金带+左侧金柱+序号变金、选中深墨通栏+右金点、底部进度条 + 回到顶部 | §1.6 / #86 |
| 要点卡 | **长段落拆成一条条**：左 4px 竖条 + 4 字标题 + 一句话（≤45 字，必带 1 个数字）；红/蓝/绿/紫按语义分；覆盖全部 ≥150 字段落与顶部核心结论 | §12 / #106 |

⚠️ 三条别踩：`fixGold` 换色器**默认已关**（`RETINT=false`，金色是主色）· 金线只能写 `<th>` 的
`border-bottom`（`<tr>` 的 box-shadow 跨不了单元格）· 换配色必须同步换正文字色。

## ★ 按任务找文档（先看这张表，**只读你要的那一份**）

| 我要做什么 | 读哪份 | 关键节 |
|---|---|---|
| ★★★ **交付前体检**（缺地图 / 缺 EPS / 脏符号 / seed 与库不同步）→ **全绿才算完成** | **`scripts/preflight.py`** | `python3 scripts/preflight.py <code>`（`--live` 加线上探针 · `--all` 扫全库 · `--only-map/--only-eps/--only-star`） |
| **第一次装 / 环境不通 / 换机器** | **`INSTALL.md`**（给人看） | §3 安装 · §4 配置 · §5 自检 · §6 常见问题 |
| **环境体检**（变量 + 项目文件 + 运行时） | **`scripts/check_env.py`** | 直接跑：`python3 scripts/check_env.py` |
| **改完文档后自检**（文件引用 / `§N` 节引用是否失效） | **`scripts/check_refs.py`** | 直接跑：`python3 scripts/check_refs.py` |
| **写一份新研报**（全流程） | **`pipeline.md`** | §1 取数 → §2 组装 → §3 渲染 → §4 版式统一 → §5 写库 → §6 上线 |
| 查「用户的硬性要求」 | **`hard-rules.md`** | 开头**「定稿速查」表** → **「反复修改的收敛纪律 + 裁定台账」** → 七个分组（**112 条**） |
| ★★★ **同一个问题改了几轮，到底以哪版为准 / 别又改回去** | **`hard-rules.md`** | **§反复修改的收敛纪律 + 裁定台账**（规则 #82）；校验 `python3 scripts/check_rules.py` |
| 31 模块 / 十节的结构、编号契约 | **`modules-31.md`** | 全部（很短） |
| ★★ **模块 1 版式不统一 / 要补四格、主营概要、折叠块** | **`module-standards.md`** | **§0 模块 1 标准版式**（规则 #87）；脚本 `build/_std_m1_cards.py` + `_std_m1_sections.py`（纯加法、幂等、单行 PATCH）；体检 `build/_audit_m1.py` |
| **改某个模块的版式**（m3 股东 / m11 双环 / m22 产业链 / m25 地图 / m29 评分 / verdict / 解读块 / 注解） | **`module-standards.md`** | 见各节标题 |
| ★★ **新研报 m29 只有评分表、「EPS 与股价」图不见了** | **`chart-specs.md`** §3.8 + `pipeline.md` §4 | 先 `preflight.py <code> --only-eps` 定位；图不是 build 产出的，靠 `apply_eps_to_11.py` 前插；`probe_report_mac` 全绿也看不出来，只有 `probe_eps11` 会红 |
| ★★ **新研报没有地图 / m25 只有一张 / `mapcharts=0`** | **`module-standards.md`** §8.5 · `pipeline.md` §4 | 先 `preflight.py <code> --only-map` 定位；只重出 m25 再 PATCH（别重跑 build）；补完必须 `_norm_bold` + `_strip_star` |
| **正文出现星号 / 引号 / 括号** | **`hard-rules.md`** #77 | `_strip_star.py`（★☆「」『』【】全删，`●` 保留）|
| ★★★ **页面上印出 `[{'label': '国务院国资委', 'pct': '100%'}]` / `['…']` 这种方括号** | **`module-standards.md` §9.7** + 规则 #98 | 字段是 list / dict 却被 `'%s' %` 裸插值 ⇒ 走 `chain_txt` / `join_txt` / `ul` / `table` 归一；**不许在数据层逐份改格式**（30 份改不完）。判据：`preflight.py`「无 Python repr 泄漏」 |
| ★★ **m3 右侧「股权特点解读」文字太多、把版面压成一堵墙** | **`module-standards.md` §1.1** + 规则 #100 | 首句常显（≈30 字）+ `<details>`「展开全文」，**不做弹窗**；`mkmod3_std.py <code> --write --push --go` |
| ★★ **表头写的是销量、行里却是 PE；或表格右边空一格像残缺** | **`module-standards.md` §9.8** + 规则 #99 | 字段自带 `head` / `title` 就认自带的，列数按行宽自适应；`volprice` / `risk.events` / `fin.prev` 都有**两代口径**；「口径不存在」写 `—`/`n.a.` 不刷 `[MISSING]` |
| **m31「一句话结论」是一整段红字** | **`module-standards.md`** §11 + #79 | `_debold.card_lead()` 自动转「导语 + 编号卡」|
| ★★ **正文「一大段」太多、读不下去 / 要拆成一条条** | **`module-standards.md`** §12 + 规则 #106 | `build/_kp/dump_src.py <code>` → 写 `kp_<code>.json` → `apply_kp.py <code> --go`；**含 SVG 的段落不动**（m3 / m22）；重跑前先从 `_kp/_bak/` 恢复 seed（不幂等） |
| **要「红/蓝/紫」分级 / 结论要分块** | **`frontend-style.md`** §1.5 + 规则 #76 | 结论=导语+编号卡；红>蓝>紫；`build/_debold.py` 的 `shell_fmt()` |
| **整段字变粗 / 一片朱砂** | **`frontend-style.md`** §1.5 + 规则 #75 | 加粗只包短语（单段 ≤40 字）；存量 `python build/_debold.py <code> --db` |
| **新写 / 改产业链全景图（m22 规格坐标）** | **`module-standards.md`** §2 + 规则 #74 | ⚠️ 横幅占 y 12—52，**首节点 y ≥58（惯例 90）**；自检不过会**阻断 `--write/--push`** |
| **往 `data_v31_*.json` 里填数据**（防版式崩） | **`module-standards.md`** | **§9 形状契约（必读）** |
| **改图表**（opt / 渲染层 / 双轴 / 面积 / 时间轴 / **区间按钮**） | **`chart-specs.md`** | §1 渲染层补丁 · §3 模块29 双轴图范式 · **§5 区间按钮组**；双轴 0 轴验收 `build/_zeroaxis_probe.py`（#102） |
| ★ **给图表加「柱 / 线 / 面」切换**（或改它的按钮/记忆/发版方式） | **`chart-specs.md`** | **§7 图表类型切换** · `build/_mk_ctype_report.py` · `build/probe_ctype.py` |
| ★★ **修「图是空白」/「图画错了」** | **`chart-specs.md`** | **§6 空图 vs 错图 · 两道语义闸 · 摘槽位 `drop_chart_slot.py`** |
| ★★ **seed 与库不同步 / 担心「一 push 就退化」** | **`pipeline.md`** | **§5 的「seed ↔ 库 双向纪律」**（含两道自动防线 + 哪些脚本只写库） |
| ★ **定期体检全库 13 份** | **`build/audit_reports.py`** | 直接跑：`python3 audit_reports.py`（一次查 8 类问题） |
| **改表格 / 文字 / 配色 / 字体 / 加粗 / 小数 / 居中** | **`frontend-style.md`** | §1.1 宣纸墨金表格 · §1.4 阿里普惠体内嵌 · §1.5 加粗朱砂 + 横竖居中 + 两位小数 · §7 表格溢出 |
| ★ **长表格太长 / 要折叠**（默认 10 行、每次 +10、可收起） | **`frontend-style.md`** | **§9 长表格折叠** · `build/probe_tablefold.py` |
| ★ **换色系 / 去黄 / 改主色 / 觉得「闷」** | **`frontend-style.md`** §1.10 + 规则 #105 | 三步替换（渐变→单色→rgba）+ **反向还原逐字节自检**；★ 金色不能当奶白用（前景会消失）⇒ 背景→奶白、前景→雾蓝；库里内联旧色靠 `btRepaint()`；验收 `build/_fresh_probe.py`（偏黄必须 0） |
| ★ **背景要纯白 / 表格右边框要去掉 / 下框要粗浅红** | **`frontend-style.md`** §1.13 + 规则 #109 | 背景四个来源全关（底色+body 渐变+`#rpt-paper`+`.bg-orbs`），卡片同步转白；表格右框只有容器那一条；行线 `2px solid #eba9a2`；末行要去 inset 补线；★ 反向还原用「一次性扫描 + 记输出坐标」，别逐条 replace；验收 `build/_white_lightred.py` + `_sync_src_white.py` |
| ★ **蓝再收深成宝蓝 / 首屏小字要金 / 图表里还有黄线黄柱** | **`frontend-style.md`** §1.12 + 规则 #108 | 蓝：`#7cb6de`→`#4084ca`，`h3`/正文再深一档（`#2f6da8`/`#2a5f96`）；kicker 只改 hero 一处；图表金族要在 `btRetint` 补分支（第 18 轮漏的）；★ 探针 `hsv()` 必须支持 hex + 递归 `colorStops`；验收 `build/_blue_royal.py` + `_sync_src_royal.py` |
| ★ **改蓝色 / 觉得蓝太深 / 表格要红线白底** | **`frontend-style.md`** §1.11 + 规则 #107 | 蓝：装饰提亮到 `#7cb6de`、**正文类只到 `#3a729b`**（保 4.5:1）；表格：线改 `rgba(192,57,43,*)`、底全白、表头下沿要**亮一档**；★ 先改表格再改蓝、`#faf9f5` 不可全局替换；验收 `build/_blue_red_white.py` + `_fresh_probe` |
| **改左强调条 / 加色条 / 去渐变** | **`frontend-style.md`** §1.9 + 规则 #104 | 追加在 `build/block_style.css` 末尾（别放 `report_theme.css`）；`#kpis > .stat::before` 加条、7 处渐变条换纯色；验收 `build/_acc_probe.py`（渐变必须 0 根、三色齐） |
| **改来源脚注 / 折叠展开** | **`frontend-style.md`** §1.8 + 规则 #103 | `btFoldSrc()`（`render()` 里 `renderMods()` 之后）+ `report_theme.css` 的 `.src[data-fold]`；验收 `build/_srcfold_probe.py`（默认展开 0、非来源类误折 0） |
| **改圆角 / 全站直角** | **`frontend-style.md`** §1.7 + 规则 #101 | ① CSS 三份逐条改 + 内联兜底；② 图表在 `beauty()` 末尾统一扫（逐项圆角藏在 `data[i]`）；③ SVG 靠 `sqSvg()` 改 `rx`；验收 `build/_radius_probe.py` + `build/_chart_radius_probe.py`（都必须 0） |
| **改左侧竖排目录 / 目录选中态 / 下划线 / hover 动效** | **`frontend-style.md`** §1.6 + 规则 #86；**抄整段代码看 `references/toc-final-source.md`** | 源在 **`build/report_theme.css`** 的 `nav.toc` 段（不在 `block_style.css`）；竖线已下线（别再复活）；每行下划线＝`nav.toc a` 第一层背景（双层 size 不能并成一条）；hover＝第二层 `background-size` 光带；验收 `build/_toc5_mk.py` → `_toc5_probe.py`（34 项）→ `_toc5_shot.py` |
| ★ **换机器后页面字体变成系统字体 / 页面突然变小 1.67 MB** | **`frontend-style.md`** | **§1.4**（`build/font/` 与 `block_font.css` 是 `.gitignore` 派生物 ⇒ 先跑 `build/make_font_css.py --fetch`） |
| **改研报列表页 / 公司资料库** | **`frontend-style.md`** | §3 / §4 |
| **样式改了却不生效** | **`frontend-style.md`** | §5 样式表腰斩 · §2 注入顺序 |
| ★★ **编辑器里改「颜色 / 字号 / 编号」没反应，或编辑区和成品不一致** | **`deploy-verify.md`** | §「编辑器工具栏扩展」**四个坑** + 规则 #80 / #81 · `build/test_rte_tools.py`（改完必跑） |
| **发 `report.html`**（★ **必读**，直发 `build.py` 产物会删掉线上样式块） | **`deploy-verify.md`** | **§3 `_patch_blockstyle.py` 那一段** |
| ★★ **改了渲染层 / 样式 / 模板，要把壳发上去** | **`chart-specs.md` §7.5** + `deploy-verify.md` §3 | `python3 build/_mk_ctype_report.py --base /tmp/live_rpt.html --out /tmp/blkpatch/report2.html` → `probe_ctype.py` / `probe_ctype_db.py` / `probe_tablefold.py` → 发 → 回读 md5 |
| **部署 / 上线 / 防被并发会话覆盖** | **`deploy-verify.md`** | §2 并发防护 · **§3 严格超集** · §6 验收清单 |
| **写 / 改探针** | **`deploy-verify.md`** | §4 探针清单 · §5 无头浏览器纪律 |

> 七份 references 是按**改动场景**拆开的：模块版式 / 图表 / 前端样式 / 要求清单 / 流程与部署 / 结构蓝图。
> 别一次全读 —— 按上表挑，省上下文。

## 何时使用

- **「用洛水研报模版帮我写一个 XX 的深度研究报告」**（标准说法）
- 「按洛水研报模版写新研报」「用我宝钛股份的模板做 XX 的深度研究报告」「按 31 模块模板建档」
- 「给 XX 补全研报数据」「研报的某某模块要改」「把某个模块统一成宝钛那样」
- 「把这张图铺到其他研报」「研报的图表 / 表格样式要改」

## ★ 环境配置（换机器 / 别人首次使用：先改这里）

skill 里**所有命令都用变量写**。把下表几个值换成你自己机器的，后面每个 `bash` 块就能直接照抄；
不改文件、在对话里直接把这几个值告诉我也行。跑 `python3 scripts/check_env.py` 可自动体检并告出缺口。

| 变量 | 含义 | 本机（作者）当前值 |
|---|---|---|
| `PROJ` | 项目根（含 `build/` `deploy/` `deliver/`） | `/Users/luoshui/WorkBuddy/2026-10-10-22-59-27/luoshui` |
| `PY` | 主 Python（跑构建脚本） | `/Users/luoshui/.workbuddy/binaries/python/envs/default/bin/python`（3.9.6）<br>⚠️ **不要用** versions/3.13.12/bin/python3.13 —— 二进制被截成 **0 字节**，跑它**静默返回空输出（rc=0）** |
| `PYV` | 隔离 venv Python（跑探针 / PIL 出图 / fonttools 子集化） | `/Users/luoshui/.workbuddy/binaries/python/envs/default/bin/python`（与 PY 同一个，Pillow / requests / fonttools 都装在这） |
| `TCB` | CloudBase CLI（部署用，需先 `tcb login`） | `/Users/luoshui/.workbuddy/binaries/node/cli-connector-packages/bin/tcb` |
| `ENVID` | 你的 CloudBase 环境 ID | `fdels568-d7g1d8o3y90a80cd7` |
| `DOM` | 你的访问域名 | `liuchaowang.cn` |

> 作者环境的 node：`/Users/luoshui/.workbuddy/binaries/node/versions/22.22.2-6/bin/node`（`node --check` 用）。

### 项目坐标（相对 `$PROJ`）

| 项 | 路径 |
|---|---|
| 构建/生成脚本 | `build/`（**只读复用，不要复制到别处**） |
| 蓝图（唯一真源） | `build/report_template_v31.py` |
| 渲染器 | `build/report_build_v31.py` |
| 种子数据 | `build/seed/{data_v31_<code>.json, report_<code>.json}` |
| 研报页模板 | `deploy/report.template.html` → 产物 `deploy/report.html` |
| **表格/装饰样式源** | **`build/block_style.css`** ＋ **`build/block_style.js`**（注入器 `build/_patch_blockstyle.py`）<br>⚠️ 这是**表格配色 / 观感 / 字体 / 加粗 / 居中 / 小数 / 星号 / essence 分块 / 背景层**的唯一源。`build/report_theme.css` 仍是注入源之一（承载 `rpt-txtstyle` 等），但**它会被并发会话整份重写 ⇒ 别把自己的块放进去** |
| **字体资源**（★ 派生物，`.gitignore`） | `build/font/{apht-regular,apht-bold}.woff2` + `charset.txt` → 生成 `build/block_font.css`（1.67 MB base64）<br>生成器 `build/make_font_css.py`；**新机器 / 目录被清** ⇒ 先 `$PY build/make_font_css.py --fetch` 再注入 |
| 交付物 | `deliver/`（**不要写桌面**） |

## 标准流程（骨架，细节见 `pipeline.md`）

```bash
cd "$PROJ/build"          # $PROJ 见上方「★ 环境配置」

# 0) 换机器 / 首次：字体派生物是 .gitignore 的，缺了会渲染成系统字体
[ -f block_font.css ] || $PY make_font_css.py --fetch   # 下 4.85+5.09 MB 原字体 → 子集 → base64

# 1) 取数落盘：iFinD + 发现研报 MCP → seed/_raw_b1/<code>.<key>.json
#    组装成模板数据源（财务 / 可比 / 行业 / 预测）
$PY batch_assemble.py <code> <名称> <行业> <省份>

# 2) 找齐定性内容（行业 / 下游 / 管理层 / 护城河 / 多空），填进 data_v31_<code>.json
#    取不到的一律 [MISSING]，绝不编造

# 3) 从零渲染 31 模块 → seed/report_<code>.json（自带编号连续 + 图槽配对断言）
$PY report_build_v31.py <code>
#    ★ 重跑 build 会把模块 3 与模块 22 覆盖回默认渲染 —— 所以第 4 步的 --write 必须在它之后

# 4) 模块级版式统一（每份新研报都要逐一过）
$PY mkmod3_std.py <code> --check      # 股东结构（宝钛冻结范例）
$PY mkchain_std.py <code> --check     # 产业链全景图
$PY mkmod11_ring.py --check           # 收入 / 毛利结构 = 左右两个环
$PY verdict_std.py --dry              # 核心结论版式（文字零丢失断言）
# ★ m29「EPS 与股价」双轴图**不在这条链上**（build 不产这个槽）：
#   tdx_kline 周线后复权 → _merge_tdx_code → data_finance → _build_eps_one
#   → _eps_opt.py → apply_eps_to_11.py --go → sync_seed_full
#   漏了它，线上 m29 只剩一张评分表，而 probe_report_mac 照样全绿。
#   完整命令见 pipeline.md §4「模块 29 的 EPS 与股价双轴图」。

# 4b) 线上真字节探针（mac 版）。★ 先拿 600456 跑一遍当基准，确认探针本身没问题，再测新报告：
$PY probe_report_mac.py 600456        # 基准：cards=31 / chartmiss=0 / card-overflow=0
$PY probe_report_mac.py <code>        # 新报告：card-overflow 必须为 0、chartmiss 必须为 0

# 4c) ★★★ 交付闸门（2026-10-21 起强制）：23 项一次查完，红了就按打印出来的命令补
$PY ~/.workbuddy/skills/luoshui-report-template/scripts/preflight.py <code>            # 离线（seed + 库）
$PY ~/.workbuddy/skills/luoshui-report-template/scripts/preflight.py <code> --live     # 再加线上真字节
#     ★ 退出码 0 才可以写库 / 上线 / 说「已完成」；不是 0 ⇒ 它会告诉你缺哪张图、跑哪条命令

# 5) 备份 + 写库 + 回读核对
$PY push_reports_v31.py <code>
```

`report_build_v31.py` 末尾的 `assert` 会拦住编号不连续、图槽无图数据、壳字段缺失
——**红了就是没写完，不要绕过**。

## 六条最容易被忽略的硬性要求

1. **31 模块与十节目录一律照抄宝钛，不可乱改**（模块顺序、标题、目录逐字）。
2. **数字只来自 `data_v31_<code>.json`；取不到写 `[MISSING]`，模型推算标 `[模型输出]`，绝不编造**；
   往 json 里填数据前先读 `module-standards.md` **§9 形状契约**（填错形状会把表撑到几千像素宽）。
   ★ 同一字段**可能同时存在 str / list / dict 三种写法** ⇒ 渲染器必须归一（`chain_txt` / `join_txt` /
   `ul` / `table`），**禁止裸 `'%s' %`**（规则 #98：会把 `[{'label': …}]` 原样印上页面）；
   表头与口径**认字段自带的 `head` / `title`**（规则 #99）。
3. **"研报上线" = 写库**（`wb_reports` / `wb_report_mods` / `wb_report_charts`），不是传 HTML；
   上线顺序**先发 report.html 再写库**，部署**绝不带 `--prune`**。
   ⚠️ 改**核心结论**要写 `shell.verdict`，**不是** `conclusion.verdict`（死字段）——
   推完必须单独回读 `wb_reports.verdict_html` 断言特征词。
4. ★★ **发 `report.html` 优先走「线上字节 + 定点注入」，别直发 `build.py` 产物**
   —— `python3 build/_mk_ctype_report.py --base <线上快照> --out <产物>`。
   理由（2026-10-20 实测）：线上那份 `<style>` 里有 **177 行本机已经没有的内容**
   （`header.hero` 动画 / 8 组 keyframes / `.reveal` 入场），本地 `report_theme.css`
   被并发会话重写过 ⇒ 直发产物会把它们删掉。定点注入只改自己那几处，
   判据「11 个 script/style 块里只有 2 块变、其余 md5 逐字节一致、无块收缩」。
   若确实要发产物，则必须走下面这套「严格超集」五步（`deploy-verify.md` §3）：
   抓线上基线 → 逐 `<script>` 块比 md5（含 `window.RPT_SEED`）→ **CSS 规则级**（线上有·产物没有
   **必须 = 0**）→ 逐元素 computed style（差异全为预期）→ 才发、发完回读 md5 逐字节一致。
   **通过即可直接部署**（「以后都直接上线」已授权加强）。
5. ★ **壳＝三个自有块，缺一个就整块退版**：`rpt-fontface`（阿里普惠体 1.67 MB）+ `rpt-blockstyle`
   （宣纸墨金 / 加粗 / 居中 / 小数）+ `rpt-blockscript`（渲染层）。它们**都不在模板里**，只有
   `build/_patch_blockstyle.py` 会补；发完 `curl` 回读 md5 与产物**逐字节比对**，
   上一版 md5 一变就说明被并发会话盖了（`frontend-style.md` §2）。
6. ★★★ **交付前跑 `scripts/preflight.py`，退出码 0 才叫完成**（规则 #97）。
   23 项一次查完（`--live` 25 项），缺什么它直接给命令；**不要用「我记得补过了」代替**。
   两个最容易漏的项已经做成硬判据：**m25 两张地图**（`mapcharts=2`）与
   **m29 EPS 与股价图**（`chart_eps` 槽 + 图行 + 小节标题三者齐）。

## 交付纪律

- 单文件 HTML、离线可用、落 `deliver/`。
- 构建 → 语法检查（`node --check`）→ `check_raw_tags.py` → 探针全绿 → **严格超集** → 直接上线
  （用户已长期授权）；上线后逐个 URL 验 HTTP 200 + md5 **逐字节一致**；
  抓**线上真字节**回跑探针（`RPT_SRC=/tmp/live.html`）。
- **只改图 / 只改模块 HTML（都在库里）⇒ 不必部署**；只有改**渲染器 / CSS / 模板**才发壳。
- 涉及并发风险时，先读 `deploy-verify.md` §2「并发会话防护」。

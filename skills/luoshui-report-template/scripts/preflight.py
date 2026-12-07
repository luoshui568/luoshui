#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""洛水研报模版 · 交付前体检（preflight）

为什么要有这个脚本
------------------
2026-10-21 用户令：「skill 老是出问题，总是少写地图或者 eps」。
复盘结论：**问题不在文档写得不够细，而在文档只是「提醒」、不是「闸门」** ——
必做项散落在 pipeline / module-standards / chart-specs / hard-rules 四份文件里，
每写一份研报都要靠人记住 12 件事；漏掉 mapcharts 与 chart_eps 这两件时，
`probe_report_mac` **照样全绿**（它只数槽位，不认「该有的图有没有」）。

本脚本就是那道闸门：一条命令列出「还差什么 + 该跑哪条命令」，退出码即判定。

用法
----
    python3 scripts/preflight.py 600866                 # 单份（离线：seed + 库）
    python3 scripts/preflight.py 600866 --live          # 再跑线上探针（慢，约 20 s/份）
    python3 scripts/preflight.py 600866 000731 600876   # 多份
    python3 scripts/preflight.py --all                  # 全库离线扫描（不查库，秒级）
    python3 scripts/preflight.py --all --only-map       # 只看「两张地图」
    python3 scripts/preflight.py --all --only-eps       # 只看「m29 EPS 图」
    python3 scripts/preflight.py --all --only-star      # 只看装饰符号残留

退出码
    0 = 全部通过（可以交付）
    1 = 有 ❌（禁止交付 / 禁止说「已完成」）
    2 = 只有 ⚠️（可交付，但建议看一眼）

判据来源（每一项都不是新发明的标准，而是已有脚本/母本的既有约定）
    · 31 模块 / 图槽配对        → report_build_v31.py 的 assert
    · m25 两张地图              → module-standards.md §8.3 / §8.5
    · m29 EPS 与股价            → chart-specs.md §3.8 / pipeline.md §4
    · 装饰符号                  → hard-rules.md #77（_strip_star）+ _fix_opt_star
    · seed ↔ 库                 → pipeline.md §5「双向纪律」
    · 线上真字节                → deploy-verify.md §4（probe_report_mac / probe_eps11）
"""

import argparse
import io
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_DIR = HERE.parent
SKILL_MD = SKILL_DIR / "SKILL.md"

DEFAULT_PROJ = "/Users/luoshui/WorkBuddy/2026-10-10-22-59-27/luoshui"
DEFAULT_PY = "/Users/luoshui/.workbuddy/binaries/python/envs/default/bin/python"

#: 会被 _strip_star / _fix_opt_star 判成「装饰符号」的字符
MARKS = ("★", "☆", "「", "」", "『", "』", "【", "】")

#: data_v31 顶层键的合格线（低于此值说明是「搬家来的薄文件」，不能重跑 build）
MIN_KEYS = 30

PASS, FAIL, WARN, INFO = "PASS", "FAIL", "WARN", "INFO"
ICON = {PASS: "\u2705", FAIL: "\u274c", WARN: "\u26a0\ufe0f ", INFO: "\u00b7 "}

ROWS = []          # [(group, status, label, detail, fix)]
GROUP = ""


def add(ok, label, detail="", fix="", warn=False, group=None):
    """记一行。ok=True 通过 / False 失败 / None 仅提示。"""
    st = PASS if ok is True else (INFO if ok is None else (WARN if warn else FAIL))
    ROWS.append((group or GROUP, st, label, detail, "" if ok is True else fix))
    return ok is True


def show():
    last = None
    for grp, st, label, detail, fix in ROWS:
        if grp != last:
            print("\n" + grp)
            last = grp
        print("  %s %-30s %s" % (ICON[st], label, detail))
        if fix and st in (FAIL, WARN):
            for ln in fix.strip().splitlines():
                ln = ln.strip()
                if ln.startswith("\u2192"):
                    ln = ln[1:].strip()
                print("        \u2192 " + ln)


# ────────────────────────────────────────────────────────── 配置
def read_skill_vars():
    """从 SKILL.md 的「★ 环境配置」表里读 PROJ / PY（容忍格式微调）。"""
    out = {}
    if not SKILL_MD.exists():
        return out
    try:
        text = SKILL_MD.read_text(encoding="utf-8")
    except Exception:                                        # noqa: BLE001
        return out
    for raw in text.splitlines():
        row = raw.strip()
        if not row.startswith("|"):
            continue
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) < 3:
            continue
        m = re.search(r"`(PROJ|PY)`", cells[0])
        if not m:
            continue
        val = re.findall(r"`([^`]+)`", cells[2])
        if val:
            out.setdefault(m.group(1), val[0])
    return out


def cfg(args):
    v = read_skill_vars()
    proj = args.proj or os.environ.get("PROJ") or v.get("PROJ") or DEFAULT_PROJ
    py = args.py or os.environ.get("PY") or v.get("PY") or DEFAULT_PY
    return os.path.expanduser(proj), os.path.expanduser(py)


# ────────────────────────────────────────────────────────── 读数据
def load_json(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except Exception:                                        # noqa: BLE001
        return None


def seed_files(proj, code):
    base = os.path.join(proj, "build", "seed")
    return (os.path.join(base, "data_v31_%s.json" % code),
            os.path.join(base, "report_%s.json" % code))


def slots_of(html):
    return re.findall(r'data-chart="([^"]+)"', html or "")


def mod_by_no(report, no):
    for m in (report.get("mods") or []):
        if str(m.get("no")) == str(no):
            return m
    return None


def meta(report):
    """seed/report_<code>.json 的形态是 {report:{壳字段}, mods:[], charts:[]}。

    2026-10-21 踩过：一开始直接 `report.get('verdict_html')` ⇒ 永远读空，
    三格壳检查全部假红。**壳字段在 `report['report']` 里**。
    """
    if not report:
        return {}
    inner = report.get("report")
    if isinstance(inner, dict):
        return inner
    return report


def chart_keys(report):
    """seed 里的图表 id 不带 <code>_ 前缀。"""
    out = {}
    for ch in (report.get("charts") or []):
        cid = ch.get("id") or ""
        out[cid] = ch
    return out


def count_marks(text):
    return {c: text.count(c) for c in MARKS if text.count(c)}


# ────────────────────────────────────────────────────────── 库（可选）
class Live(object):
    """只读的库访问；拿不到凭据时所有查询返回 None（体检自动降级为离线档）。"""

    def __init__(self, proj):
        self.base = None
        self.hdr = None
        p = os.path.join(proj, "build", "cloud.json")
        if not os.path.exists(p):
            return
        try:
            c = json.load(io.open(p, encoding="utf-8"))
            self.base = "https://%s.api.tcloudbasegateway.com/v1/rdb/rest/" % c["envId"]
            self.hdr = {"apikey": c["key"], "Authorization": "Bearer " + c["key"],
                        "Accept": "application/json"}
        except Exception:                                    # noqa: BLE001
            self.base = None

    @property
    def ok(self):
        return bool(self.base)

    def get(self, path, tries=3):
        if not self.ok:
            return None
        for i in range(tries):
            try:
                rq = urllib.request.Request(self.base + path, headers=self.hdr)
                with urllib.request.urlopen(rq, timeout=60) as r:
                    raw = r.read().decode("utf-8")
                return json.loads(raw) if raw.strip() else []
            except urllib.error.HTTPError as e:
                if 400 <= e.code < 500:
                    return None
                import time
                time.sleep(2 * (i + 1))
            except Exception:                                # noqa: BLE001
                import time
                time.sleep(2 * (i + 1))
        return None

    def mods(self, code):
        return self.get("wb_report_mods?report_id=eq.%s&select=no,html&order=no.asc" % code)

    def charts(self, code):
        return self.get("wb_report_charts?report_id=eq.%s&select=id,name,opt&order=seq.asc"
                        % code)

    def report(self, code):
        rows = self.get("wb_reports?code=eq.%s&select=code,name,verdict_html" % code)
        return rows[0] if rows else None


# ────────────────────────────────────────────────────────── 检查项
def check_data(proj, code):
    GROUP_ = "A. 数据层"
    dpath, rpath = seed_files(proj, code)
    data = load_json(dpath) if os.path.exists(dpath) else None
    report = load_json(rpath) if os.path.exists(rpath) else None

    add(data is not None, "data_v31 存在",
        os.path.basename(dpath) if data else "缺 %s" % dpath,
        "先 $PY batch_assemble.py %s <名称> <行业> <省份>，再补定性块" % code,
        group=GROUP_)
    if data:
        n = len(data.keys())
        add(n >= MIN_KEYS, "data_v31 顶层键 ≥%d" % MIN_KEYS, "%d 个键" % n,
            "只有 %d 个键 ⇒ 这是「搬家来的薄文件」，**不能重跑 report_build_v31**\n"
            "（会把 m3/m22/m29 的定制 HTML 刷回默认）" % n,
            warn=True, group=GROUP_)

    add(report is not None, "report 存在",
        os.path.basename(rpath) if report else "缺 %s" % rpath,
        "$PY report_build_v31.py %s（★ 之后 m3/m22 必须重跑 --write）" % code,
        group=GROUP_)
    if report:
        mods = report.get("mods") or []
        nos = sorted(int(m.get("no") or 0) for m in mods)
        add(len(mods) == 31 and nos[:1] == [1] and nos[-1:] == [31],
            "31 个模块齐全", "%d 个（%s…%s）" % (len(mods),
                                            nos[0] if nos else "?", nos[-1] if nos else "?"),
            "$PY report_build_v31.py %s" % code, group=GROUP_)
        shell = meta(report)
        v = shell.get("verdict_html") or ""
        add(bool(v.strip()), "壳 · 核心结论 verdict_html", "%d 字" % len(v),
            "结论写 shell.verdict（conclusion.verdict 是死字段），再 push_reports_v31 --force",
            group=GROUP_)
        e = shell.get("essence_html") or ""
        add(bool(e.strip()), "壳 · 摘要 essence_html", "%d 字" % len(e),
            "shell.essence 只给内文（别贴整块 <div class=\"essence\">）", group=GROUP_)
        kp = shell.get("kpis") or []
        add(len(kp) >= 4, "壳 · 关键指标四格", "%d 格" % len(kp),
            "$PY _std_m1_cards.py %s --go" % code, group=GROUP_)
    return data, report


def check_charts(proj, code, data, report, live_mods=None, live_charts=None):
    GROUP_ = "B. 图（最容易漏的一组）"
    if not report:
        return

    charts = chart_keys(report)
    slot_set = set()
    for m in (report.get("mods") or []):
        slot_set.update(slots_of(m.get("html")))

    # ① 两张地图 -----------------------------------------------------
    # ★ 判据以**交付物（report.charts）**为准，不以 data_v31 为准：
    #   600456 / 000731 / 000830 是从老版搬来的「薄 data 文件」（只有 12—25 个键、
    #   没有 resource），但它们的 report 里早就有两张地图 —— 拿 data 当判据会假红。
    rs = (data or {}).get("resource") or {}
    wm, cm = rs.get("world_map") or {}, rs.get("cn_map") or {}
    has_w = bool(wm.get("slot") and wm.get("values"))
    has_c = bool(cm.get("slot") and cm.get("values"))
    mp = sorted(k for k in charts if k.endswith("Map"))
    ok = len(mp) >= 2
    detail = "%d 张（%s）" % (len(mp), ",".join(mp) if mp else "无")
    if ok and not (has_w and has_c):
        detail += "  · data 无 resource 块（薄文件，别重跑 build）"
    fix = ""
    if not ok:
        if has_w or has_c:
            fix = ("data_v31 有 %s，但库里只有 %d 张图 ⇒ 只重出 m25 再落库：\n"
                   "build/_push_maps_batch.py %s --go → _norm_bold %s --go\n"
                   "→ _fix_opt_star %s --go → _strip_star %s --seed --db"
                   % ("/".join([n for n, f in (("world_map", has_w), ("cn_map", has_c)) if f]),
                      len(mp), code, code, code, code))
        else:
            fix = ("data_v31 的 resource.world_map / cn_map 缺 slot/values\n"
                   "→ 用 build/_mk_m25_maps*.py --go 写数据（或照 module-standards.md §8.3 手填）\n"
                   "→ build/_push_maps_batch.py %s --go\n"
                   "→ _norm_bold %s --go → _fix_opt_star %s --go → _strip_star %s --seed --db"
                   % (code, code, code, code))
    add(ok, "m25 两张地图（世界 + 分省）", detail, fix, group=GROUP_)

    # ② m29 EPS 与股价 ----------------------------------------------
    m29 = mod_by_no(report, 29)
    h29 = (m29 or {}).get("html") or ""
    has_slot = "chart_eps" in slots_of(h29)
    has_row = any("chart_eps" in k for k in charts)
    has_h3 = bool(re.search(r"<h3[^>]*>.{0,40}(EPS|每股)", h29))
    ok = has_slot and has_row and has_h3
    add(ok, "m29 EPS 与股价双轴图",
        "槽 %s / 图行 %s / 小节标题 %s" % ("✓" if has_slot else "✗",
                                     "✓" if has_row else "✗",
                                     "✓" if has_h3 else "✗"),
        "这是 build 不产出的图，必须单独补（chart-specs.md §3.8）：\n"
        "tdx_kline(%s, period=5, tqFlag=2, wantNum=320) → _merge_tdx_code\n"
        "→ data_finance(codes=5—6 只) 落盘 → _build_eps_one\n"
        "→ _eps_opt.py %s（先在 LAST_DATE 登记）→ apply_eps_to_11.py --go %s\n"
        "→ sync_seed_full.py %s --go；验收 probe_eps11.py %s 的 y0p==y1p"
        % (code, code, code, code, code),
        group=GROUP_)

    # ③ 图槽配对 ----------------------------------------------------
    missing = sorted(s for s in slot_set if s not in charts)
    orphan = sorted(k for k in charts if k not in slot_set)
    add(not missing, "图槽 ↔ 图行 配对（chartmiss）",
        "%d 槽 / %d 行%s" % (len(slot_set), len(charts),
                            "" if not missing else " 缺：" + ",".join(missing)),
        "缺图数据的槽会在页面上留灰框：\n"
        "→ 先看 report_build_v31.py 是否 assert 过；补 data 后重渲染该模块",
        group=GROUP_)
    add(not orphan, "无孤儿图行（slotgone）",
        "%d 张图没被页面引用%s" % (len(orphan), "" if not orphan else "：" + ",".join(orphan)),
        "图行存在但页面没槽 ⇒ 白占库；确认后删行或用 drop_chart_slot.py",
        warn=True, group=GROUP_)

    # ④ 三张定制图（m3 / m11 / m22）--------------------------------
    base = os.path.join(proj, "build", "seed")
    m3 = os.path.join(base, "m3std", "m3_%s.json" % code)
    ch22 = os.path.join(base, "chainstd", "chain_%s.json" % code)
    spec11 = os.path.join(base, "_spec%s.py" % code)
    hit = [("m3 股权树", os.path.exists(m3)),
           ("m22 产业链", os.path.exists(ch22)),
           ("m11 双环", os.path.exists(spec11))]
    lost = [n for n, e in hit if not e]
    add(not lost, "m3 / m11 / m22 定制图规格",
        " / ".join("%s %s" % (n, "✓" if e else "✗") for n, e in hit),
        "缺 %s：\n"
        "m3 → mkmod3_std.py %s --write（tree.chain 至少两级）\n"
        "m22 → mkchain_std.py %s --write（先写 chainstd/chain_%s.json）\n"
        "m11 → _reg_m11.py + mkmod11_ring.py --only %s（三处登记否则 KeyError）"
        % ("、".join(lost) or "—", code, code, code, code),
        warn=True, group=GROUP_)

    # ⑤ 空系列（图是空白的高频原因）--------------------------------
    # ★ 判据要认三种数据形态：数字 / {value: 数字}（地图、饼图）/ 数字数组；
    #   一开始只认「数字」，结果把所有地图和饼图都报成空图（2026-10-21 假红）。
    def numeric(x):
        if isinstance(x, bool):
            return False
        if isinstance(x, (int, float)):
            return True
        if isinstance(x, dict):
            return numeric(x.get("value"))
        if isinstance(x, list):
            return any(numeric(y) for y in x)
        return False

    empt = []
    for k, ch in charts.items():
        opt = ch.get("opt") or {}
        ser = opt.get("series") or []
        if not ser:
            continue
        vals = []
        for s_ in (ser if isinstance(ser, list) else [ser]):
            d = s_.get("data") if isinstance(s_, dict) else None
            if isinstance(d, list) and d:
                vals.append(any(numeric(x) for x in d))
        if vals and not any(vals):
            empt.append(k)
    add(not empt, "无「全空数据系列」的图",
        "空图 %d 张%s" % (len(empt), "" if not empt else "：" + ",".join(sorted(empt))),
        "数值列里有 **10.5** / −(U+2212) / 81.00（盘中 88.10） 这类 ⇒ 全变 None\n"
        "数值列只给纯值（chart-specs.md §6）",
        warn=True, group=GROUP_)


def check_text(proj, code, report):
    GROUP_ = "C. 文本卫生"
    if not report:
        return
    raw = io.open(seed_files(proj, code)[1], encoding="utf-8").read()
    mk = count_marks(raw)
    add(not mk, "正文无装饰符号（★「」【】）",
        "干净" if not mk else " / ".join("%s%d" % (k, v) for k, v in mk.items()),
        "_strip_star.py %s --seed --db（然后 sync_seed_full 确认）" % code,
        group=GROUP_)
    add(raw.count("**") == 0, "正文无字面量 **（markdown 未转 <b>）",
        "%d 处" % raw.count("**"),
        "_norm_bold.py %s --go → _fix_shell_star.py %s --go" % (code, code),
        group=GROUP_)

    bad = []
    for ch in (report.get("charts") or []):
        s = json.dumps(ch.get("opt") or {}, ensure_ascii=False)
        n = sum(s.count(c) for c in ("**",) + MARKS)
        if n:
            bad.append("%s(%d)" % (ch.get("id"), n))
    add(not bad, "图表 option 无装饰符号（印在坐标轴上）",
        "干净" if not bad else ",".join(bad),
        "_fix_opt_star.py %s --go（_norm_bold 与 _strip_star 都看不到 opt）" % code,
        group=GROUP_)


def check_layout(proj, code, report):
    """版式类：m1 标准版式（规则 #87）、标签配对、m24 标题被撑长（600378 踩过）。"""
    GROUP_ = "B2. 版式与标签"
    if not report:
        return
    m1 = (mod_by_no(report, 1) or {}).get("html") or ""
    m30 = (mod_by_no(report, 30) or {}).get("html") or ""
    # ★ 「行业地位一句话」只是**可选**项：全库 47 份里只有几份写了，_audit_m1 也只作提示。
    #   把它算进硬判据会制造 40 多条噪音（2026-10-21 实测），所以这里只显示、不判定。
    f = [("四格", "dcards" in m1), ("主营概要", "主营概要" in m1)]
    miss = [n for n, e in f if not e]
    extra = "行业地位 %s（可选）" % ("\u2713" if "行业地位一句话" in m1 else "—")
    add(not miss, "m1 标准版式（规则 #87）",
        " / ".join("%s %s" % (n, "\u2713" if e else "\u2717") for n, e in f) + " · " + extra,
        "缺 %s：\n_std_m1_cards.py %s --go（补四格）\n"
        "_std_m1_sections.py %s --go（补主营概要 / 行业地位 / 折叠块）"
        % ("、".join(miss) or "—", code, code),
        warn=True, group=GROUP_)

    add('class="src"' in m30, "m30 来源脚注（规则 #88）",
        "\u2713" if 'class="src"' in m30 else "\u2717",
        "m30 缺 <p class=\"src\">：补来源行后重推该模块", warn=True, group=GROUP_)

    bad = []
    for m in (report.get("mods") or []):
        h = m.get("html") or ""
        for tag in ("b", "strong", "p", "div", "h4", "table"):
            o = len(re.findall(r"<%s(?=[ >])" % tag, h))
            c = h.count("</%s>" % tag)
            if o != c:
                bad.append("m%s/%s %d\u2260%d" % (m.get("no"), tag, o, c))
    add(not bad, "HTML 标签开闭配对",
        "31 模块全配对" if not bad else "%d 处不配对：%s" % (len(bad), ",".join(bad[:6])),
        "标签不配对会让整段发白或破版（600456 母本冻结时踩过）\n"
        "→ 定位该模块，补齐闭合标签后单模块 PATCH", group=GROUP_)

    # ★ 2026-10-22（规则 #98）：Python repr 泄漏 —— 字段是 list / dict 却被 `'%s' %` 裸插值，
    #   用户截图：688779「股权控制链」下面印着 [{'label': '国务院国资委', 'pct': '100%'}, …]。
    #   典型现场：`shareholder.chain`（库里 30 份是 dict-list）、`siblings`、`business.products`、
    #   `industry.drivers`、`industry_note.industry_data`、`raw.transmit`。
    repr_bad = []
    for m in (report.get("mods") or []):
        h = m.get("html") or ""
        n = len(re.findall(r"\[\s*[\{'\"\[]|\{\s*'[A-Za-z_]\w*'\s*:", h))
        if n:
            repr_bad.append("m%s(%d)" % (m.get("no"), n))
    add(not repr_bad, "无 Python repr 泄漏（字段裸插值）",
        "干净" if not repr_bad else "%d 个模块：%s" % (len(repr_bad), ",".join(repr_bad[:8])),
        "字段是 list / dict 却被 '%s' 直接插值 ⇒ 页面上出现 [{'label': …}]\n"
        "→ 走 chain_txt / join_txt / ul / table 归一（规则 #98，module-standards.md §9.7）\n"
        "→ 已改渲染器的：$PY report_build_v31.py <code> 重建；只修单模块：$PY _fix_mod.py <code> <no…> --go",
        group=GROUP_)

    m24 = mod_by_no(report, 24) or {}
    t = m24.get("title") or ""
    add(len(t) <= 60, "m24 标题未被 industry_short 撑长",
        "%d 字" % len(t),
        "industry_short 只进 m24 标题，写成长段会把标题撑成几百字（600378 踩过）\n"
        "→ 改 data_v31 的 industry_short 为 4—8 字行业短名", warn=True, group=GROUP_)


def check_sync(code, report, live, want_live):
    GROUP_ = "D. 同步与线上"
    if report is None or not live.ok:
        add(None, "seed ↔ 库 一致性",
            "跳过（缺 cloud.json 或 seed）" if not live.ok else "跳过",
            group=GROUP_)
        return
    lm = live.mods(code)
    lc = live.charts(code)
    if lm is None:
        add(None, "seed ↔ 库 一致性", "库查询失败（网络/权限），跳过", group=GROUP_)
        return
    live_map = {int(m.get("no") or 0): (m.get("html") or "") for m in lm}
    diff = [n for n in range(1, 32)
            if live_map.get(n, "").strip() !=
            ((mod_by_no(report, n) or {}).get("html") or "").strip()]
    add(not diff, "seed ↔ 库 模块一致",
        "31/31 一致" if not diff else "不同 %d 个：m%s" % (len(diff),
                                                    ",".join(map(str, diff))),
        "库比 seed 新 ⇒ sync_seed_full.py %s --go（从库拉回，否则下次 push 退化）\n"
        "seed 比库新 ⇒ push_reports_v31.py %s --force" % (code, code),
        group=GROUP_)

    if lc is not None:
        seed_map = {}
        for ch in (report.get("charts") or []):
            cid = ch.get("id") or ""
            k = cid[len(code) + 1:] if cid.startswith(code + "_") else cid
            seed_map[k] = ch.get("opt")
        lmap = {}
        for ch in lc:
            cid = ch.get("id") or ""
            k = cid[len(code) + 1:] if cid.startswith(code + "_") else cid
            lmap[k] = ch.get("opt")
        def dk(o):
            return json.dumps(o, ensure_ascii=False, sort_keys=True)
        d2 = [k for k in set(list(seed_map) + list(lmap))
              if dk(seed_map.get(k)) != dk(lmap.get(k))]
        add(not d2, "seed ↔ 库 图表一致",
            "%d 张一致" % len(lmap) if not d2 else "不同 %d 张：%s" % (len(d2), ",".join(d2)),
            "sync_seed_full.py %s --go" % code, group=GROUP_)

    if want_live:
        py = os.environ.get("_PREFLY_PY") or DEFAULT_PY
        b = os.path.join(os.environ.get("_PREFLY_PROJ") or "", "build")
        rc, out = run([py, os.path.join(b, "probe_report_mac.py"), code], timeout=180)
        kv = dict(re.findall(r"^([a-zA-Z0-9\-]+)=(-?\d+)$", out or "", re.M))
        want = {"cards": 31, "chartmiss": 0, "card-overflow": 0,
                "mapcharts": 2, "slotgone": 0}
        bad = ["%s=%s(应 %s)" % (k, kv.get(k, "?"), v)
               for k, v in want.items() if kv.get(k) != str(v)]
        add(rc == 0 and not bad, "线上探针 probe_report_mac",
            "全绿" if not bad else "；".join(bad),
            "$PY probe_report_mac.py %s（先拿 600456 跑基准，排除探针自身故障）" % code,
            group=GROUP_)

        rc2, out2 = run([py, os.path.join(b, "probe_eps11.py"), code], timeout=180)
        ok2 = (rc2 == 0) and ("全部通过" in (out2 or ""))
        add(ok2, "线上探针 probe_eps11",
            "y0p==y1p" if ok2 else "未通过",
            "EPS 图不在则 m29sl=0；在但不齐则 y0p!=y1p\n"
            "→ 重跑 apply_eps_to_11.py --go %s → sync_seed_full.py %s --go" % (code, code),
            group=GROUP_)


def run(cmd, timeout=120):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:                                   # noqa: BLE001
        return -1, str(e)


# ────────────────────────────────────────────────────────── 主流程
def one(proj, py, code, live, want_live):
    global ROWS
    ROWS = []
    dpath, rpath = seed_files(proj, code)
    report = load_json(rpath)
    name = meta(report).get("name") or ""
    print("\n" + "=" * 70)
    print("\u6d1b\u6c34\u7814\u62a5 \u00b7 \u4ea4\u4ed8\u524d\u4f53\u68c0   %s %s" % (code, name))
    print("=" * 70)
    data = load_json(dpath)
    check_data(proj, code)
    check_charts(proj, code, data, report)
    check_layout(proj, code, report)
    check_text(proj, code, report)
    check_sync(code, report, live, want_live)
    show()
    nf = sum(1 for r in ROWS if r[1] == FAIL)
    nw = sum(1 for r in ROWS if r[1] == WARN)
    print("\n  \u5224\u5b9a\uff1a" + ("\u2705 \u53ef\u4ee5\u4ea4\u4ed8" if not nf else
                                   "\u274c \u6709 %d \u9879\u672a\u8fc7\uff0c\u4e0d\u8981\u8bf4\u300c\u5df2\u5b8c\u6210\u300d" % nf)
          + ("" if not nw else "  \uff08%d \u9879\u63d0\u9192\uff09" % nw))
    return nf, nw


def scan_all(proj, only):
    """全库离线扫描：只读 build/seed，不查库。输出「哪份缺什么」的矩阵。"""
    base = os.path.join(proj, "build", "seed")
    files = sorted(Path(base).glob("report_*.json"))
    rows = []
    for p in files:
        code = p.name[7:13]
        if not code.isdigit() or "_v23" in p.name:
            continue
        rep = load_json(str(p))
        if not rep:
            continue
        dat = load_json(os.path.join(base, "data_v31_%s.json" % code)) or {}
        rs = dat.get("resource") or {}
        charts = chart_keys(rep)
        slots = set()
        for m in (rep.get("mods") or []):
            slots.update(slots_of(m.get("html")))
        raw = io.open(str(p), encoding="utf-8").read()
        mp = len([k for k in charts if k.endswith("Map")])
        eps = 1 if any("chart_eps" in k for k in charts) else 0
        mk = sum(raw.count(c) for c in ("**",) + MARKS)
        opt = sum(1 for ch in (rep.get("charts") or [])
                  if any(c in json.dumps(ch.get("opt") or {}, ensure_ascii=False)
                         for c in ("**",) + MARKS))
        miss = len([s for s in slots if s not in charts])
        rows.append({"code": code, "name": meta(rep).get("name") or "",
                     "mods": len(rep.get("mods") or []), "maps": mp, "eps": eps,
                     "world": bool(rs.get("world_map")), "cn": bool(rs.get("cn_map")),
                     "mk": mk, "opt": opt, "chartmiss": miss})

    want = {"map": lambda r: r["maps"] >= 2,
            "eps": lambda r: r["eps"] == 1,
            "star": lambda r: r["mk"] == 0 and r["opt"] == 0,
            "chart": lambda r: r["chartmiss"] == 0,
            "mod": lambda r: r["mods"] == 31}
    tests = [("map", "两张地图"), ("eps", "m29 EPS"), ("star", "无符号"),
             ("chart", "图槽配对"), ("mod", "31 模块")]
    if only:
        keep = {"only-map": "map", "only-eps": "eps", "only-star": "star",
                "only-chart": "chart"}.get(only)
        tests = [t for t in tests if t[0] == keep] or tests

    print("=" * 100)
    print("\u5168\u5e93\u79bb\u7ebf\u626b\u63cf\uff1a%d \u4efd\u62a5\u544a\uff08\u53ea\u8bfb build/seed\uff0c\u4e0d\u67e5\u5e93\uff09" % len(rows))
    print("=" * 100)
    head = "%-8s %-8s" % ("code", "名称") + "".join("%-12s" % n for _, n in tests)
    print(head)
    print("-" * 100)
    bad = {}
    for r in rows:
        cells = ""
        for key, label in tests:
            ok = want[key](r)
            cells += "%-12s" % ("\u2705" if ok else "\u274c")
            if not ok:
                bad.setdefault(label, []).append(r["code"])
        print("%-8s %-8s%s" % (r["code"], r["name"][:7], cells))
    print("-" * 100)
    nf = sum(len(v) for v in bad.values())
    if not bad:
        print("\u2705 \u5168\u90e8\u901a\u8fc7\uff08%d \u4efd\uff09" % len(rows))
    else:
        print("\u274c \u4e0d\u901a\u8fc7\u9879\uff1a")
        for k, v in bad.items():
            print("   %-10s %d \u4efd\uff1a%s" % (k, len(v), " ".join(v)))
        print("\n\u2192 \u5b9a\u4f4d\u5230\u5355\u4efd\uff1apython3 scripts/preflight.py <code>")
    return nf


def main():
    ap = argparse.ArgumentParser(
        description="\u6d1b\u6c34\u7814\u62a5\u6a21\u7248 \u00b7 \u4ea4\u4ed8\u524d\u4f53\u68c0\uff08\u5730\u56fe / EPS / \u7b26\u53f7 / \u540c\u6b65\uff09")
    ap.add_argument("codes", nargs="*", help="6 \u4f4d\u4ee3\u7801\uff08\u53ef\u591a\u4e2a\uff09")
    ap.add_argument("--all", action="store_true", help="\u5168\u5e93\u79bb\u7ebf\u626b\u63cf")
    ap.add_argument("--live", action="store_true",
                    help="\u52a0\u8dd1\u7ebf\u4e0a\u63a2\u9488\uff08probe_report_mac / probe_eps11\uff0c\u6162\uff09")
    ap.add_argument("--proj", default=None)
    ap.add_argument("--py", default=None)
    ap.add_argument("--only-map", action="store_true")
    ap.add_argument("--only-eps", action="store_true")
    ap.add_argument("--only-star", action="store_true")
    args = ap.parse_args()

    proj, py = cfg(args)
    os.environ["_PREFLY_PROJ"] = proj
    os.environ["_PREFLY_PY"] = py

    if not os.path.isdir(os.path.join(proj, "build", "seed")):
        raise SystemExit("\u2717 \u627e\u4e0d\u5230 %s/build/seed\uff0c\u7528 --proj \u6307\u5b9a\u9879\u76ee\u6839" % proj)

    if args.all:
        only = ("only-map" if args.only_map else "only-eps" if args.only_eps
                else "only-star" if args.only_star else None)
        nf = scan_all(proj, only)
        raise SystemExit(0 if nf == 0 else 1)

    if not args.codes:
        ap.print_help()
        raise SystemExit(2)

    live = Live(proj)
    tot_f = tot_w = 0
    for code in args.codes:
        f, w = one(proj, py, code, live, args.live)
        tot_f += f
        tot_w += w
    if len(args.codes) > 1:
        print("\n" + "=" * 70)
        print("\u6c47\u603b\uff1a%d \u4efd\u00b7\u274c %d \u9879\u00b7\u26a0\ufe0f  %d \u9879" % (len(args.codes), tot_f, tot_w))
    raise SystemExit(0 if tot_f == 0 else 1)


if __name__ == "__main__":
    main()

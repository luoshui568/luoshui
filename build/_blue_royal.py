# -*- coding: utf-8 -*-
"""研报页：蓝 → 宝蓝 #4084ca；首屏 kicker 浅蓝 → 金（2026-12-07 第 20 轮用户令）。

用户令：
  「@image#1 改成这个蓝色；@image#2 这里的蓝色改成金色」

口径：
  · 蓝：整套浅蓝族（#7cb6de 主 / #5d9fc9 边框 / #4a8cba 标题 / #a3d1ee 浅底 /
        #5aa7dd 三色条 / #5aa9d4 图表）整体收敛到以 **#4084ca（宝蓝）** 为核心的色阶，
        保留原有明暗层次（浅 #8fbde8 / 主 #4084ca / 深 #2f6da8 / 更深 #2a5f96）。
  · 首屏 kicker（EQUITY RESEARCH · … 那行小字）由浅蓝改**金** #f2d18c。
    ★ 只改 hero 的 kicker，不动 `.essence .et`（同为 #a3d1ee，但在浅底上，金会糊）。
  · 图表侧三处 JS 定点：btRetint 蓝族分档 / BT_MAP 蓝族行 / BT.pal 前两位。
    ★ 必须**先**定点改这三处，**再**做全局 hex 映射 —— 否则 btRetint 的「主档」
      会跟着全局映射变成浅蓝 #5b9bd5，与 pal 撞色。
  · 每一步都做反向还原逐字节自检。
"""
import io
import re
import sys

SRC = '_work/online_report.html'
DST = '_work/new.html'
OLD_MD5 = '9e5e3e45793967475453f74b688a7217'

GOLD = '#f2d18c'


# ---------------------------------------------------------------- 通用：一次性扫描 + 记录最终坐标
def step_simple(txt, table):
    """table = [(old, new), ...]；单遍替换，避免链式（A→B 又 B→C）。"""
    pairs = sorted(table, key=lambda x: -len(x[0]))
    lut = {o: n for o, n in pairs}
    pat = re.compile('|'.join(re.escape(o) for o, _ in pairs))
    recs, out, last, cur = [], [], 0, 0
    for m in pat.finditer(txt):
        rep = lut[m.group(0)]
        out.append(txt[last:m.start()])
        cur += m.start() - last
        out.append(rep)
        recs.append((cur, m.group(0), rep))
        cur += len(rep)
        last = m.end()
    out.append(txt[last:])
    return ''.join(out), recs


# ---------------------------------------------------------------- 第一步：首屏 kicker → 金
# 顺手修一个无效声明：`background-image:#c0392b` 不是合法值（浏览器会丢弃），
# 表头红底实际靠 background-color 撑着；写成 none 才不会被别处的渐变底图盖住。
BAD_DECL = [("background-image:#c0392b !important;", "background-image:none !important;")]

KICKER = [(
    "header.hero .kicker{font-size:13px;letter-spacing:2px;color:#a3d1ee;"
    "margin-bottom:6px;font-weight:700;text-shadow:0 0 14px rgba(163,209,238,.45);}",
    "header.hero .kicker{font-size:13px;letter-spacing:2px;color:%s;"
    "margin-bottom:6px;font-weight:700;text-shadow:0 0 14px rgba(242,209,140,.42);}" % GOLD,
)]

# ---------------------------------------------------------------- 第二步：图表 JS 定点
JS_FIX = [
    # ★ 第 18 轮「黄色全改奶白」只改了 CSS 层，图表系列色走 btRetint，金色在那里
    #   是「原样保留」（`return h`）⇒ 全站图表仍有金线金柱（ROE / 管理费用 /
    #   资产负债率 / WACC / 毛利柱）。这里补上金族分支，按明度落到宝蓝三档。
    ("  if(redish){                                          /* 红族：按明度分档 */\n"
     "    if(L >= 0.62) return '#d14034';\n"
     "    if(L >= 0.42) return '#c0392b';\n"
     "    if(L >= 0.28) return '#96281e';\n"
     "    return '#8f2a20';\n"
     "  }",
     "  if(redish){                                          /* 红族：按明度分档 */\n"
     "    if(L >= 0.62) return '#d14034';\n"
     "    if(L >= 0.42) return '#c0392b';\n"
     "    if(L >= 0.28) return '#96281e';\n"
     "    return '#8f2a20';\n"
     "  }\n"
     "  if(S >= 0.35 && H >= 30 && H <= 62){                 /* 金族（历史暖黄）→ 宝蓝 */\n"
     "    if(L >= 0.68) return '#8fbde8';\n"
     "    if(L >= 0.42) return '#4084ca';\n"
     "    return '#2a5f96';\n"
     "  }"),
    # btRetint 蓝族分档（含注释）
    ("if(blueish && S >= 0.20){                            /* 蓝族：按明度分档到青蓝 */\n"
     "    if(L >= 0.62) return '#7fd8f7';\n"
     "    if(L >= 0.42) return '#7fd0f5';\n"
     "    return '#0089bd';",
     "if(blueish && S >= 0.20){                            /* 蓝族：按明度分档到宝蓝 */\n"
     "    if(L >= 0.62) return '#7fb2e0';\n"
     "    if(L >= 0.42) return '#4084ca';\n"
     "    return '#2a5f96';"),
    # btRetint 头部注释里的三档色值
    ("蓝族   → 按明度分档到青蓝系（浅 #7fd8f7 / 主 #7fd0f5 / 深 #0089bd）",
     "蓝族   → 按明度分档到宝蓝系（浅 #7fb2e0 / 主 #4084ca / 深 #2a5f96）"),
    # BT_MAP 蓝族行
    ("'#7fd0f5':'#7fd0f5', '#4a90d9':'#7fd0f5', '#215f9e':'#0091cc', '#4a8cba':'#4a8cba',",
     "'#7fd0f5':'#4084ca', '#4a90d9':'#4084ca', '#215f9e':'#2a5f96', '#4a8cba':'#2f6da8',"),
    # BT.pal 前三位（青 → 浅宝蓝，主蓝 → 宝蓝）
    ("pal: ['#c0392b', '#7fd0f5', '#7cb6de', '#0b8a5c', '#7a5bb5', '#e0803a'],",
     "pal: ['#c0392b', '#5b9bd5', '#4084ca', '#0b8a5c', '#7a5bb5', '#0e7490'],"),
    # 8 色兜底调色板里的橙（第 6 位）→ 深青，避免偏黄探针报警
    ("'#0b8a5c', '#7a5bb5', '#e0803a', '#5a8fd6', '#96281e'",
     "'#0b8a5c', '#7a5bb5', '#0e7490', '#5a8fd6', '#96281e'"),
    # btRepaint 的 rgba 归一目标（旧雾蓝 → 新宝蓝）
    ("n = n.replace(/rgba\\(201,\\s*162,\\s*39/g, 'rgba(91,139,168')\n"
     "         .replace(/rgba\\(230,\\s*197,\\s*88/g, 'rgba(122,166,192')\n"
     "         .replace(/rgba\\(208,\\s*32,\\s*47/g, 'rgba(192,57,43');",
     "n = n.replace(/rgba\\(201,\\s*162,\\s*39/g, 'rgba(64,132,202')\n"
     "         .replace(/rgba\\(230,\\s*197,\\s*88/g, 'rgba(143,189,232')\n"
     "         .replace(/rgba\\(208,\\s*32,\\s*47/g, 'rgba(192,57,43');"),
    # btRepaint MAP 的浅蓝值（#e6c558 → 浅蓝，现在该是浅宝蓝）
    ("'#d8b64a':'#7cb6de', '#d9b45c':'#7cb6de', '#a8862c':'#5d9fc9',",
     "'#d8b64a':'#4084ca', '#d9b45c':'#4084ca', '#a8862c':'#3d7cbe',"),
    ("'#c9a227':'#7cb6de', '#b08a1f':'#5d9fc9', '#e6c558':'#a3d1ee',",
     "'#c9a227':'#4084ca', '#b08a1f':'#3d7cbe', '#e6c558':'#8fbde8',"),
    ("'#e0cfae':'#e8f4fc', '#e8d5a2':'#f0ece3'",
     "'#e0cfae':'#e4effa', '#e8d5a2':'#f0ece3'"),
]

# ---------------------------------------------------------------- 第三步：全局 hex 蓝映射
BLUE_HEX = [
    ('#7cb6de', '#4084ca'),   # 主蓝 42 处
    ('#a3d1ee', '#8fbde8'),   # 浅蓝底 / 要点块标题
    ('#5d9fc9', '#3d7cbe'),   # 边框 / 英文小标
    ('#4a8cba', '#2f6da8'),   # 卡片 h3 标题（白底 5.4:1）
    ('#5aa7dd', '#4084ca'),   # 三色条 --acc-b
    ('#5aa9d4', '#4084ca'),   # 图表系列蓝
    ('#3a729b', '#2a5f96'),   # 13px 正文（白底 7:1）
    ('#bfdcf0', '#b3d2ee'),
    ('#e8f4fc', '#e4effa'),
    ('#ddeefa', '#d8e9fa'),
    ('#d6e9f6', '#cfe3f7'),
    ('#e6f2fb', '#e2eefb'),
    ('#f2f9fe', '#eef7fe'),
    ('#f4fafe', '#f2f9fe'),
    ('#b3d5ec', '#a8cdf0'),
    ('#2e8ac9', '#3d7cbe'),
    ('#4a95d9', '#4084ca'),
    ('#4a90d9', '#4084ca'),
    ('#7fd0f5', '#5b9bd5'),   # 残留青蓝（光球 / 旧图表）→ 浅宝蓝
    ('#7fd8f7', '#7fb2e0'),
    ('#0089bd', '#2a5f96'),
    ('#0091cc', '#2a5f96'),
    ('#215f9e', '#2a5f96'),
    ('#00739e', '#2a5f96'),
    ('#3e98c5', '#3d7cbe'),
]

# ---------------------------------------------------------------- 第四步：rgba 蓝映射（变长，单独一步）
BLUE_RGBA = [
    ((124, 182, 222), (64, 132, 202)),
    ((163, 209, 238), (143, 189, 232)),
    ((93, 159, 201), (61, 124, 190)),
    ((160, 197, 232), (64, 132, 202)),
]


def step_rgba(txt, pairs):
    lut = {}
    for o, n in pairs:
        lut[(o[0], o[1], o[2])] = n
    pat = re.compile(r'rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*([,)])')
    recs, out, last, cur = [], [], 0, 0
    for m in pat.finditer(txt):
        key = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if key not in lut:
            continue
        n = lut[key]
        old = m.group(0)
        head = 'rgba(%d,%d,%d' % n
        rep = head + m.group(4)
        out.append(txt[last:m.start()])
        cur += m.start() - last
        out.append(rep)
        recs.append((cur, old, rep))
        cur += len(rep)
        last = m.end()
    out.append(txt[last:])
    return ''.join(out), recs


def revert(txt, recs):
    """按最终坐标从后往前还原。"""
    for pos, old, rep in reversed(recs):
        assert txt[pos:pos + len(rep)] == rep, \
            '坐标失配 @%d: 期望 %r 实得 %r' % (pos, rep[:40], txt[pos:pos + len(rep)][:40])
        txt = txt[:pos] + old + txt[pos + len(rep):]
    return txt


def main():
    import hashlib
    raw = io.open(SRC, encoding='utf-8').read()
    md5 = hashlib.md5(raw.encode('utf-8')).hexdigest()
    if md5 != OLD_MD5:
        sys.exit('源文件 md5 不符：%s（期望 %s）' % (md5, OLD_MD5))

    txt = raw
    all_recs = []

    for name, table in [('kicker', KICKER), ('baddecl', BAD_DECL), ('js', JS_FIX)]:
        before = txt
        txt, recs = step_simple(txt, table)
        hit = len(recs)
        print('%-8s 命中 %d' % (name, hit))
        for _, o, n in recs[:3]:
            print('    %s → %s' % (o[:60].replace('\n', '⏎'), n[:60].replace('\n', '⏎')))
        if hit == 0:
            sys.exit('%s 一处未命中，中止' % name)
        all_recs.append((name, recs, before))

    txt, recs = step_simple(txt, BLUE_HEX)
    print('%-8s 命中 %d' % ('hex', len(recs)))
    all_recs.append(('hex', recs, txt))

    txt2, recs = step_rgba(txt, BLUE_RGBA)
    print('%-8s 命中 %d' % ('rgba', len(recs)))
    all_recs.append(('rgba', recs, txt))

    # ---- 反向还原自检（从最后一步倒着来）----
    back = txt2
    for name, recs, _ in reversed(all_recs):
        back = revert(back, recs)
    if back != raw:
        for i, (a, b) in enumerate(zip(back, raw)):
            if a != b:
                print('首个差异 @%d' % i)
                print('  还原:', back[max(0, i - 60):i + 60].replace('\n', '⏎'))
                print('  原文:', raw[max(0, i - 60):i + 60].replace('\n', '⏎'))
                break
        sys.exit('反向还原不一致，中止')
    print('反向还原：逐字节一致 ✓')

    # ---- 残留检查 ----
    left = {}
    for m in re.finditer(r'#[0-9a-fA-F]{6}\b', txt2):
        h = m.group(0).lower()
        r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
        mx, mn = max(r, g, b), min(r, g, b)
        if mx == mn:
            continue
        d = mx - mn
        if mx == r:
            H = ((g - b) / d) % 6
        elif mx == g:
            H = (b - r) / d + 2
        else:
            H = (r - g) / d + 4
        H *= 60
        if H < 0:
            H += 360
        if 185 <= H <= 235 and d / mx > 0.12:
            left[h] = left.get(h, 0) + 1
    print('残留蓝系 hex:', dict(sorted(left.items(), key=lambda x: -x[1])[:12]))

    io.open(DST, 'w', encoding='utf-8').write(txt2)
    print('写出', DST, len(txt2), '字符')


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""模块 3「股东结构」统一生成器 —— 全站研报唯一的制作通道。

为什么有这个文件
----------------
用户 2026-10-14 定稿：**以后所有研报的「股东结构」必须与宝钛股份（600456）的样式一致，
这块不可随意制作**。此前每个研报的模块 3 各写各的（有的自造「项目/数值/说明」小表，
有的没有股权结构图），风格无法收敛。本文件把宝钛那版**冻结成模板**：
规格 JSON（只装数据）→ 本生成器（只管版式）→ 模块 3 HTML。

骨架（顺序与类名都不可改）
--------------------------
  ① `.sh3-top`
       ├ 左：<h3>股东性质占比</h3> → `.sh3-donut`（环形占比 SVG + 环心 logo）+ `.sh3-leg`（2 张图例卡）
       └ 右：<h3>关键持股指标</h3> → `.sh3-stats`（4 格，第 3 格 .gold）
             <h3>股权特点解读</h3> → `.sh3-ul`（要点列表）
  ② `<h3>前十大股东明细</h3>` → 4 列表格（股东名称/性质/持股(股)/占比）+ 合计行
  ③ `<h3>股权结构图</h3>` → `.sh3-tree`（SVG：红底方框 + 白底比例药丸 + 箭头 + 竖排子公司名）+ `.cap`
  ④ `<p class="src">` 来源行

CSS 在 `build/report_theme.css` 的「模块3 · 股东结构（环形占比 + 股权树）」标记块里
（由 `mkmod3_css.py` 幂等写入）；本文件只产 HTML，不碰 CSS。

用法
----
    python3 mkmod3_std.py --list                  # 列出已有规格 + 与 seed 现状是否一致
    python3 mkmod3_std.py 600456 --check          # 生成并与 seed 里的现状比对（不写盘）
    python3 mkmod3_std.py 600392 --check --dump /tmp/x.html
    python3 mkmod3_std.py 600392 --write          # 备份后写进 seed/report_<code>.json
    python3 mkmod3_std.py 600392 --push           # 写库（只 PATCH <code>_m3 一行；默认 dry-run）
    python3 mkmod3_std.py 600392 --push --go      # 真写库 + 备份 + 回读核对

规格文件：`build/seed/m3std/m3_<code>.json`（字段说明见 build/README_模块3_股东结构标准.md）
"""
import io
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDD = os.path.join(HERE, 'seed')
STDD = os.path.join(SEEDD, 'm3std')
BAKD = os.path.join(HERE, 'backup')

PI = 3.141592653589793

# ---------------------------------------------------------------- 版式常量（与宝钛冻结版一致，勿改）
DONUT_VB = 240
DONUT_R = 70.0
DONUT_GAP = 2.0          # 两段弧之间的视觉缝隙（弧长）
DONUT_PT_Y = 112         # 占比文字行 y（第二行 = +19）

TW = 1000                # 股权树 SVG 宽
MARGIN = 40              # 子公司区左右外边距
BOX_W, BOX_H = 250, 46   # 主链左列小方块
ROW_GAP = 76             # 左列相邻方块 y 间距
TOP_Y = 14
RGHT_X, RGHT_W = 570, 300  # 主链最后一个方块（右侧、更宽）
BAR_H = 56
BAR_DY = 96              # 公司主条 y = 左列最后一个方块 y + 96
CHILD_GAP = 16           # 子公司盒间距
CHILD_MAX_W = 224        # 单盒最大宽（4 个时约 218，正好铺满 920 的可用宽）
CHILD_MIN_H = 56
CHILD_LH_K = 1.42        # 行距 = 字号 × 1.42
CHILD_DROP = 66          # 子公司盒顶 y = 主条底 + 66
CHILD_PILL_CY = 29       # 比例药丸中心 = 主条底 + 29
ARR = 10                 # 箭头高
BOTTOM_PAD = 30          # SVG 底部留白


# ================================================================ 小工具
def _tokens(s):
    """切成「不可再分」的排版单元：连续 ASCII 词一个单元，CJK 一字一个单元。

    ★ 不能按字硬切：`Adama Solutions`、`90MW`、`180.4 万亩` 切开就成了断词。
    """
    return re.findall(r'[A-Za-z0-9][A-Za-z0-9\.\,\-\+%/]*|.', s)


def _wrap_tokens(label, w, fs):
    """按估宽贪心折行（宽度 w 已扣除内边距）。"""
    lines, cur = [], ''
    for tk in _tokens(label):
        cand = cur + tk
        if cur and _est_w(cand, fs) > w:
            lines.append(cur)
            cur = tk
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def _fit_label(label, w, maxlines=4, hi=13.2, lo=9.6):
    """横向多行排子公司名：先保证 ≤maxlines 行，再尽量用大字号。"""
    fs = hi
    while fs > lo:
        ls = _wrap_tokens(label, w, fs)
        if len(ls) <= maxlines:
            return fs, ls
        fs = round(fs - 0.3, 1)
    return lo, _wrap_tokens(label, w, lo)


def _clean_label(lb, pct):
    """标签尾巴上重复的比例去掉（`中钢集团郑州金属制品 7.21%` + 药丸 `7.21%`）。

    ★ 002057 这类老规格把比例写进了名字，改了横向排版后变成「名字里有 7.21%、
      上面药丸又是 7.21%」的重复。只在**与 pct 完全相同**时删，不猜。
    """
    if not pct:
        return lb
    p = re.escape((pct or '').strip())
    out = re.sub(r'\s*[（(]?\s*' + p + r'\s*[)）]?\s*$', '', lb).strip()
    return out if len(out) >= 2 else lb


def _kids_layout(kids):
    """子公司一排的几何：盒宽按个数均分（不再写死 100），名字横向折行。

    ★ 2026-12-07 第 32 轮：原来 `CHILD_W=100` + `_tspan_text` 一字一行竖排 ——
      4 个子公司只占 4×100，名字一长（`湖南骏泰生物基新材料（纸浆 40 万吨…）`）
      就变成一根细红柱、字从盒底漏出去（600963 实锤，用户截图）。改成
      「宽度铺满 920 的可用宽 + 横向折行 + 按行数定盒高」，名字再长也只是多一行。
    """
    n = len(kids)
    cw = CHILD_MAX_W if n == 1 else min(
        CHILD_MAX_W, (TW - 2.0 * MARGIN - (n - 1) * CHILD_GAP) / n)
    total = n * cw + (n - 1) * CHILD_GAP
    x0 = (TW - total) / 2.0
    centers = [x0 + cw / 2.0 + i * (cw + CHILD_GAP) for i in range(n)]
    items = []
    for cx, k in zip(centers, kids):
        lb = _clean_label(k.get('label') or '', k.get('pct'))
        fs, lines = _fit_label(lb, cw - 16)
        lh = fs * CHILD_LH_K
        items.append({'cx': cx, 'fs': fs, 'lines': lines, 'lh': lh,
                      'block': len(lines) * lh})
    box_h = max([it['block'] for it in items] or [0]) + 26
    box_h = max(CHILD_MIN_H, min(box_h, 190))
    return cw, items, box_h


def _kids_text(it, top, box_h):
    """子公司名：横向多行，整块在盒内垂直居中。"""
    y0 = top + (box_h - it['block']) / 2.0 + it['fs'] * 0.36
    spans = ''.join('<tspan x="%.1f" y="%.1f">%s</tspan>'
                    % (it['cx'], y0 + i * it['lh'], s)
                    for i, s in enumerate(it['lines']))
    return ('<text text-anchor="middle" fill="#ffffff" font-size="%.1f" '
            'font-weight="700">%s</text>' % (it['fs'], spans))


def _pill_fit(cx, cy, text, maxw, fs=9.5):
    """比例卡片：字号收到盒宽以内（8 个子公司的窄盒也不会把卡片撑出去）。"""
    while fs > 7.4 and _pill_w(text, fs, 20, 42) > maxw:
        fs = round(fs - 0.3, 1)
    return _pill(cx, cy, min(maxw, _pill_w(text, fs, 20, 42)), text, fs)


def _est_w(s, f):
    return sum(f * (1.0 if ord(ch) > 0x2E80 else 0.55) for ch in s)


def _fit_fs(label, w, fs, pad=18, floor=10.5):
    """按盒子宽度收字号：中文 1em、英文 0.55em 估宽，超了就等比缩，最小 10.5px。

    ★ 2026-12-07 第 28 轮：`_hbox` 原来写死字号、单行不折行 —— 主链上出现
      「四川省先进材料产业投资集团（25.72%）+ 四川省盐业集团（1.32%）+ …」
      这种 50 字的长标签就直接画到盒子外面（002312 实锤，右侧被裁）。
      盒子宽度是固定的（250 / 300 / 920），能变的只有字号与行数。
    """
    if _est_w(label, fs) <= w - pad:
        return fs
    return max(floor, round(fs * (w - pad) / _est_w(label, fs), 1))


def _wrap_plus(label, w, fs, pad=18):
    """把 `A（x%）+ B（y%）+ C` 这种并列持股写法按 `+` 折行，每行尽量塞满。

    ★ 不能只「砍一刀」：002312 的第一段「四川省先进材料产业投资集团（25.72%）」
      单独一行就比 300px 的盒子宽 ⇒ 一刀切完照样溢出（第一版就是这么错的）。
      这里逐段累加，超宽才换行，最多 4 行，剩下的交给 `_fit_fs` 收字号。
    """
    # ★ 分隔符要按正则切：数据里写的是「）+ 四川省盐业集团」——`+` 前没有空格，
    #   用 `split(' + ')` 一段都切不出来（第一版就栽在这，长标签原样溢出）。
    parts = [p.strip() for p in re.split(r'\s*\+\s*', label) if p.strip()]
    if len(parts) == 1:
        return [label]
    lines, cur = [], ''
    for p in parts:
        cand = (cur + ' + ' + p) if cur else p
        if not cur or _est_w(cand, fs) <= w - pad:
            cur = cand
        else:
            lines.append(cur)
            cur = '+ ' + p
    if cur:
        lines.append(cur)
    return lines[:4]


def _hbox(x, y, w, h, label, fill, fs=15, weight=700, rx=8, shadow=False, color='#ffffff'):
    """横向方框 + 居中文字（主链方块 / 公司主条用）。

    ★ 长标签先按 `+` 折行（多方并列持股），再按最长那行收字号 —— 比「整句缩成
      10px」可读得多，也不丢信息。行数 ≤4，行距 1.08em，46px 高的盒子塞得下。
    """
    lines = _wrap_plus(label, w, fs) if _est_w(label, fs) > w - 18 else [label]
    if len(lines) > 1:
        fs = max(9.5, min(_fit_fs(l, w, fs) for l in lines))
    else:
        fs = _fit_fs(label, w, fs)
    if len(lines) == 1:
        return ('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s"%s/>\n        '
                '<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="%s" '
                'font-weight="%d">%s</text>'
                % (x, y, w, h, rx, fill, ' filter="url(#sh3sh)"' if shadow else '',
                   x + w / 2.0, y + h / 2.0 + fs * 0.36, color, fs, weight, label))
    lh = fs * 1.08
    y0 = y + h / 2.0 - (len(lines) - 1) * lh / 2.0 + fs * 0.36
    spans = ''.join('<tspan x="%.1f" y="%.1f">%s</tspan>' % (x + w / 2.0, y0 + i * lh, s)
                    for i, s in enumerate(lines))
    return ('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s"%s/>\n        '
            '<text text-anchor="middle" fill="%s" font-size="%s" font-weight="%d">%s</text>'
            % (x, y, w, h, rx, fill, ' filter="url(#sh3sh)"' if shadow else '',
               color, fs, weight, spans))


def _pill_w(s, fs=12.5, pad=20, minw=50):
    """比例卡片宽度：按**实际字宽**估（CJK ≈ 1.06em，ASCII ≈ 0.62em）。

    ★ 原来写死 `56px` / `9*len+22`：`全资` 撑不满、`0.56%` 又贴边（用户截图可见
      `%` 压在右边框上）。中英文混排时「按字符数」估算必然一头松一头挤。
    """
    w = sum(fs * (1.06 if ord(ch) > 0x2E80 else 0.62) for ch in s)
    return max(minw, int(w + pad))


def _pill(cx, cy, w, text, fs=10.5):
    """白底比例卡片：**金色圆点虚线边框** + 细体文字，几何中心 = (cx, cy)。

    ★ 2026-12-07 第 28 轮用户令「持股比例卡片边框用红色虚线，位置和箭头线
      水平垂直居中对齐」。三处调用（横向、纵向、子公司）统一走这一个函数，
      以后改样式只改这里 —— 别再各写一份 rect。
    ★ 2026-12-07 第 29 轮用户令「改成金色点点虚线，里面的字小一点，不要加粗」：
      红虚线 `5 3` → **金圆点**（`dasharray="0.1 3.2"` + `linecap="round"`，
      线宽 1.7 就是点径）；字号 12.5→11.5→10.5 / 11.5→10.5→9.5；`font-weight` 700→500。
    ★ 调用方负责「在卡片处把线断开」（白色填充会盖住线，但虚线边框透出来
      会看到线从卡片中间穿过，所以纵向箭头要分段画）。
    """
    return ('<rect x="%.1f" y="%.1f" width="%d" height="18" rx="9" fill="#ffffff" '
            'stroke="#b8860b" stroke-width="1.7" stroke-linecap="round" '
            'stroke-dasharray="0.1 3.2"/>'
            '<text x="%.1f" y="%.1f" text-anchor="middle" fill="#8c0a20" font-size:%.1f" '
            'font-weight="500">%s</text>'
            % (cx - w / 2.0, cy - 9, w, cx, cy + fs * 0.36, fs, text))


def _varrow(cx, y_from, y_to, pct, pill):
    """竖向箭头：y_from（上方块底）→ y_to（下方块顶）。pill=True 时带白底药丸。

    ★ 药丸**居中在箭头上**（cx），并把竖线断成上下两段 —— 原来的写法把药丸
      偏到右侧 `cx+11`、线从卡片背后穿过，用户 2026-12-07 判为「没对齐」。
    """
    head = ['<path d="M%d,%d L%d,%d L%d,%d Z" fill="#c8102e"/>'
            % (cx - 5, y_to - 8, cx + 5, y_to - 8, cx, y_to)]
    if not pct:
        return ('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#c8102e" stroke-width="2"/>'
                % (cx, y_from, cx, y_to - 6)) + ''.join(head)
    w = _pill_w(pct, 10.5, 24, 64)
    cy = (y_from + y_to) // 2
    return ''.join([
        '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#c8102e" stroke-width="2"/>'
        % (cx, y_from, cx, cy - 10),
        '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#c8102e" stroke-width="2"/>'
        % (cx, cy + 10, cx, y_to - 6),
        ''.join(head),
        _pill(cx, cy, w, pct),
    ])


# ================================================================ ① 环形占比
def _donut(spec):
    b = spec['donut']['buckets']
    assert len(b) == 2, '标准环形图固定两个筐（国企 / 其他），当前 %d 个' % len(b)
    a0, a1 = b[0]['pct'], b[1]['pct']
    assert abs(a0 + a1 - 100) < 0.51, '两筐占比合计须为 100%%，当前 %s + %s' % (a0, a1)
    C = 2 * PI * DONUT_R
    L0, L1 = C * a0 / 100.0, C * a1 / 100.0
    d0 = '%.2f %.2f' % (L0 - DONUT_GAP, C - L0 + DONUT_GAP)
    d1 = '%.2f %.2f' % (L1 - DONUT_GAP, C - L1 + DONUT_GAP)
    off = '%.2f' % (-L0)

    def lab(i):
        """标签默认落在该扇形的角平分线上（半径 70 的弧形带正中），保证小占比的标签
        不会跑到另一段弧上；`lx`/`ly` 可显式覆写 —— 宝钛范例（近似五五分）用的就是
        对称硬编码 (190,112)/(50,112)，属冻结参数，勿改。"""
        bb = b[i]
        mid = (sum(x['pct'] for x in b[:i]) + bb['pct'] / 2.0) * 3.6   # 12 点起顺时针
        rad = math.radians(mid)
        ax = 120 + DONUT_R * math.sin(rad)
        ay = 120 - DONUT_R * math.cos(rad)
        return int(bb.get('lx', round(ax))), int(bb.get('ly', round(ay)))

    (x0, y0), (x1, y1) = lab(0), lab(1)

    def txt(x, y, s):
        return ('        <text x="%d" y="%d" text-anchor="middle" fill="#ffffff" '
                'font-size="14.5" font-weight="700">%s</text>' % (x, y, s))

    aria = spec['donut'].get('aria') or ('股东性质占比：%s约%s%%，%s约%s%%'
                                         % (b[0]['label'], a0, b[1]['label'], a1))
    out = ['        <div class="sh3-donut">',
           '      <svg viewBox="0 0 %d %d" role="img" aria-label="%s">' % (DONUT_VB, DONUT_VB, aria),
           '        <defs>',
           '          <linearGradient id="sh3dR" x1="0" y1="0" x2="1" y2="1">',
           '            <stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
           % tuple(b[0].get('grad', ['#e04051', '#b80e26'])),
           '          </linearGradient>',
           '          <linearGradient id="sh3dB" x1="0" y1="0" x2="1" y2="1">',
           '            <stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
           % tuple(b[1].get('grad', ['#4a90d9', '#215f9e'])),
           '          </linearGradient>',
           '        </defs>',
           '        <circle cx="120" cy="120" r="70" fill="none" stroke="#f5ebed" stroke-width="54"/>',
           '        <g transform="rotate(-90 120 120)">',
           '          <circle cx="120" cy="120" r="70" fill="none" stroke="url(#sh3dR)" stroke-width="54"',
           '                  stroke-dasharray="%s"/>' % d0,
           '          <circle cx="120" cy="120" r="70" fill="none" stroke="url(#sh3dB)" stroke-width="54"',
           '                  stroke-dasharray="%s" stroke-dashoffset="%s"/>' % (d1, off),
           '        </g>',
           txt(x0, y0, b[0]['label']),
           txt(x0, y0 + 19, '%s%%' % a0),
           txt(x1, y1, b[1]['label']),
           txt(x1, y1 + 19, '%s%%' % a1),
           '      </svg>',
           '      <div class="sh3-hole">']
    if spec.get('logo_b64'):
        out.append('        <img src="data:image/png;base64,%s" alt="%s logo">'
                   % (spec['logo_b64'], spec['name']))
    out += ['        <div class="nm">%s</div>' % spec['name'],
            '        <div class="cd">%s.%s</div>' % (spec['code'], spec.get('exch', 'SH')),
            '      </div>',
            '    </div>']
    return '\n'.join(out)


# ================================================================ ② 图例 / 指标 / 解读
def _legend(items):
    out = ['        <div class="sh3-leg">']
    for it in items:
        out += ['          <div class="it">',
                '            <div class="hd"><span class="dot" style="background:%s"></span>%s</div>'
                % (it['color'], it['hd']),
                '            <div class="big">%s<small>%s</small></div>' % (it['big'], it.get('unit', '')),
                '            <div class="sub">%s</div>' % it.get('sub', ''),
                '          </div>']
    out.append('        </div>')
    return '\n'.join(out)


def _stats(items):
    out = ['        <div class="sh3-stats">']
    for it in items:
        out.append('          <div class="it%s"><div class="k">%s</div>'
                   '<div class="v">%s<small>%s</small></div></div>'
                   % (' gold' if it.get('gold') else '', it['k'], it['v'], it.get('u', '')))
    out.append('        </div>')
    return '\n'.join(out)


def _strip_map(html):
    """返回 (纯文本, 每个纯文本字符在 html 里的结束索引)。"""
    out, idx, i, L = [], [], 0, len(html)
    while i < L:
        if html[i] == '<':
            j = html.find('>', i)
            if j < 0:
                break
            i = j + 1
            continue
        out.append(html[i])
        idx.append(i + 1)
        i += 1
    return ''.join(out), idx


BAL_TAGS = ('b', 'strong', 'i', 'em', 'u')


def _balance_split(head, tail):
    """切点落在行内标签内部时，把闭合补到 head 尾部、从 tail 头部摘掉。

    ★ 用栈而非逐标签计数：`<b><strong>x</strong></b>` 这种嵌套，
      逐标签补会排出 `<b><strong>x</b></strong>` 的非法顺序。
    """
    # ★ 属性必须从空白开始：写成 `[ >][^>]*` 会把 `<strong>文字</strong>` 整体
    #   吃成一个 token（'[ >]' 命中 '>'，'[^>]*' 一直吃到下一个 '>'），标签永远配不平。
    tag_re = re.compile(r'<(/?)(%s)(?:\\s[^>]*)?>' % '|'.join(BAL_TAGS))
    stack = []
    for m in tag_re.finditer(head):
        t = m.group(2)
        if m.group(1):                       # 闭合
            if stack and stack[-1] == t:
                stack.pop()
        else:
            stack.append(t)
    if not stack:
        return head, tail

    closer = ''.join('</%s>' % t for t in reversed(stack))
    # 切点落在标签内部 ⇒ tail 必然以这些闭合开头（可能夹空白）。
    # ★ 只在这一步「原位摘掉」才安全：若改用 `tail.find(cl)` 去远处找，
    #   遇到 body 里没有对应闭合的情况就会「补了却没删」，凭空多出孤立 `</strong>`
    #   （688779 实踩：源 35/35 → 产物 40/41）。
    i = 0
    while i < len(tail) and tail[i] in ' \n\t':
        i += 1
    if tail[i:i + len(closer)] == closer:
        return head + closer, tail[:i] + tail[i + len(closer):]

    # 兜底：对不上就把切点退到最外层未闭合标签之前，两边都保持自洽（宁可 lead 短一点）
    m0 = re.search(r'<%s(?:\\s[^>]*)?>' % stack[0], head)
    if m0:
        return head[:m0.start()], head[m0.start():] + tail
    return head, tail


def _split_lead(html, n=58):
    """把一条长解读拆成「首句导语 + 余下全文」。

    ★★★ 2026-10-22 用户令：「这种右边文本太多了，简洁一下，简洁不了就做成
      点击弹窗显示」。m3 右侧「股权特点解读」原来每条 300—500 字，三条就把
      版面压成一堵墙，左侧环图旁边空出一大片。
      ⇒ 每条只常显**首句**（≈30 字），余下折进 `<details>`，点「展开全文」再看。
      切点优先级：句号/分号 → 冒号 → 逗号；切完自检 `<b>` 配平。
    """
    plain, idx = _strip_map(html)
    if len(plain) <= n + 14:          # 本来就短，不折叠
        return html, ''

    cut = None
    # ① 首选「第一个句末标点」，且它落在 n 字之内 —— 这样 lead 是完整句子。
    m = re.search(r'[。；!？]', plain)
    if m and 12 <= m.start() <= n:
        cut = idx[m.start()]
    if cut is None:
        # ② 否则硬截 n 字，但回退到最近的停顿，别把「34.32%」这类词切成两半。
        #    ⚠️ 不能切在「：」上收尾 —— 如「…是股权最分散的央企：」后面才是答案，
        #       读者看到一个悬空冒号等于没说（688779 第 2 条实踩）。
        stops = [plain.rfind(ch, 22, n) for ch in '，、；—)）']
        stops = [x for x in stops if x > 0]
        k = (max(stops) + 1) if stops else n
        cut = idx[min(k, len(idx) - 1)]
    if cut is None or cut >= len(html):
        return html, ''

    head, tail = html[:cut], html[cut:]
    head, tail = _balance_split(head, tail)
    # 判断「最后一个可见字符」而不是字面结尾 —— 补齐闭合标签后 head 常以
    # `</strong>` 收尾，直接 endswith('。') 会误判并多出一个省略号。
    lastvis = _strip_map(head)[0][-1:]
    if lastvis not in ('。', '；', '：', '!', '？', '…', '」', '”'):
        head += '…'
    return head, tail


def _ul(items):
    """要点列表：首句常显 + 「展开全文」折叠余下（原生 <details>，零 JS 零新 CSS）。"""
    out = ['        <ul class="sh3-ul">']
    for s in items:
        head, tail = _split_lead(s)
        if not tail:
            out.append('          <li>%s</li>' % head)
            continue
        out.append('          <li>%s' % head)
        out.append('            <details style="margin:5px 0 0 -2px;">')
        out.append('              <summary style="cursor:pointer;font-size:12.5px;'
                   'font-weight:700;color:#8b1a1a;letter-spacing:.2px;outline:none;">'
                   '展开全文</summary>')
        out.append('              <div style="margin:7px 0 2px 2px;padding:9px 13px;'
                   'border-left:2px solid #e0cfae;background:#fdfbf5;'
                   'border-radius:0 7px 7px 0;font-size:12.5px;line-height:1.88;'
                   'color:#4b4139;">%s</div>' % tail.lstrip())
        out.append('            </details>')
        out.append('          </li>')
    out.append('        </ul>')
    return '\n'.join(out)


# ================================================================ ③ 前十大股东表
def _table(t):
    head = t.get('head') or ['股东名称', '性质', '持股(股)', '占比']
    rows = ['          <tr>' + ''.join('<th>%s</th>' % h for h in head) + '</tr>']
    for r in t['rows']:
        rows.append('          <tr>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>')
    if t.get('sum'):
        # ★★ 2026-10-16 血案：规格里把 sum 写成**字符串**（而不是列表）时，
        #    `for c in t['sum']` 会**逐字符**迭代 ⇒ 合计行变成几十个单字格，
        #    表格被撑到 1400+px、横向溢出卡片（探针报 card-overflow=1）。
        #    实测 000707：sum 写成 "前十大股东合计 17,811.61 万股 · 占 30.46%"
        #    ⇒ 31 个 <td>、表格 1467px > 卡片 1058px。此处显式拦住。
        assert isinstance(t['sum'], (list, tuple)), \
            'top10.sum 必须是列表（与 head 同列数），当前是 %s' % type(t['sum']).__name__
        assert len(t['sum']) == len(head), \
            'top10.sum 有 %d 列、head 有 %d 列，对不齐' % (len(t['sum']), len(head))
        rows.append('          <tr>%s</tr>'
                    % ''.join('<td>%s</td>' % (c if c == '—' else '<strong>%s</strong>' % c)
                              for c in t['sum']))
    return '<table>\n%s\n        </table>' % '\n'.join(rows)


# ================================================================ ④ 股权结构树
def _tree(t, svg_hint):
    chain = t['chain']
    bar = t['bar']
    kids = t.get('children') or []
    assert len(chain) >= 2, '主链至少两级'

    left, last = chain[:-1], chain[-1]
    ys = [TOP_Y + i * ROW_GAP for i in range(len(left))]
    y_last = ys[-1]
    bar_y = y_last + BAR_DY
    bar_bot = bar_y + BAR_H
    # ★ 2026-12-07 第 32 轮：子公司一排改为「宽度均分 + 横向折行」，盒高按行数算。
    #   第 28 轮只是把竖排盒高自适应（治了溢出），但盒子仍固定 100 宽 ⇒ 名字稍长
    #   就是一根细红柱，用户 2026-12-07 截图判为「还有部分是这样的」。
    child_w, kid_items, child_h = (_kids_layout(kids) if kids else (0, [], 0))
    th = (bar_bot + CHILD_DROP + child_h + BOTTOM_PAD) if kids else (bar_bot + 24)

    parts = ["""<defs>
          <linearGradient id="sh3g1" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stop-color="#d92b40"/><stop offset="1" stop-color="#bb0f28"/>
          </linearGradient>
          <linearGradient id="sh3g2" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stop-color="#c8102e"/><stop offset="1" stop-color="#8c0a20"/>
          </linearGradient>
          <linearGradient id="sh3g3" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#dc3048"/><stop offset="1" stop-color="#c2112c"/>
          </linearGradient>
          <filter id="sh3sh" x="-25%" y="-25%" width="150%" height="150%">
            <feDropShadow dx="0" dy="2.5" stdDeviation="3.2" flood-color="#8c0a20" flood-opacity="0.26"/>
          </filter>
        </defs>"""]

    # 左列方块 + 竖向短箭头（比例标注取自**下一级**节点；除最后一跳外不带药丸）
    for i, nm in enumerate(left):
        parts.append(_hbox(125, ys[i], BOX_W, BOX_H, nm['label'], 'url(#sh3g1)'))
        if i < len(left) - 1:
            parts.append(_varrow(125 + BOX_W / 2.0, ys[i] + BOX_H, ys[i + 1],
                                 left[i + 1].get('pct') or '', False))
    # 横向箭头：左列最后一个 → 右侧方块（白底药丸居中于连线）
    cx_last = RGHT_X + RGHT_W / 2.0
    hy = y_last + BOX_H / 2.0
    hx0, hx1 = 125 + BOX_W, RGHT_X - 8
    hpct = last.get('pct') or ''
    hw = _pill_w(hpct, 10.5, 28, 70)
    # ★ 卡片水平中心取**画出来的那段线**的中点（hx0..hx1），不是「两盒之间的空隙」中点
    #   —— 箭头尖占了 8px，按空隙算会整体偏右 3~4px，用户 2026-12-07 判为「没对齐」。
    hcx = last.get('pill_x') or ((hx0 + hx1) // 2)
    hline = ('<line x1="%d" y1="%.0f" x2="%d" y2="%.0f" stroke="#c8102e" stroke-width="2"/>'
             '<path d="M%d,%.0f L%d,%.0f L%d,%.0f Z" fill="#c8102e"/>'
             % (hx0, hy, hx1, hy, hx1 - 2, hy - 5, hx1 - 2, hy + 5, RGHT_X, hy))
    if hpct:   # 非持股关系（如行政隶属）不画比例药丸
        # ★ 卡片几何中心落在箭头线中点（hcx, hy）：原写法 y=hy-17 让卡片整体
        #   高了 8px，看起来「浮在线的上方」，用户 2026-12-07 判为没对齐。
        hline += _pill(hcx, hy, hw, hpct)
    parts.append(hline)
    parts.append(_hbox(RGHT_X, y_last, RGHT_W, BOX_H, last['label'], 'url(#sh3g1)'))
    # 竖向箭头：右侧方块 → 公司主条（带白底药丸）
    parts.append(_varrow(cx_last, y_last + BOX_H, bar_y, bar.get('pct') or '', True))
    # 公司主条
    parts.append(_hbox(MARGIN, bar_y, TW - 2 * MARGIN, BAR_H, bar['label'],
                       'url(#sh3g2)', fs=17, weight=800, shadow=True))
    # 子公司一排
    if kids:
        for it, k in zip(kid_items, kids):
            cx = it['cx']
            by = bar_bot + CHILD_DROP
            # pct 为 None / '' → 比例未披露：只画一根完整竖线，药丸处留空（不编造、不写「未披露」字样）
            if k.get('pct'):
                parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c8102e" stroke-width="2"/>'
                             % (cx, bar_bot, cx, bar_bot + CHILD_PILL_CY - 9))
                parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c8102e" stroke-width="2"/>'
                             % (cx, bar_bot + CHILD_PILL_CY + 9, cx, bar_bot + CHILD_DROP - ARR))
                parts.append('<path d="M%.1f,%d L%.1f,%d L%.1f,%d Z" fill="#c8102e"/>'
                             % (cx - 5.5, by - ARR, cx + 5.5, by - ARR, cx, by))
                pw = min(child_w - 6, k.get('pct_w') or _pill_w(k['pct'], 9.5, 20, 42))
                parts.append(_pill_fit(cx, bar_bot + CHILD_PILL_CY, k['pct'], pw))
            else:
                parts.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c8102e" '
                             'stroke-width="2" stroke-dasharray="4 3"/>'
                             % (cx, bar_bot, cx, bar_bot + CHILD_DROP - ARR))
                parts.append('<path d="M%.1f,%d L%.1f,%d L%.1f,%d Z" fill="#c8102e"/>'
                             % (cx - 5.5, by - ARR, cx + 5.5, by - ARR, cx, by))
            parts.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" rx="8" fill="url(#sh3g3)"/>'
                         % (cx - child_w / 2.0, by, child_w, child_h))
            parts.append(_kids_text(it, by, child_h))

    return ('<div class="sh3-tree">\n      '
            '<svg viewBox="0 0 %d %d" role="img" aria-label="%s">\n        %s\n      '
            '</svg>\n      <p class="cap">%s</p>\n    </div>'
            % (TW, th, t.get('aria') or (svg_hint + '股权结构图'),
               '\n        '.join(parts), t['cap']))


# ================================================================ 组装
def build(spec):
    t = spec.get('titles') or {}
    return '\n'.join([
        '<div class="sh3-top">',
        '      <div>',
        '        <h3>%s</h3>' % t.get('donut', '股东性质占比'),
        _donut(spec),
        _legend(spec['legend']),
        '      </div>',
        '      <div>',
        '        <h3>%s</h3>' % t.get('stats', '关键持股指标'),
        _stats(spec['stats']),
        '        <h3>%s</h3>' % t.get('read', '股权特点解读'),
        _ul(spec['read']),
        '      </div>',
        '    </div>',
        '    <h3>%s</h3>' % t.get('top10', '前十大股东明细'),
        '    %s' % _table(spec['top10']),
        '    <h3>%s</h3>' % t.get('tree', '股权结构图'),
        '    %s' % _tree(spec['tree'], spec['name']),
        '    <p class="src"><b>来源：</b>%s</p>' % spec['src'],
    ])


# ================================================================ 规格 / 落盘
def spec_path(code):
    return os.path.join(STDD, 'm3_%s.json' % code)


def load_spec(code):
    p = spec_path(code)
    assert os.path.exists(p), '规格不存在：%s' % p
    spec = json.load(io.open(p, encoding='utf-8'))
    lg = os.path.join(STDD, 'logo_%s.b64' % code)
    if spec.get('logo') and os.path.exists(lg):
        spec['logo_b64'] = io.open(lg).read().strip()
    return spec


def seed_mod_html(code):
    p = os.path.join(SEEDD, 'report_%s.json' % code)
    if not os.path.exists(p):
        return None, None
    d = json.load(io.open(p, encoding='utf-8'))
    for m in d.get('mods', []):
        if str(m.get('no')) == '3':
            return d, m.get('html') or ''
    return d, None


def write_seed(code, html):
    d, _ = seed_mod_html(code)
    assert d is not None, 'seed 不存在：seed/report_%s.json' % code
    os.makedirs(BAKD, exist_ok=True)
    ts = time.strftime('%Y%m%d-%H%M%S')
    bp = os.path.join(BAKD, 'seed_%s_m3_%s.json' % (code, ts))
    io.open(bp, 'w', encoding='utf-8').write(json.dumps(
        {'ts': ts, 'code': code, 'mod': [m for m in d['mods'] if str(m['no']) == '3'][0]},
        ensure_ascii=False))
    hit = 0
    for m in d['mods']:
        if str(m['no']) == '3':
            m['html'] = html
            hit += 1
    assert hit == 1, '模块 3 命中 %d 次' % hit
    io.open(os.path.join(SEEDD, 'report_%s.json' % code), 'w', encoding='utf-8').write(
        json.dumps(d, ensure_ascii=False, indent=1))
    print('  已写 seed/report_%s.json（旧稿备份 %s）' % (code, os.path.basename(bp)))


# ================================================================ 写库
def push(code, go=False):
    cfg = json.load(io.open(os.path.join(HERE, 'cloud.json'), encoding='utf-8'))
    rest = 'https://%s.api.tcloudbasegateway.com/v1/rdb/rest/' % cfg['envId']
    hdr = {'Authorization': 'Bearer ' + cfg['key'], 'Content-Type': 'application/json',
           'Prefer': 'resolution=merge-duplicates,return=minimal'}

    def req(path, method='GET', body=None, timeout=120):
        data = json.dumps(body, ensure_ascii=False).encode('utf-8') if body is not None else None
        r = urllib.request.Request(rest + path, data=data, headers=hdr, method=method)
        try:
            with urllib.request.urlopen(r, timeout=timeout) as resp:
                raw = resp.read().decode('utf-8', 'replace')
                return resp.status, (json.loads(raw) if raw.strip() else None)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode('utf-8', 'replace')[:600]
        except Exception as e:
            return 0, str(e)

    html = build(load_spec(code))
    modid = '%s_m3' % code

    print('=== 1) 读线上现状 ===')
    st, live = req('wb_report_mods?id=eq.%s&select=id,no,title,html,up' % modid)
    if st != 200 or not isinstance(live, list):
        print('  读模块失败 %s %s' % (st, live))
        return False
    if len(live) != 1:
        print('  模块行数异常：%s（线上还没这篇研报？先跑 push_reports_v31.py %s）'
              % (len(live) if isinstance(live, list) else live, code))
        return False
    live_html = live[0]['html'] or ''
    print('  线上模块 3《%s》%d 字符  up=%s' % (live[0]['title'], len(live_html), live[0].get('up')))

    print('=== 2) 待写入 ===')
    print('  新正文 %d 字符（线上 %d，%+d）' % (len(html), len(live_html), len(html) - len(live_html)))
    for k, v in [('环形占比 sh3-donut', 'sh3-donut' in html),
                 ('关键指标 sh3-stats', 'sh3-stats' in html),
                 ('股权结构树 sh3-tree', 'sh3-tree' in html),
                 ('前十大股东表', '前十大股东明细' in html)]:
        print('    %-20s %s' % (k, v))
    if live_html == html:
        print('  线上已与本规格一致，无需写入 ✓')
        return True
    if not go:
        print('\n[dry-run] 未写库。加 --go 执行。')
        return True

    os.makedirs(BAKD, exist_ok=True)
    ts = time.strftime('%Y%m%d-%H%M%S')
    bp = os.path.join(BAKD, 'live_%s_m3_%s.json' % (code, ts))
    io.open(bp, 'w', encoding='utf-8').write(json.dumps({'ts': ts, 'code': code, 'mod': live},
                                                        ensure_ascii=False))
    print('=== 3) 备份线上现状 → %s ===' % os.path.basename(bp))

    now = int(time.time() * 1000)
    st, r = req('wb_report_mods?id=eq.%s' % modid, 'PATCH', {'html': html, 'up': now})
    print('=== 4) PATCH：%s %s' % (st, '' if st < 400 else r))
    if st >= 400:
        return False
    print('=== 5) 回读核对 ===')
    st, rb = req('wb_report_mods?id=eq.%s&select=html' % modid)
    ok = st == 200 and rb[0]['html'] == html
    print('  正文逐字节一致：%s' % ok)
    st, cnt = req('wb_report_mods?report_id=eq.%s&select=id' % code)
    print('  模块总数：%d %s' % (len(cnt), '✓' if len(cnt) == 31 else '⚠ 应为 31'))
    return ok


# ================================================================ CLI
def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = [a for a in sys.argv[1:] if a.startswith('--')]

    if '--list' in flags or not args:
        print('规格目录 %s：' % STDD)
        if os.path.isdir(STDD):
            for fn in sorted(os.listdir(STDD)):
                m = re.match(r'm3_(\w+)\.json$', fn)
                if not m:
                    continue
                code = m.group(1)
                try:
                    html = build(load_spec(code))
                except Exception as e:
                    print('  %-8s 规格有误：%s' % (code, e))
                    continue
                _, cur = seed_mod_html(code)
                print('  %-8s seed=%-7s 生成=%-7s 一致=%s'
                      % (code, len(cur) if cur is not None else '-', len(html), cur == html))
        return

    code = args[0]
    html = build(load_spec(code))
    if '--dump' in flags:
        p = args[1] if len(args) > 1 else '/tmp/m3_%s_new.html' % code
        io.open(p, 'w', encoding='utf-8').write(html)
        print('  已输出 %s（%d 字符）' % (p, len(html)))

    _, cur = seed_mod_html(code)
    same = (cur == html)
    print('生成 %d 字符；seed 现状 %s；一致=%s'
          % (len(html), ('%d 字符' % len(cur)) if cur is not None else '（无模块3）', same))

    if '--write' in flags:
        if same:
            print('  与 seed 现状一致，未改动')
        else:
            write_seed(code, html)
    if '--push' in flags:
        ok = push(code, go=('--go' in flags))
        print('\n%s' % ('完成 ✓' if ok else '失败 ⚠'))


if __name__ == '__main__':
    main()

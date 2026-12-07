# -*- coding: utf-8 -*-
"""清爽色系改写：黄 → 奶白 / 雾蓝，暗红渐变 → 纯朱红。

用户 2026-12-07：「整个研报页面黄色的全改成奶白色系；这种渐变的暗红色改成红色，
整体色系帮我选清爽色系，让人一眼看上去就很清爽舒服。」

设计（「雪白 · 朱」）：
  · 饱和金（#c9a227 一族）→ 雾蓝 #5b8ba8 一族：金色在白纸上又暖又闷，换冷调
  · 浅米黄底（#fdf6dd 一族）→ 奶白 #fbfaf6 一族：去掉纸的黄气，留温度
  · 暗红渐变（表头 / hero / essence）→ 纯朱红 #c0392b：与正文加粗同源
  · 图表调色板：金 → 雾蓝，洋红 #d0202f → 朱红 #c0392b

做法：三步替换（渐变 → 单色 → rgba），每步记录该步输入文本里的位置，
还原时按「步骤逆序 + 步内从后往前」改回，必须与原文逐字节相同。
"""
import io
import re
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'cur.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'new.html'

# ---------- ① 整段渐变 → 纯色（必须先于单色替换） ----------
GRAD_MAP = [
    # 表头：深酒红四段渐变（用户图②）
    ('linear-gradient(100deg,#751111 0%,#a82020 42%,#8b1a1a 74%,#6e1414 100%)', '#c0392b'),
    # hero / essence 深红渐变
    ('linear-gradient(135deg,#4a0a15 0%,#c81a33 52%,#d0202f 100%)', '#c0392b'),
    ('linear-gradient(135deg,#4a0a15 0%,#c81a33 55%,#d0202f 100%)', '#c0392b'),
    # th
    ('linear-gradient(135deg,#d0202f,#e43644 60%,#e43644)', '#c0392b'),
    # 各种面板头
    ('linear-gradient(135deg,#a30f24,#d0202f)', '#c0392b'),
    ('linear-gradient(135deg,#a8111f 0%,#d0202f 38%,#e43644 62%,#c9a227 100%)', '#c0392b'),
    ('linear-gradient(110deg,#a8111f 0%,#d0202f 38%,#e43644 62%,#c9a227 100%)', '#c0392b'),
    ('linear-gradient(158deg,#ef4b58 0%,#d0202f 52%,#a8111f 100%)', '#c0392b'),
    ('linear-gradient(135deg,#d0202f,#a30f24)', '#c0392b'),
    ('linear-gradient(135deg,#e43644,#d0202f)', '#c0392b'),
    ('linear-gradient(135deg,#dd3543,#d0202f)', '#c0392b'),
    ('linear-gradient(135deg,#e43644,#a8111f)', '#c0392b'),
    # 卡片顶条 / 装饰条里的红金混合 → 红蓝（雾蓝替代金）
    ('linear-gradient(90deg,#d0202f,#c9a227,#d0202f,#d0202f)', 'linear-gradient(90deg,#c0392b,#7aa6c0,#c0392b,#c0392b)'),
    ('linear-gradient(90deg,#d0202f,#c9a227,#00b0f0,#d0202f)', 'linear-gradient(90deg,#c0392b,#7aa6c0,#2f7fa6,#c0392b)'),
    ('linear-gradient(90deg,#d0202f,#c9a227,#00b0f0)', 'linear-gradient(90deg,#c0392b,#7aa6c0,#2f7fa6)'),
    ('linear-gradient(90deg,#c8102e,#d4541f 32%,#c9a227 68%,#e8d5a2)', 'linear-gradient(90deg,#c0392b,#d4713a 32%,#7aa6c0 68%,#dbe7ee)'),
    ('linear-gradient(90deg,#c8102e,#d4541f 34%,#c9a227 70%,#e8d5a2)', 'linear-gradient(90deg,#c0392b,#d4713a 34%,#7aa6c0 70%,#dbe7ee)'),
    ('linear-gradient(180deg,#c8102e,#c9a227)', 'linear-gradient(180deg,#c0392b,#7aa6c0)'),
    ('linear-gradient(180deg,#d0202f,#c9a227)', 'linear-gradient(180deg,#c0392b,#7aa6c0)'),
    ('linear-gradient(180deg,#d0202f,#c9a227,#d0202f)', 'linear-gradient(180deg,#c0392b,#7aa6c0,#c0392b)'),
    ('linear-gradient(180deg,#c9a227,rgba(230,197,88,.25))', 'linear-gradient(180deg,#7aa6c0,rgba(122,166,192,.25))'),
    ('linear-gradient(180deg,#c9a227,#8b1a1a)', 'linear-gradient(180deg,#7aa6c0,#8b1a1a)'),
    ('linear-gradient(180deg,#d9b45c 0%,#c9a227 44%,#a82020 100%)', 'linear-gradient(180deg,#9dc0d4 0%,#7aa6c0 44%,#a82020 100%)'),
    ('linear-gradient(180deg,#a82020 0%,#8b1a1a 58%,#c9a227 100%)', 'linear-gradient(180deg,#a82020 0%,#8b1a1a 58%,#7aa6c0 100%)'),
    ('linear-gradient(180deg,#dd5560,#d0202f)', 'linear-gradient(180deg,#d05a4a,#c0392b)'),
    ('linear-gradient(180deg,#a8111f,#e0606c)', 'linear-gradient(180deg,#a83024,#e0705f)'),
    ('linear-gradient(90deg,#e0c268,#c9a227)', 'linear-gradient(90deg,#9dc0d4,#5b8ba8)'),
    ('linear-gradient(90deg,#e2495c,#c8102e)', 'linear-gradient(90deg,#d4553f,#b32d22)'),
    ('linear-gradient(90deg,#e43644,#c8102e)', 'linear-gradient(90deg,#d4553f,#b32d22)'),
    ('linear-gradient(135deg,#c9a227,#e6c558,#c9a227)', 'linear-gradient(135deg,#5b8ba8,#8fb6cc,#5b8ba8)'),
    ('linear-gradient(135deg,#d0202f,#d8353f)', 'linear-gradient(135deg,#c0392b,#d4553f)'),
    ('linear-gradient(120deg,rgba(201,162,39,.12),rgba(201,162,39,.035))', 'linear-gradient(120deg,rgba(91,139,168,.10),rgba(91,139,168,.03))'),
    ('linear-gradient(120deg,rgba(201,162,39,.13),rgba(201,162,39,.04))', 'linear-gradient(120deg,rgba(91,139,168,.11),rgba(91,139,168,.035))'),
    ('linear-gradient(180deg,#fcfcfc,#fefefe)', 'linear-gradient(180deg,#ffffff,#ffffff)'),
    ('linear-gradient(180deg,#fcfcfc,#f0efed)', 'linear-gradient(180deg,#fdfcfa,#f4f2ec)'),
    # 表格 hover 的米黄条纹 → 奶白
    ('linear-gradient(100deg,rgba(249,245,236,1) 0%,rgba(243,237,224,.95) 60%,rgba(249,245,236,.9) 100%)',
     'linear-gradient(100deg,rgba(250,249,245,1) 0%,rgba(243,241,234,.95) 60%,rgba(250,249,245,.9) 100%)'),
]

# ---------- ② 单色：饱和金 → 雾蓝 ----------
GOLD_MAP = {
    '#c9a227': '#5b8ba8', '#b08a1f': '#4a7a96', '#8a5a12': '#3f6b85',
    '#8a6a0e': '#3f6b85', '#a8862c': '#4a7a96', '#a8861a': '#4a7a96',
    '#b98f1f': '#4a7a96', '#d8b64a': '#5b8ba8', '#d9b45c': '#5b8ba8',
    '#e0c268': '#6f9cb8', '#d4a830': '#5b8ba8', '#9a7518': '#3f6b85',
    '#e7c65c': '#7aa6c0', '#d9b84e': '#5b8ba8', '#8a7016': '#3f6b85',
    '#8a6a12': '#3f6b85', '#8a6d10': '#3f6b85', '#a07a25': '#4a7a96',
    '#96702a': '#3f6b85', '#7a5a20': '#33586e', '#6a5a2e': '#33586e',
    '#a08a5a': '#4a7a96', '#c1651a': '#c97a4a', '#ed7c2b': '#d98a5c',
    '#d4541f': '#c97a4a', '#e6c558': '#7aa6c0', '#9a6b45': '#8a6a55',
    '#e8b8b8': '#e8d0d0',
    '#5a5148': '#57575d',   # 暖褐灰链接 → 中性灰
}

# ---------- ③ 单色：浅米黄 → 奶白 ----------
CREAM_MAP = {
    '#fdf6dd': '#fbfaf6', '#f0ead9': '#f6f4ee', '#f9f4e8': '#fbfaf6',
    '#e8d5a2': '#f0ece3', '#f0e6c4': '#f4f1e9', '#fff5e0': '#fdfcf9',
    '#ffe8c2': '#fdfcf9', '#fff4dc': '#fdfcf9', '#e0cb96': '#e8e3d8',
    '#f9f4e9': '#fbfaf6', '#f2ebdb': '#f6f4ee', '#f3ecdc': '#f6f4ee',
    '#ece3d1': '#f0ece3', '#d8d0bf': '#e4e0d6', '#eadfbf': '#f2efe8',
    '#f1e8d2': '#f6f4ee', '#cdbf9a': '#dcd7c9', '#fff8ec': '#fdfcf9',
    '#f3e2bd': '#f6f4ee', '#ecd9a8': '#f0ece3', '#e8d9b0': '#f0ece3',
    '#ffe9b8': '#fdfcf9', '#fdf6e4': '#fbfaf6', '#fdf8ec': '#fbfaf6',
    '#eadfc0': '#f2efe8', '#fdf5e4': '#fbfaf6', '#f0e0b8': '#f4f1e9',
    '#fff8e8': '#fdfcf9', '#f0e3c2': '#f4f1e9', '#f4e0a4': '#f8f6f0',
    '#fdf1e7': '#fdfbf8', '#f7f0e4': '#faf9f5', '#f0e2d6': '#f6f4ee',
    '#f7f2e6': '#faf9f5', '#ded4bf': '#e6e2d8', '#ddd2bd': '#e6e2d8',
    '#f7efe1': '#faf9f5', '#f0e6d2': '#f6f4ee', '#f2ece0': '#f6f4ee',
    '#efe9dc': '#f6f4ee', '#e6dcc6': '#eeebe3', '#efe9e1': '#f1efe9',
    '#f5f1e8': '#faf9f5', '#fdfaf0': '#fdfcf9', '#fbf7ec': '#fbfaf6',
    '#f7f3ea': '#faf9f5',
}

# ---------- ④ 红系统一（洋红 → 朱红） ----------
RED_MAP = {
    '#d0202f': '#c0392b', '#c8102e': '#b32d22', '#a8111f': '#9e2a1f',
    '#a30f24': '#96281e', '#c81a33': '#b8322a', '#e43644': '#d4553f',
    '#d8353f': '#cf4436', '#dd3543': '#d14034', '#ef4b58': '#dc5a48',
    '#dd5560': '#d05a4a', '#4a0a15': '#8f2a20', '#751111': '#a83024',
    '#8b1a1a': '#9e2a1f', '#6e1414': '#8f2a20', '#7a1010': '#8f2a20',
    '#8a1a14': '#96281e', '#a5232f': '#a83024', '#a3122a': '#96281e',
    '#921019': '#8f2a20',
}

# ---------- ⑤ rgba ----------
# (旧 r, g, b) → 新前缀
RGBA_MAP = [
    ((201, 162, 39), 'rgba(91,139,168'),     # 金 → 雾蓝
    ((230, 197, 88), 'rgba(122,166,192'),    # 亮金 → 浅雾蓝
    ((193, 145, 31), 'rgba(74,122,150'),
    ((232, 200, 92), 'rgba(122,166,192'),
    ((156, 122, 20), 'rgba(63,107,133'),
    ((152, 117, 24), 'rgba(63,107,133'),
    ((255, 232, 170), 'rgba(214,232,242'),   # 浅金 → 冰蓝
    ((196, 185, 163), 'rgba(196,199,204'),   # 灰米 → 中性灰
    ((216, 208, 191), 'rgba(206,209,214'),
    ((208, 32, 47), 'rgba(192,57,43'),       # 洋红 → 朱红
    ((200, 16, 46), 'rgba(179,45,34'),
    ((168, 17, 31), 'rgba(158,42,31'),
    ((163, 15, 36), 'rgba(150,40,30'),
    ((90, 81, 72), 'rgba(90,90,96'),         # 暖褐灰 → 中性灰
]


def step_grad(txt):
    """一次性替换所有整段渐变（长串优先，避免被短串截断）。

    ★ 记录的是**输入文本**（src）坐标 —— 与 revert 的坐标系一致：
      revert 从前往后还原，处理到第 i 处时前 pos_i 已恢复成 src 前缀，pos_i 直接可用。
    """
    recs = []
    pairs = sorted(GRAD_MAP, key=lambda p: -len(p[0]))
    lookup = {k.lower(): v for k, v in pairs}
    pat = re.compile('|'.join(re.escape(k) for k, _ in pairs), re.I)

    def fn(m):
        rep = lookup[m.group(0).lower()]
        recs.append((m.start(), m.group(0), rep))
        return rep

    return pat.sub(fn, txt), recs


def step_hex(txt):
    recs = []
    table = {}
    table.update(GOLD_MAP)
    table.update(CREAM_MAP)
    table.update(RED_MAP)

    def fn(m):
        raw = m.group(0)
        key = raw.lower()
        if key in table:
            rep = table[key]
            if raw[1:].isupper():
                rep = '#' + rep[1:].upper()
            recs.append((m.start(), raw, rep))
            return rep
        return raw

    return re.sub(r'#[0-9a-fA-F]{6}\b', fn, txt), recs


def step_rgba(txt):
    """一次性替换所有 rgba 三色分量"""
    recs = []
    lookup = {rgb: rep for rgb, rep in RGBA_MAP}

    pat = re.compile(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,')

    def fn(m):
        key = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if key not in lookup:
            return m.group(0)
        new = lookup[key] + ','
        recs.append((m.start(), m.group(0), new))
        return new

    return pat.sub(fn, txt), recs


def revert(txt, recs):
    """还原（recs 位置基于该步输入文本）。

    ★ 必须**从前往后**：每还原一处，该处长度变化被撤销，后面各处的坐标自动回到
      输入文本的坐标系，所以直接用 pos 即可，不需要累积 delta。
      （从后往前才需要 delta，且方向极易写反 —— 别改。）
    """
    recs = sorted(recs, key=lambda x: x[0])
    for pos, old, new in recs:
        seg = txt[pos:pos + len(new)]
        assert seg == new, '位置漂移 @%d: %r != %r' % (pos, seg, new)
        txt = txt[:pos] + old + txt[pos + len(new):]
    return txt


def main():
    src = io.open(SRC, encoding='utf-8').read()

    t1, r1 = step_grad(src)
    t2, r2 = step_hex(t1)
    out, r3 = step_rgba(t2)

    # 反向自检：out → t2 → t1 → src，必须逐字节相同
    b2 = revert(out, r3)
    assert b2 == t2, 'rgba 还原失败'
    b1 = revert(b2, r2)
    assert b1 == t1, 'hex 还原失败'
    b0 = revert(b1, r1)
    assert b0 == src, 'grad 还原失败'

    io.open(OUT, 'w', encoding='utf-8').write(out)
    print('替换 %d 处（渐变 %d / 单色 %d / rgba %d），反向还原逐字节一致 ✓'
          % (len(r1) + len(r2) + len(r3), len(r1), len(r2), len(r3)))
    print('原 %d 字节 → 新 %d 字节' % (len(src), len(out)))

    left = re.findall(r'#(?:c9a227|b08a1f|e6c558|fdf6dd|a8862c|d0202f|a8111f)', out, re.I)
    print('残留旧色:', len(left))


if __name__ == '__main__':
    main()

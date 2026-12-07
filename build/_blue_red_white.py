# -*- coding: utf-8 -*-
"""研报页：蓝 → 浅蓝；表格边框线 → 红；表格底 → 纯白（2026-12-07 用户令）。

用户令：
  「蓝色改成浅蓝色，@image#1 表格下边框线这些都换成红色，背景色改成白色」

口径：
  · 蓝：雾蓝 #5b8ba8 一族整体提亮成浅蓝（明度 +8~12%，饱和度略提，白底上更透）
  · 表格线：行分隔线 / 外框 / 表头下沿 / 末行上沿，全部换朱红系（与表头 #c0392b 同源）
  · 表格底：米黄斑马纹 → 纯白 #fff（用户说「背景色改成白色」，语境就是这张表格）
  ★ 顺序不能反：先把表格里的 rgba(91,139,168,.35) 改红，再做全局蓝映射，
    否则那条末行线会先被染成浅蓝、再按蓝值找不到。
  ★ 每一步都做反向还原逐字节自检。
"""
import io
import re
import sys

# ---------------------------------------------------------------- 第零步：纸底
# 用户说「背景色改成白色」—— 表格底已全白（见下），纸底也一并提亮到近白，
# 否则表格比纸更白、像贴上去的一块。
# ★ 只改 body/html 的底色与渐变，**不碰**卡片底（已是 #ffffff→#fefefe）与
#   表头文字色 `color:#faf9f5`（同一个色值，语义完全不同）。
PAPER = [
    ("linear-gradient(180deg,#fdfcfa,#f4f2ec)",
     "linear-gradient(180deg,#ffffff,#f6f6f8)", None),
    ("background-color:#faf9f5 !important;",
     "background-color:#fcfcfd !important;", None),
    ("linear-gradient(180deg,#faf9f5 0%,#f6f4ee 55%,#f6f4ee 100%)",
     "linear-gradient(180deg,#ffffff 0%,#fafafb 55%,#fafafb 100%)", None),
]


def step_simple(txt, table):
    """通用：一次性扫描替换 + 记录最终文本坐标。"""
    pairs = sorted(table, key=lambda x: -len(x[0]))
    lut = {o: n for o, n, _ in pairs}
    pat = re.compile('|'.join(re.escape(o) for o, _, _ in pairs))
    recs = []
    out = []
    last = 0
    cur = 0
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


# ---------------------------------------------------------------- 第一步：表格
# (old, new, 期望命中次数 or None=全部)
TABLE_RED = [
    # ---- 生效段（.card table 覆盖规则）----
    ("border:1px solid rgba(196,199,204,.7) !important;\n    border-top:1px solid rgba(196,199,204,.7) !important;",
     "border:1px solid rgba(192,57,43,.42) !important;\n    border-top:1px solid rgba(192,57,43,.42) !important;", None),
    ("background:rgba(251,248,242,.94) !important;background-image:none !important;",
     "background:#fff !important;background-image:none !important;", None),
    ("border-bottom:1px solid rgba(91,139,168,.55) !important;",
     "border-bottom:1px solid rgba(226,104,84,.92) !important;", None),
    ("border:none !important;border-bottom:1px solid rgba(206,209,214,.65) !important;",
     "border:none !important;border-bottom:1px solid rgba(192,57,43,.32) !important;", None),
    ("background:rgba(245,241,232,.62) !important;background-image:none !important;",
     "background:#fff !important;background-image:none !important;", None),
    ("background:rgba(255,253,248,.92) !important;background-image:none !important;",
     "background:#fff !important;background-image:none !important;", None),
    ("box-shadow:inset 0 1px 0 0 rgba(91,139,168,.35);",
     "box-shadow:inset 0 1px 0 0 rgba(192,57,43,.32);", None),
    ("box-shadow:inset 0 1px 0 0 rgba(91,139,168,.35),inset 3px 0 0 0 rgba(139,26,26,.3);",
     "box-shadow:inset 0 1px 0 0 rgba(192,57,43,.32),inset 3px 0 0 0 rgba(139,26,26,.3);", None),
    ("box-shadow:inset 0 1px 0 0 rgba(91,139,168,.35),inset 3px 0 0 0 #9e2a1f !important;",
     "box-shadow:inset 0 1px 0 0 rgba(192,57,43,.32),inset 3px 0 0 0 #9e2a1f !important;", None),
    # 首列米色渐变 → 白
    ("background:linear-gradient(100deg,rgba(245,241,232,.98) 0%,rgba(239,233,220,.88) 62%,rgba(245,241,232,.7) 100%) !important;\n    background-image:linear-gradient(100deg,rgba(245,241,232,.98) 0%,rgba(239,233,220,.88) 62%,rgba(245,241,232,.7) 100%) !important;",
     "background:#fff !important;\n    background-image:none !important;", None),
    ("background:linear-gradient(100deg,rgba(250,249,245,1) 0%,rgba(243,241,234,.95) 60%,rgba(250,249,245,.9) 100%) !important;\n    background-image:linear-gradient(100deg,rgba(250,249,245,1) 0%,rgba(243,241,234,.95) 60%,rgba(250,249,245,.9) 100%) !important;",
     "background:rgba(192,57,43,.045) !important;\n    background-image:none !important;", None),
    ("background:rgba(255,253,248,.99) !important;background-image:none !important;",
     "background:rgba(192,57,43,.045) !important;background-image:none !important;", None),
    # ---- 基础段（table / td / 斑马 / hover，打印与其它容器也会用）----
    ("border:1px solid #e8e7e5;background:#fff;",
     "border:1px solid rgba(192,57,43,.38);background:#fff;", None),
    ("border:none;border-bottom:1px solid #f2f2f2;",
     "border:none;border-bottom:1px solid rgba(192,57,43,.26);", None),
    ("background:linear-gradient(180deg,#fbfbfb,#fdfdfd);",
     "background:#fff;", None),
    ("background:linear-gradient(90deg,#fdfcf9,#fdfcf9)!important;",
     "background:rgba(192,57,43,.035)!important;", None),
]

# ---------------------------------------------------------------- 第二步：蓝
BLUE_HEX = {
    '#5b8ba8': '#7cb6de',   # 主雾蓝 → 浅蓝
    '#7aa6c0': '#a3d1ee',   # 浅雾蓝 → 更浅
    '#4a7a96': '#5d9fc9',   # 深雾蓝
    '#3f6b85': '#4a8cba',   # 更深（卡片 h3 标题色）
    '#33586e': '#3a729b',   # 正文/声明（保持 4.5:1 对比）
    '#1f4e79': '#5aa7dd',   # 三色条 --acc-b
    '#2f7fa6': '#5aa9d4',   # 图表系列蓝
    '#9dc0d4': '#bfdcf0',
    '#8fb6cc': '#b3d5ec',
    '#dbe7ee': '#e8f4fc',
    '#cde0eb': '#ddeefa',
    '#bed8e5': '#d6e9f6',
    '#dbe9f1': '#e8f4fc',
    '#d7e6ef': '#e6f2fb',
    '#eaf1f8': '#f2f9fe',
    '#eaf1fd': '#f4fafe',
    '#1f5fa8': '#2e8ac9',
    '#2b5fc7': '#4a95d9',
    '#00b0f0': '#7fd0f5',
}

BLUE_RGBA = {
    (91, 139, 168): (124, 182, 222),
    (122, 166, 192): (163, 209, 238),
    (74, 122, 150): (93, 159, 201),
    (63, 107, 133): (74, 140, 186),
    (51, 88, 110): (58, 114, 155),
    (31, 78, 121): (90, 167, 221),
    (47, 127, 166): (90, 169, 212),
    (157, 192, 212): (191, 220, 240),
    (143, 182, 204): (179, 213, 236),
    (219, 231, 238): (232, 244, 252),
    (214, 232, 242): (232, 244, 252),
}


def revert(txt, recs):
    """反向还原：recs 是 (位置, 旧串, 新串)，位置基于该步**输入**文本。"""
    recs = sorted(recs, key=lambda x: x[0])
    for pos, old, new in reversed(recs):
        assert txt[pos:pos + len(new)] == new, '还原漂移 @%d' % pos
        txt = txt[:pos] + old + txt[pos + len(new):]
    return txt


def step_table(txt):
    """一次性扫描替换（长串优先，避免「末行 box-shadow」被「通用 box-shadow」前缀截断）。

    ★ 记录的是**最终文本**坐标（cur 累计），不是替换前坐标 —— 逐条顺序替换的写法
      会让不同 old 的记录落在不同坐标系里（第 2 条可能命中第 1 条匹配点之前的位置），
      反向还原必然漂移。
    """
    pairs = sorted(TABLE_RED, key=lambda x: -len(x[0]))
    lut = {o: n for o, n, _ in pairs}
    pat = re.compile('|'.join(re.escape(o) for o, _, _ in pairs))
    recs = []
    out = []
    last = 0
    cur = 0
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


def step_hex_blue(txt):
    """hex 蓝 → 浅蓝。★ 本组新旧都是 7 字符 ⇒ 长度不变，位置可直接复用。"""
    recs = []
    pat = re.compile('|'.join(re.escape(k) for k in sorted(BLUE_HEX, key=len, reverse=True)), re.I)
    lut = {k.lower(): v for k, v in BLUE_HEX.items()}

    def fn(m):
        rep = lut[m.group(0).lower()]
        recs.append((m.start(), m.group(0), rep))
        return rep
    return pat.sub(fn, txt), recs


def step_rgba_blue(txt):
    """rgba(91,139,168 → rgba(124,182,222（会变长，必须独立成步以便还原）。"""
    recs = []
    pat = re.compile(r'rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?=\s*[,)])')
    out = []
    last = 0
    cur = 0        # 已拼出的长度 = 该条在**最终文本**里的位置（还原必须用这个坐标）
    for m in pat.finditer(txt):
        key = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if key not in BLUE_RGBA:
            continue
        nr, ng, nb = BLUE_RGBA[key]
        rep = 'rgba(%d,%d,%d' % (nr, ng, nb)
        out.append(txt[last:m.start()])
        cur += m.start() - last
        out.append(rep)
        recs.append((cur, m.group(0), rep))
        cur += len(rep)
        last = m.end()
    out.append(txt[last:])
    return ''.join(out), recs


def main():
    src_path, dst_path = sys.argv[1], sys.argv[2]
    src = io.open(src_path, encoding='utf-8').read()

    t0, r0 = step_simple(src, PAPER)
    t1, r1 = step_table(t0)
    t2, r2 = step_hex_blue(t1)
    t3, r3 = step_rgba_blue(t2)

    # 反向还原自检（逐步回退，每一步独立坐标系）
    back3 = revert(t3, r3)
    assert back3 == t2, 'rgba 步还原失败'
    back2 = revert(back3, r2)
    assert back2 == t1, 'hex 步还原失败'
    back1 = revert(back2, r1)
    assert back1 == t0, '表格步还原失败'
    back0 = revert(back1, r0)
    assert back0 == src, '纸底步还原失败'

    io.open(dst_path, 'w', encoding='utf-8').write(t3)

    print('纸底替换 %d 处' % len(r0))
    print('表格替换 %d 处' % len(r1))
    print('蓝色替换 %d 处（hex %d / rgba %d）' % (len(r2) + len(r3), len(r2), len(r3)))
    print('反向还原自检：三步均逐字节一致 ✓')
    print('字节 %d → %d' % (len(src), len(t3)))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""
第 21 轮（2026-12-07）：研报页「背景改纯白 + 表格右框取消 / 下框加粗改浅红」

用户令：
  ① 研报这个背景色改成单纯白色
  ② 所有表格右边框取消，下边框加粗，颜色用浅红色

背景「不白」的四个来源（缺一不可）：
  a. html / body 的 background-color 是 #fcfcfd（冷调近白）
  b. body 上压了 4 层 background-image —— 其中 rgba(64,132,202,.10) 那颗
     蓝径向光斑就是截图里右下角那团淡蓝
  c. #rpt-paper 固定层（56px 网格 + 柔光 + 暗角 + 26 颗浮尘）
  d. .bg-orbs 四个 blur(60px) 光球（红/蓝各二）
只改 a、b 会剩网格和光球；只改 c、d 会剩 #fcfcfd 冷调底 ⇒ 四处全关。
卡片也一并转纯白（奶白卡压纯白纸会像贴纸），靠边框+投影分层。

表格：
  · 右边框只有一条 —— 表格容器自己的 border（单元格没有 border-right），
    截图 x=1297 那条 #e7afa8 竖线就是它
  · 下边框原来 1px rgba(192,57,43,.32)（≈ #ebc0bb，很淡），
    现在 2px 实色浅红 #eba9a2；末行原本用 inset box-shadow 补线，
    会与容器底框叠成双线 ⇒ 去掉

★★ 实现方式：**一次性扫描 + 记录最终坐标**（不逐条 replace）。
   上一版逐条 replace 后反向还原失败：`border-bottom:2px solid #b8322a`
   换成 `#eba9a2` 时会把前面几步刚写进去的同名产物一起吃掉，
   反向 `new→old` 连带改错别处。改成单趟扫描后每条替换的产物互不干扰，
   反向按记录坐标从后往前逐条还原，逐字节比对必然成立。
"""
import io, sys, os, re

SRC = '_work/online2.html'
DST = '_work/new3.html'

# 浅红：比原来 32% 红实一档，2px 下能看清，又不抢表头的深红
LINE = '#eba9a2'

PAIRS = [
    # ---------------------------------------------------------- 一、背景纯白
    # a. html / body 底色
    ('html{\n    background-color:#fcfcfd !important;\n  }',
     'html{\n    background-color:#ffffff !important;\n  }'),

    # b. body 四层渐变（含蓝光斑）→ 关掉
    ('''body{
    background-color:#fcfcfd !important;
    background-image:
      radial-gradient(1100px 560px at 8% -5%, rgba(60,72,96,.10), transparent 55%),
      radial-gradient(950px 520px at 96% 10%, rgba(139,26,26,.075), transparent 55%),
      radial-gradient(900px 700px at 50% 112%, rgba(64,132,202,.10), transparent 55%),
      linear-gradient(180deg,#ffffff 0%,#fafafb 55%,#fafafb 100%) !important;
    background-attachment:fixed,fixed,fixed,scroll !important;
  }''',
     '''body{
    background-color:#ffffff !important;
    /* 2026-12-07 第 21 轮：用户令「背景改单纯白色」—— 四层渐变全部关掉；
       那颗 rgba(64,132,202,.10) 蓝光斑就是截图里右下角的淡蓝团。 */
    background-image:none !important;
  }'''),

    # c. 纸纹固定层（网格 / 柔光 / 暗角 / 浮尘）整层关
    ('''#rpt-paper{
    position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden;''',
     '''#rpt-paper{
    /* 2026-12-07 第 21 轮：纸纹层（网格+柔光+暗角+浮尘）整层关闭。
       用 display:none 而不是删节点 —— 要回滚只改这一行。 */
    display:none !important;
    position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden;'''),

    # d. 四个光球
    ('.bg-orbs{position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden;}',
     '.bg-orbs{display:none !important;position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden;}'),

    # 卡片：奶白渐变 → 纯白，边框加深一档补回分层
    ('''.card{
    background:linear-gradient(180deg,rgba(253,251,246,.97),rgba(251,248,242,.94)) !important;
    border:1px solid rgba(196,199,204,.55) !important;''',
     '''.card{
    background:#ffffff !important;background-image:none !important;
    border:1px solid rgba(196,199,204,.85) !important;'''),

    # 结论块
    ('''#verdict{
    background:linear-gradient(180deg,rgba(253,251,246,.97),rgba(251,248,242,.94)) !important;''',
     '''#verdict{
    background:#ffffff !important;background-image:none !important;'''),

    # 顶部工具条：奶白玻璃 → 白玻璃
    ('''.rbar{
    background:rgba(251,248,242,.94) !import''',
     '''.rbar{
    background:rgba(255,255,255,.96) !import'''),

    # ---------------------------------------------------------- 二、表格边框
    # 主题 th 下沿（#b8322a）→ 浅红
    ('border-bottom:2px solid #b8322a',
     'border-bottom:2px solid ' + LINE),

    # 容器：右边框取消、下边框 2px 浅红、其余三边统一浅红
    ('''  .card table{
    border-collapse:separate !important;border-spacing:0;
    border:1px solid rgba(192,57,43,.42) !important;
    border-top:1px solid rgba(192,57,43,.42) !important;
    border-radius:0 !important;overflow:hidden;''',
     '''  .card table{
    border-collapse:separate !important;border-spacing:0;
    /* 2026-12-07 第 21 轮：用户令「右边框取消，下边框加粗用浅红色」 */
    border:1px solid ''' + LINE + ''' !important;
    border-top:1px solid ''' + LINE + ''' !important;
    border-right:none !important;
    border-bottom:2px solid ''' + LINE + ''' !important;
    border-radius:0 !important;overflow:hidden;'''),

    # 单元格行分隔线 1px@32% → 2px 实色浅红
    ('border:none !important;border-bottom:1px solid rgba(192,57,43,.32) !important;',
     'border:none !important;border-bottom:2px solid ' + LINE + ' !important;'),

    # 表头下沿：跟随同一口径
    ('border-bottom:1px solid rgba(226,104,84,.92) !important;',
     'border-bottom:2px solid ' + LINE + ' !important;'),

    # 末行：容器已有 2px 底框，inset 那条会叠成双线
    ('''    border-bottom:none !important;
    box-shadow:inset 0 1px 0 0 rgba(192,57,43,.32);''',
     '''    border-bottom:none !important;
    box-shadow:none;'''),

    ('    box-shadow:inset 0 1px 0 0 rgba(192,57,43,.32),inset 3px 0 0 0 rgba(139,26,26,.3);',
     '    box-shadow:inset 3px 0 0 0 rgba(139,26,26,.3);'),

    ('    box-shadow:inset 0 1px 0 0 rgba(192,57,43,.32),inset 3px 0 0 0 #9e2a1f !important;',
     '    box-shadow:inset 3px 0 0 0 #9e2a1f !important;'),

    # 主题层（不在 .card 里的表格也走这条），各 2 处
    ('border:1px solid rgba(192,57,43,.38);background:#fff;',
     'border:1px solid ' + LINE + ';border-right:none;border-bottom:2px solid ' + LINE + ';background:#fff;'),

    ('td{padding:9px 12px;border:none;border-bottom:1px solid rgba(192,57,43,.26)',
     'td{padding:9px 12px;border:none;border-bottom:2px solid ' + LINE),
]


def run(src):
    """一次性扫描：长串优先匹配，构建输出时累计 cur 记最终坐标。"""
    # 长串优先，避免短串抢先吃掉长串的前缀
    ordered = sorted(range(len(PAIRS)), key=lambda i: -len(PAIRS[i][0]))
    pat = re.compile('|'.join(re.escape(PAIRS[i][0]) for i in ordered))
    lookup = {PAIRS[i][0]: (i, PAIRS[i][1]) for i in range(len(PAIRS))}

    out, recs, last, cur = [], [], 0, 0
    hits = {}
    for m in pat.finditer(src):
        idx, rep = lookup[m.group(0)]
        out.append(src[last:m.start()])
        recs.append((cur + (m.start() - last), m.group(0), rep))
        out.append(rep)
        cur += (m.start() - last) + len(rep)
        last = m.end()
        hits[idx] = hits.get(idx, 0) + 1
    out.append(src[last:])
    return ''.join(out), recs, hits


def revert(txt, recs):
    for pos, old, new in reversed(recs):
        seg = txt[pos:pos + len(new)]
        assert seg == new, '坐标失配 @%d\n  期望 %r\n  实际 %r' % (pos, new[:60], seg[:60])
        txt = txt[:pos] + old + txt[pos + len(new):]
    return txt


def main():
    if not os.path.exists(SRC):
        print('缺 %s' % SRC); sys.exit(1)
    src = io.open(SRC, encoding='utf-8').read()
    print('原文件 %d 字节' % len(src))

    out, recs, hits = run(src)
    print('\n[替换清单]')
    for i, (old, new) in enumerate(PAIRS):
        n = hits.get(i, 0)
        flag = '✓' if n else '✗'
        print('  %s %2d 处  %s' % (flag, n, old[:56].replace('\n', '⏎')))
    miss = [i for i in range(len(PAIRS)) if i not in hits]
    if miss:
        print('\n有 %d 条未命中，中止' % len(miss)); sys.exit(1)

    print('\n[自检] 按记录坐标反向还原')
    back = revert(out, recs)
    if back != src:
        for i in range(min(len(back), len(src))):
            if back[i] != src[i]:
                print('  ✗ 首个差异 @%d' % i)
                print('    原:', repr(src[max(0, i - 60):i + 60]))
                print('    回:', repr(back[max(0, i - 60):i + 60]))
                break
        sys.exit(2)
    print('  ✓ 逐字节还原一致（%d 条记录）' % len(recs))

    io.open(DST, 'w', encoding='utf-8').write(out)
    print('\n写出 %s  %d 字节（%+d）' % (DST, len(out), len(out) - len(src)))

    print('\n[残留自查]')
    for kw in ['#fcfcfd', '#fafafb', 'rgba(64,132,202,.10)', 'rgba(192,57,43,.42)',
               'rgba(192,57,43,.32)', 'rgba(192,57,43,.26)', 'rgba(226,104,84,.92)',
               '#b8322a', 'rgba(251,248,242', 'rgba(253,251,246']:
        print('  %-26s %d' % (kw, out.count(kw)))
    print('  %-26s %d' % (LINE, out.count(LINE)))
    print('  %-26s %d' % ('border-right:none', out.count('border-right:none')))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""把第 20 轮（蓝 → 宝蓝 #4084ca / kicker → 金）的改动同步回源文件。

源文件三处：
  build/block_style.css          块样式（含三色条 --acc-b、h3 标题色、浅蓝底）
  build/report_theme.css         主题（含 hero kicker、渐变条里的蓝端）
  deploy/report.template.html    渲染层 JS（btRetint / BT_MAP / BT.pal / btRepaint）

★ 线上是「定点替换产物」，源文件不同步的话，下次 build 会整页回退。
★ 只改源文件，不注入独立 style 块（并发会话重 build 会把它烘进 rpt-blockstyle）。
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _blue_royal import BLUE_HEX, BLUE_RGBA, KICKER, BAD_DECL, JS_FIX, step_simple, step_rgba  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = [
    os.path.join(ROOT, 'build', 'block_style.css'),
    os.path.join(ROOT, 'build', 'report_theme.css'),
    os.path.join(ROOT, 'deploy', 'report.template.html'),
]


def main():
    dry = '--go' not in sys.argv
    for path in TARGETS:
        if not os.path.exists(path):
            print('缺文件', path)
            continue
        txt = io.open(path, encoding='utf-8').read()
        orig = txt
        stat = {}

        for name, table in [('kicker', KICKER), ('baddecl', BAD_DECL), ('js', JS_FIX)]:
            n0 = len(txt)
            txt, recs = step_simple(txt, table)
            stat[name] = len(recs)

        txt, recs = step_simple(txt, BLUE_HEX)
        stat['hex'] = len(recs)
        txt, recs = step_rgba(txt, BLUE_RGBA)
        stat['rgba'] = len(recs)

        changed = txt != orig
        print('%-32s %s' % (os.path.basename(path), stat))
        if changed and not dry:
            io.open(path, 'w', encoding='utf-8').write(txt)
            print('    已写入')
    if dry:
        print('\n（dry-run，加 --go 落盘）')


if __name__ == '__main__':
    main()

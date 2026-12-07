# -*- coding: utf-8 -*-
"""
把第 21 轮（背景纯白 + 表格右框取消/下框加粗浅红）的改动回写到三个源文件。
dry-run 默认；加 --go 落盘。

源文件归属（实测核对，别凭猜）：
  build/block_style.css        ← 注入的那整段（html/body/#rpt-paper/.card/#verdict/.rbar
                                  + .card table 全套）
  build/report_theme.css       ← .bg-orbs 基规则、th{border-bottom:2px solid #b8322a}、
                                  table{border:1px solid rgba(192,57,43,.38)}、td{padding:9px 12px...}
  deploy/report.template.html  ← 本轮不涉及
"""
import io, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _white_lightred import PAIRS, run, revert, LINE  # noqa: E402

TARGETS = {
    'build/block_style.css': [0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13],
    'build/report_theme.css': [3, 7, 14, 15],
}


def main():
    go = '--go' in sys.argv
    total = 0
    for path, idxs in TARGETS.items():
        pairs = [PAIRS[i] for i in idxs]
        txt = io.open(path, encoding='utf-8').read()
        # 复用一次性扫描：把子集拼成临时 PAIRS
        import _white_lightred as W
        saved = W.PAIRS
        W.PAIRS = pairs
        try:
            out, recs, hits = run(txt)
        finally:
            W.PAIRS = saved

        miss = [idxs[i] for i in range(len(pairs)) if i not in hits]
        back = revert(out, recs)
        ok = (back == txt)

        print('\n=== %s  %d 字节' % (path, len(txt)))
        for i in idxs:
            n = hits.get(idxs.index(i), 0)
            print('   %s %2d 处  %s' % ('✓' if n else '✗', n, PAIRS[i][0][:50].replace('\n', '⏎')))
        print('   反向还原: %s   未命中: %s' % ('✓' if ok else '✗', miss or '无'))
        if miss or not ok:
            print('   ⚠ 跳过该文件')
            continue

        total += len(recs)
        if go:
            io.open(path, 'w', encoding='utf-8').write(out)
            print('   → 已写入 %d 字节（%+d）' % (len(out), len(out) - len(txt)))
        else:
            print('   （dry-run，未写入）')

    print('\n合计替换 %d 处；%s' % (total, '已落盘' if go else '未落盘（加 --go）'))


if __name__ == '__main__':
    main()

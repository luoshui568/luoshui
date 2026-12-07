#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""洛水 skill 规则台账自检（2026-10-20）

守的是「同一个问题反复改 ⇒ 只认最后一次确认」这条纪律（规则 #82）能不能**长期成立**。
人会忘，条目会漂：改了 A 却忘了把旧的 A' 标废弃，下一轮就会读到旧条目然后改回去。

四类断言：
  1. 规则条号 1..N 连续、不重号、不缺号
  2. 「裁定台账」里引用的每个 #NN 都真实存在
  3. 台账「已废弃」列的条号，**不许**再出现在任何一行的「终版」列
  4. SKILL.md 里写的「（**N 条**）」与实际最大条号一致

用法：python3 scripts/check_rules.py [--strict]
      --strict 时把「台账里引用了 #NN 但那一行没写日期」也算失败。
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RULES = os.path.join(ROOT, 'references', 'hard-rules.md')
SKILL = os.path.join(ROOT, 'SKILL.md')

ROW = re.compile(r'^\|\s*(\d+)\s*\|')
REF = re.compile(r'#(\d+)')


def main():
    strict = '--strict' in sys.argv
    text = io.open(RULES, encoding='utf-8').read()
    lines = text.split('\n')
    bad, warn = [], []

    # ---------- 1 条号 ----------
    nums = []
    for ln in lines:
        m = ROW.match(ln)
        if m:
            nums.append(int(m.group(1)))
    if not nums:
        print('✗ 没找到任何规则行（格式应为 "| 3 | ... |"）')
        return 1
    dup = sorted({n for n in nums if nums.count(n) > 1})
    n_max = max(nums)
    missing = [n for n in range(1, n_max + 1) if n not in nums]
    if dup:
        bad.append('条号重复：%s' % dup)
    if missing:
        bad.append('条号缺号：%s' % missing)
    print('规则条数 %d（最大 #%d）' % (len(nums), n_max))

    # ---------- 2/3 裁定台账 ----------
    start = None
    for i, ln in enumerate(lines):
        if '裁定台账' in ln:
            start = i
            break
    rows = []
    if start is None:
        bad.append('找不到「裁定台账」小节')
    else:
        for ln in lines[start:]:
            if not ln.startswith('|'):
                if rows:
                    break
                continue
            cells = [c.strip() for c in ln.strip().strip('|').split('|')]
            if len(cells) < 3 or set(cells[0]) <= set('-: '):
                continue
            if cells[0] in ('议题',):
                continue
            rows.append(cells)
        print('台账议题 %d 条' % len(rows))

    final_map = {}          # 条号 -> 议题
    retired = set()
    for cells in rows:
        topic, final, dead = cells[0], cells[1], cells[2]
        date = cells[3] if len(cells) > 3 else ''
        for n in REF.findall(final):
            n = int(n)
            if n not in nums:
                bad.append('台账「%s」终版引用了不存在的 #%d' % (topic, n))
            if n in final_map:
                warn.append('#%d 同时是「%s」和「%s」的终版' % (n, final_map[n], topic))
            final_map[n] = topic
        for n in REF.findall(dead):
            n = int(n)
            if n not in nums:
                bad.append('台账「%s」废弃项引用了不存在的 #%d' % (topic, n))
            retired.add(n)
        if strict and REF.findall(final) and not re.search(r'\d', date):
            bad.append('台账「%s」没写确认日期' % topic)

    both = sorted(retired & set(final_map))
    if both:
        for n in both:
            bad.append('#%d 既在「%s」的终版里，又被标为已废弃' % (n, final_map[n]))
    if retired:
        print('已废弃条号：%s' % sorted(retired))

    # ---------- 4 SKILL.md 条数 ----------
    if os.path.exists(SKILL):
        s = io.open(SKILL, encoding='utf-8').read()
        m = re.search(r'\*{0,2}(\d+)\s*条\*{0,2}', s)
        if m:
            claimed = int(m.group(1))
            if claimed != n_max:
                bad.append('SKILL.md 写「%d 条」，实际最大条号 #%d' % (claimed, n_max))
            else:
                print('SKILL.md 条数与实际一致（%d）' % claimed)
        else:
            warn.append('SKILL.md 里没找到「N 条」的表述')

    for w in warn:
        print('  · 提示：' + w)
    if bad:
        print('\n✗ 失败 %d 项：' % len(bad))
        for b in bad:
            print('  - ' + b)
        return 1
    print('\n✓ 规则台账自检通过（条号连续 · 引用有效 · 废弃项未复活 · SKILL 条数一致）')
    return 0


if __name__ == '__main__':
    sys.exit(main())

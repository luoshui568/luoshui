# -*- coding: utf-8 -*-
"""「模块堆叠文本分块 + 表格色块」线上体检（「宣纸 · 墨金」口径）。

量的是**真实渲染结果**，不是字符串存在性：
  A. `<style id="rpt-blockstyle">` 是否真的上了线、`rpt-txtstyle` 有没有被顺带动过
  B. `.card > ul` 是否变成了 grid、行距是否 10px
  C. `.card > ul > li` 是否拿到了「4px 纯色左柱（红/蓝/紫）+ 宣纸渐变底 + 直角」
  D. 表格装饰：表头深酒红渐变 + 金色下边框、容器 12px 圆角 + 暖灰描边、
     首列宣纸渐变 + 700 墨色 + 淡红小柱、斑马 米纸↔纸白、行分隔线 #d8d0bf
  E. 渲染层：`**` 星号是否已清零、数字列是否右对齐

⚠️ 换配色就要换期望值常量区 + JS 采集段 + 断言，三处必须一起改，
   否则跑出来全红（改过四轮，每次都是这三处同步）。

用法：
    python3 build/probe_blockstyle.py 002408                 # 默认 m1 + m6（列表 + 表格）
    python3 build/probe_blockstyle.py 002408 --mod 1
    python3 build/probe_blockstyle.py 601958 --mod 24        # 长条目列表
    RPT_SRC=/tmp/x.html python3 build/probe_blockstyle.py 002408   # 指到本地字节（未上线时自测）
"""
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading

EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
LIVE = 'https://liuchaowang.cn/report.html'
PROF = '/tmp/edgeprof_blkprobe'
SERVE = '/tmp/blkprobe_serve'
PORT = 9011

_srv_lock = {}
_srv = [None]


class _H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=SERVE, **kw)

    def log_message(self, *a):
        pass


def _server():
    return _srv[0]

# 期望值（与 build/block_style.css 的 ③ 段一一对应 · 2026-10-19「宣纸 · 墨金」）
# ★★ 现行口径（照 capital-table.html 改，用户令「学这个样式改背景和表格」）：
#   表头 = 深酒红四段渐变 `#751111→#a82020→#8b1a1a→#6e1414` + **金色下边框**（走 th 的 border-bottom）；
#   表身 = 宣纸米白 + 暖灰 1px 横线；容器 `rgba(196,185,163,.7)` + 圆角 **12px**；
#   首列 = 宣纸渐变 + **700** 墨色 + 左侧淡红小柱；斑马 = 米纸 ↔ 纸白（都是半透明）。
#   ⚠️ 与上一版（红表头 + 浅蓝身）的关键差别：表头由亮红转深酒红、底线由 box-shadow
#      改为 th 的 border-bottom、圆角 15→12px、首列 600→700、斑马由纯色改半透明。
# ⚠️ 读数纪律（写断言时必须知道）：
#   ① 渐变底色下 getComputedStyle().backgroundColor 返回**透明**（渐变在
#      background-image 上）⇒ 判底色必须看 background-image，判 background-color 会误报。
#   ② 半透明数值读数是 `rgba(r, g, b, a)` 四段字符串 ⇒ **必须逐字比整串**，
#      不能只比前三通道（这版斑马与分隔线都带 alpha，只比 rgb 会漏掉透明度改动）。
#   ③ 表头是**裸 <tr><th>**（没有 <thead>），底色画在 `tr:first-child` 上、`th` 自身必须透明；
#      金线画在 th 的 border-bottom 上（不是 tr 的 box-shadow，那会连不成整行）。
# ★ 2026-12-07 第 19 轮「表格线改红 + 表格底改白」后的口径（旧期望是宣纸·墨金，全部作废）
EXP_TH_COLOR = 'rgb(250, 249, 245)'          # #faf9f5 奶白（朱红底上的字）
# ★ 2026-12-07 第 21 轮「右框取消 / 下框加粗改浅红」后的口径
EXP_LINE = 'rgb(189, 21, 43)'                # #bd152b 深红（第 23 轮：用户令表格下边线改此红）
EXP_TH_GOLD_BB = EXP_LINE                    # 表头下沿 2px 浅红（原 1px 亮朱）
EXP_TH_BG = 'rgba(0, 0, 0, 0)'               # th 自身必须透明（底色由 tr 承担）
EXP_TH_ROW_BG = 'rgb(192, 57, 43)'           # 表头整行纯朱红 #c0392b（第 19 轮去渐变）
EXP_TD_BB = EXP_LINE                         # 行分隔线 2px 浅红（原 1px @32%）
EXP_TBL_BORDER = EXP_LINE                    # 上/左/下三边 1px 浅红
EXP_RADIUS = '0px'          # ★ 2026-12-07 全站直角：表格容器 12px → 0
EXP_ROW1_BG = 'rgb(255, 255, 255)'           # 奇数行纯白
EXP_ROW2_BG = 'rgb(249, 248, 244)'           # 偶数行暖白 #f9f8f4（第 25 轮恢复斑马纹）
EXP_FIRSTCOL_SHADOW_RGB = '249, 248, 244'    # 首列左侧 3px 米色突出条 #f9f8f4（第 25 轮）
EXP_TH_FS = '16.8px'                         # 表头字号（25 轮 11.4→13.2→14.8，27 轮 +2 → 16.8）
EXP_TH_FW = '700'                            # 表头字重（第 25 轮 600 → 700）
EXP_FIRSTCOL_FW = '700'
# 斑马纹色阶差上限（实测 rgb 通道差 16 + 两档 alpha 不同；设 14 会误报）
# 下限恒为 >0：差 0 等于没上色
EXP_ROW_DELTA_MAX = 20
# 表头渐变必须是**深酒红系**（宣纸·墨金）；先验字面量，改配色时同步更新
EXP_TH_GRAD_WINE = ('rgb(117, 17, 17)', 'rgb(168, 32, 32)')   # #751111 / #a82020

JS = r"""
setTimeout(function(){
  function cs(el, p){ return getComputedStyle(el).getPropertyValue(p).trim(); }
  function rgb(el){ return cs(el, 'background-color'); }
  var out = {code: CODE, mod: MOD};

  out.has_block = !!document.getElementById('rpt-blockstyle');
  out.txtstyle   = document.querySelectorAll('#rpt-txtstyle').length;

  var card = document.getElementById('m' + MOD);
  out.card_found = !!card;

  /* ---- 列表 ---- */
  var ul = card ? card.querySelector(':scope > ul') : null;
  out.has_top_ul = !!ul;
  if(ul){
    var lis = ul.querySelectorAll(':scope > li');
    out.li_count   = lis.length;
    out.ul_display = cs(ul, 'display');
    out.ul_rowgap  = cs(ul, 'row-gap');
    out.ul_padding = cs(ul, 'padding-left');
    var l0 = lis[0];
    /* 左条**不是** border-left，而是 4px 渐变伪元素
       （渐变色柱 border-left 做不出来）⇒ border-left 必须是 0 */
    out.li_border_left_w = cs(l0, 'border-left-width');
    out.li_pad_left      = cs(l0, 'padding-left');
    out.li_radius_r      = cs(l0, 'border-top-right-radius');
    out.li_radius_l      = cs(l0, 'border-top-left-radius');
    out.li_bg_image      = cs(l0, 'background-image').slice(0, 60);
    out.li_bgcolor       = rgb(l0);
    out.li_border_c      = cs(l0, 'border-top-color');
    out.li_line_height   = cs(l0, 'line-height');
    var pf = getComputedStyle(l0, '::before');
    out.li_pf_content = pf.content;
    out.li_pf_bgimage = (pf.backgroundImage || '').slice(0, 46);
    out.li_pf_bgcolor = pf.backgroundColor;
    out.li_pf_width   = pf.width;
    out.li_pf_pos     = pf.position;
    if(lis.length > 1){
      var r0 = lis[0].getBoundingClientRect(), r1 = lis[1].getBoundingClientRect();
      out.li_gap_px = Math.round((r1.top - r0.bottom) * 100) / 100;
      out.li_heights = [Math.round(r0.height), Math.round(r1.height)];
    }
    /* 列表后紧跟的那一段 = 小结块？ */
    var sib = ul.nextElementSibling;
    out.after_ul_tag = sib ? sib.tagName : '';
    if(sib && sib.tagName === 'P'){
      out.summary_border_left_w = cs(sib, 'border-left-width');
      out.summary_bg_image = cs(sib, 'background-image').slice(0, 60);
      var spf = getComputedStyle(sib, '::before');
      out.summary_pf_bgimage = (spf.backgroundImage || '').slice(0, 46);
      out.summary_pf_width   = spf.width;
    }
  }

  /* ---- 表格 ---- */
  var tb = card ? card.querySelector('table') : null;
  out.has_table = !!tb;
  if(tb){
    var th = tb.querySelector('th');
    out.th_bg    = th ? rgb(th) : '';
    out.th_color = th ? cs(th, 'color') : '';
    /* ★ 金线在 th 的 border-bottom 上（不画 tr 的 box-shadow：
       那玩意儿在 border-collapse:separate 下没法跨单元格连成整行）。 */
    out.th_bb    = th ? cs(th, 'border-bottom-color') + ' ' + cs(th, 'border-bottom-width') : '';
    out.th_fs    = th ? cs(th, 'font-size') : '';
    out.th_fw    = th ? cs(th, 'font-weight') : '';
    /* ★ 表头**行**：底色画在 tr:first-child 上；金线在 th 的 border-bottom（本站是裸 <tr><th>） */
    var thr = tb.querySelector('tr');
    out.throw_bg      = thr ? rgb(thr) : '';
    out.throw_bgimg   = thr ? cs(thr, 'background-image').slice(0, 90) : '';
    out.throw_shadow  = thr ? cs(thr, 'box-shadow') : '';
    out.tbl_bb   = cs(tb, 'border-top-color') + ' ' + cs(tb, 'border-top-width');
    out.tbl_br   = cs(tb, 'border-right-width');   /* 第 21 轮：右边框必须 0 */
    out.tbl_bl   = cs(tb, 'border-left-width');    /* 第 24 轮：左边框也必须 0（用户令去掉那条细红线） */
    out.tbl_rad  = cs(tb, 'border-top-left-radius');
    var td0 = tb.querySelector('tbody td');
    out.td_bb   = td0 ? cs(td0, 'border-bottom-color') + ' ' + cs(td0, 'border-bottom-width') : '';
    out.td_bg   = td0 ? rgb(td0) : '';
    out.td_fw   = td0 ? cs(td0, 'font-weight') : '';
    out.td_color = td0 ? cs(td0, 'color') : '';
    /* 首列：渐变在 background-image 上，background-color 必为透明；
       左侧淡红小柱走 inset box-shadow ⇒ 只能匹配 rgb 前三通道。 */
    out.firstcol_bg      = td0 ? rgb(td0) : '';
    out.firstcol_bgimg   = td0 ? cs(td0, 'background-image').slice(0, 90) : '';
    out.firstcol_shadow  = td0 ? cs(td0, 'box-shadow') : '';
    /* 斑马纹：取「奇数行」与「偶数行」各自的非首列单元格
       ⚠️ 表头那一行也是 tbody 第 1 个子元素，但里面是 th 不是 td，
          所以 :not(:first-child) 天然把它排除，不会取错。 */
    var cOdd  = tb.querySelector('tbody tr:nth-child(odd) > td:not(:first-child)');
    var cEven = tb.querySelector('tbody tr:nth-child(even) > td:not(:first-child)');
    out.row1_bg   = cOdd  ? rgb(cOdd)  : '';
    out.row1_bgimg= cOdd  ? cs(cOdd, 'background-image').slice(0, 30) : '';
    out.row2_bg   = cEven ? rgb(cEven) : '';
    out.row2_bgimg= cEven ? cs(cEven, 'background-image').slice(0, 30) : '';
    /* 数字列：必须有 is-num 且**居中**（2026-10-19 用户令「表格要居中」，
       原口径是右对齐；`tabular-nums` 保留，居中后数位仍对齐） */
    var nums = tb.querySelectorAll('td.is-num');
    out.num_count = nums.length;
    out.num_align = nums.length ? cs(nums[0], 'text-align') : '';
    out.num_tnum  = nums.length ? cs(nums[0], 'font-variant-numeric') : '';
    /* 表头与普通单元格的文字对齐 */
    out.th_align = th ? cs(th, 'text-align') : '';
    out.td_align = td0 ? cs(td0, 'text-align') : '';
    /* 全表「横竖都居中」普查（2026-10-19 用户令「所有单元格文字水平垂直都要居中」） */
    var allCells = tb.querySelectorAll('th, td'), badH = 0, badV = 0;
    for (var ci = 0; ci < allCells.length; ci++) {
      if (cs(allCells[ci], 'text-align') !== 'center') badH++;
      if (cs(allCells[ci], 'vertical-align') !== 'middle') badV++;
    }
    out.cell_total = allCells.length;
    out.cell_bad_h = badH;
    out.cell_bad_v = badV;
    /* 小数位普查：不得有 3 位及以上（整数不动，故只查带小数点的） */
    var decBad = [], decTot = 0;
    var dre = /(^|[^\d.,])(\d[\d,]*(?:\.\d+)?)(?![\d.])/g;
    for (var di = 0; di < allCells.length; di++) {
      var dt = (allCells[di].textContent || '');
      var dm; dre.lastIndex = 0;
      while ((dm = dre.exec(dt))) {
        var tk = dm[2], dd = tk.indexOf('.');
        if (dd < 0) continue;
        decTot++;
        if (tk.length - dd - 1 > 2 && decBad.length < 8) decBad.push(tk);
      }
    }
    out.dec_total = decTot;
    out.dec_bad = decBad;
    /* 加粗 = 亮朱砂（#c0392b → rgb(192, 57, 43)） */
    var bolds = card.querySelectorAll('b, strong');
    out.bold_count = bolds.length;
    out.bold_color = bolds.length ? cs(bolds[0], 'color') : '';
    var boldRed = 0;
    for (var bi = 0; bi < bolds.length; bi++) {
      if (cs(bolds[bi], 'color') === 'rgb(192, 57, 43)') boldRed++;
    }
    out.bold_red = boldRed;
    out.stars = card.innerHTML.split('**').length - 1;
  }
  var pre = document.createElement('pre');
  pre.id = 'WB_PROBE';
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
  document.title = 'PROBE_READY';
}, 9000);
"""


def run(src, code, mod, w=1100, h=2400):
    """★ 一律「线上字节 → 注入探针 → 本地 127.0.0.1 服务」：
       file:// 的 Origin 是 null，网关直接 403（踩过），所以必须走 http。"""
    js = JS.replace('CODE', json.dumps(code)).replace('MOD', json.dumps(str(mod)))
    if src.startswith('http'):
        os.makedirs(SERVE, exist_ok=True)
        raw = os.path.join(SERVE, '__live_raw.html')
        subprocess.run(['curl', '-sS', '-L', '-H', 'Cache-Control: no-cache',
                        '-o', raw, src + ('&' if '?' in src else '?') + 'nc=%d' % os.getpid()],
                       check=True, capture_output=True)
        html = open(raw, encoding='utf-8', errors='replace').read()
    else:
        with open(src, encoding='utf-8', errors='replace') as f:
            html = f.read()
    i = html.rfind('</body>')
    page = html[:i] + '<script>' + js + '<' + '/script>' + html[i:]
    os.makedirs(SERVE, exist_ok=True)
    with open(os.path.join(SERVE, 'probe.html'), 'w', encoding='utf-8') as f:
        f.write(page)

    srv = None
    if _server() is None:
        socketserver.TCPServer.allow_reuse_address = True
        srv = socketserver.TCPServer(('127.0.0.1', PORT), _H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
    cmd = [EDGE, '--headless=new', '--no-sandbox', '--disable-gpu', '--no-proxy-server',
           '--user-data-dir=' + PROF, '--window-size=%d,%d' % (w, h),
           '--virtual-time-budget=40000', '--dump-dom',
           'http://127.0.0.1:%d/probe.html?code=%s' % (PORT, code)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    finally:
        if srv is not None:
            srv.shutdown()
    m = re.search(r'<pre id="WB_PROBE">(.*?)</pre>', p.stdout, re.S)
    if not m:
        print('探针没回数据。stdout 长度 %d' % len(p.stdout))
        print(p.stdout[-800:])
        return None
    return json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&')
                      .replace('&lt;', '<').replace('&gt;', '>'))


EXP_LI_PF_W = '4px'                    # 列表左条 = 4px 伪元素
EXP_LI_RADIUS_R = '0px'                 # ★ 2026-12-07 全站直角：原 13px → 0
EXP_LI_RADIUS_L = '0px'
# ★ 2026-12-07 用户令：渐变左柱 → 纯色（红/蓝/紫三色按模块序号轮转）
EXP_ACC = ('rgb(168, 32, 32)', 'rgb(31, 78, 121)', 'rgb(92, 58, 110)')


def check_list(d):
    """宣纸口径：分块卡片 = 宣纸米渐变底 + 4px 纯色伪元素左柱（红/蓝/紫之一）。"""
    red = []
    if not d.get('card_found'):
        return ['#m%s 不存在（数据没拉到？）' % d['mod']]
    if not d.get('has_top_ul'):
        return []
    if d['ul_display'] != 'grid':
        red.append('ul display=%s（期望 grid）' % d['ul_display'])
    if d.get('ul_rowgap') not in ('10px',):
        red.append('ul row-gap=%s（期望 10px）' % d.get('ul_rowgap'))
    # ★ 第四版左柱是伪元素 ⇒ border-left 必须是 0（渐变做不出 border 渐变）
    if d.get('li_border_left_w') != '0px':
        red.append('li border-left=%s（期望 0px，左柱走伪元素）' % d.get('li_border_left_w'))
    if not d.get('li_bg_image', '').startswith('linear-gradient'):
        red.append('li 底=%s（期望 linear-gradient 宣纸米）' % d.get('li_bg_image'))
    if d.get('li_radius_r') != EXP_LI_RADIUS_R:
        red.append('li 右上圆角=%s（期望 %s）' % (d.get('li_radius_r'), EXP_LI_RADIUS_R))
    if d.get('li_radius_l') not in ('0px', ''):
        red.append('li 左上圆角=%s（期望 0px，左边贴色柱）' % d.get('li_radius_l'))
    if d.get('li_pf_pos') != 'absolute':
        red.append('li 伪元素 position=%s（期望 absolute）' % d.get('li_pf_pos'))
    if d.get('li_pf_width') != EXP_LI_PF_W:
        red.append('li 左柱宽=%s（期望 %s）' % (d.get('li_pf_width'), EXP_LI_PF_W))
    if (d.get('li_pf_bgimage') or 'none') != 'none':
        red.append('li 左柱仍有渐变=%s（期望纯色）' % d.get('li_pf_bgimage'))
    if d.get('li_pf_bgcolor') not in EXP_ACC:
        red.append('li 左柱色=%s（期望红/蓝/紫之一）' % d.get('li_pf_bgcolor'))
    if d.get('li_count', 0) > 1:
        g = d.get('li_gap_px')
        if g is None or not (9.5 <= g <= 10.5):
            red.append('相邻 li 实空间隙=%s（期望 ~10px）' % g)
    return red


def _px(s):
    m = re.match(r'rgba?\((\d+),\s*(\d+),\s*(\d+)', s or '')
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def check_table(d):
    """2026-10-19「宣纸 · 墨金」口径（照 capital-table.html）：
       表头深酒红四段渐变 + th 底部金色 1px 线；容器暖灰边框 + 12px 圆角；
       首列宣纸渐变 + 700 墨色 + 左侧淡红小柱；斑马 米纸 ↔ 纸白（半透明）；
       行分隔线暖灰 #d8d0bf。
    三条读数纪律（踩过，断言必须照此写）：
       (1) 渐变底色下 background-color 返回**透明**（渐变在 background-image 上）
           => 表头行/首列的底色判 background-image，判 background-color 必误报。
       (2) 本版分隔线/斑马/边框**都带 alpha** => 断言要逐字比整串 `rgba(r, g, b, a)`，
           只比前三通道会漏掉透明度被改掉的情况。
       (3) 本站表格是裸 <tr><th>（无 thead）=> 表头只能靠 tr:first-child；
           底色在 tr 上、th 自己透明；金线在 th 的 border-bottom 上。
    """
    red = []
    if not d.get('card_found'):
        return ['#m%s 不存在（数据没拉到？）' % d['mod']]
    if not d.get('has_table'):
        return []
    # --- 表头单元格：自身透明 + 米白字 ---
    if d.get('th_bg') != EXP_TH_BG:
        red.append('表头 th 底色=%s（期望 %s => 底色必须由 tr 承担）'
                   % (d.get('th_bg'), EXP_TH_BG))
    if d.get('th_color') != EXP_TH_COLOR:
        red.append('表头字色=%s（期望 %s）' % (d.get('th_color'), EXP_TH_COLOR))
    # --- 表头行：深酒红渐变（不能变回亮红，也不能变蓝） + 金色下边框 ---
    bgimg = d.get('throw_bgimg') or 'none'
    if 'linear-gradient' in bgimg:
        red.append('表头行底仍是渐变 %s ⇒ 2026-12-07 第 19 轮已改纯朱红' % bgimg[:70])
    if (d.get('throw_bg') or '') != EXP_TH_ROW_BG:
        red.append('表头行底色=%s（期望 %s）' % (d.get('throw_bg'), EXP_TH_ROW_BG))
    if d.get('th_bb') != EXP_TH_GOLD_BB + ' 2px':
        red.append('表头下沿线=%s（期望 %s 2px）' % (d.get('th_bb'), EXP_TH_GOLD_BB))
    # --- 容器 ---
    if d.get('tbl_bb') != EXP_TBL_BORDER + ' 1px':
        red.append('容器边框=%s（期望 %s 1px）' % (d.get('tbl_bb'), EXP_TBL_BORDER))
    if d.get('tbl_rad') != EXP_RADIUS:
        red.append('容器圆角=%s（期望 %s）' % (d.get('tbl_rad'), EXP_RADIUS))
    # --- 行分隔线 ---
    if d.get('td_bb') != EXP_TD_BB + ' 2px':
        red.append('行分隔线=%s（期望 %s 2px 浅红）' % (d.get('td_bb'), EXP_TD_BB))
    if d.get('tbl_br') not in ('0px', '0'):
        red.append('表格右边框=%s（期望 0px：2026-12-07 第 21 轮已取消）' % d.get('tbl_br'))
    if d.get('tbl_bl') not in ('0px', '0'):
        red.append('表格左边框=%s（期望 0px：2026-12-07 第 24 轮已取消）' % d.get('tbl_bl'))
    # --- 首列：渐变 + 700 + 淡红小柱
    #     ★ 特异度错就会「隔行颠倒」（首列底色时有时无）=> 这三条一起红即是那个 bug ---
    if 'linear-gradient' in (d.get('firstcol_bgimg') or ''):
        red.append('首列底仍有渐变 %s ⇒ 第 19 轮已改白底' % (d.get('firstcol_bgimg') or '')[:60])
    fcs = d.get('firstcol_shadow') or ''
    if 'inset' not in fcs or EXP_FIRSTCOL_SHADOW_RGB not in fcs:
        red.append('首列左柱=%s（期望 inset 3px %s：第 25 轮用户令加「卡片那种突出线条」）'
                   % (fcs[:60], EXP_FIRSTCOL_SHADOW_RGB))
    if d.get('td_fw') != EXP_FIRSTCOL_FW:
        red.append('首列字重=%s（期望 %s）' % (d.get('td_fw'), EXP_FIRSTCOL_FW))
    if d.get('th_fs') != EXP_TH_FS:
        red.append('表头字号=%s（期望 %s：第 27 轮「再大 2 个单位」）' % (d.get('th_fs'), EXP_TH_FS))
    if d.get('th_fw') != EXP_TH_FW:
        red.append('表头字重=%s（期望 %s：第 25 轮「标题行字体加粗」）' % (d.get('th_fw'), EXP_TH_FW))
    # --- 斑马纹：奇数行极淡蓝 <-> 偶数行纯白，色阶差 0 < d <= 8 ---
    if d.get('row1_bg') != EXP_ROW1_BG:
        red.append('奇数行底色=%s（期望 %s）' % (d.get('row1_bg'), EXP_ROW1_BG))
    if d.get('row2_bg') != EXP_ROW2_BG:
        red.append('偶数行底色=%s（期望 %s）' % (d.get('row2_bg'), EXP_ROW2_BG))
    p1, p2 = _px(d.get('row1_bg')), _px(d.get('row2_bg'))
    if p1 and p2:
        delta = max(abs(p1[i] - p2[i]) for i in range(3))
        if delta > EXP_ROW_DELTA_MAX:
            red.append('斑马纹色阶差=%d（期望 1~%d；第 25 轮恢复一行白一行暖白）'
                       % (delta, EXP_ROW_DELTA_MAX))
        elif delta == 0:
            red.append('斑马纹色阶差=0（奇偶行同色 ⇒ 斑马纹没生效，第 25 轮应差 6）')
    for k in ('row1_bgimg', 'row2_bgimg'):
        if (d.get(k) or 'none') != 'none':
            red.append('%s 残留渐变底图：%s' % (k, d.get(k)))
    if d.get('num_count', 0) > 0:
        if d.get('num_align') != 'center':
            red.append('数字列未居中（text-align=%s；2026-10-19 起表格一律居中）'
                       % d.get('num_align'))
        if 'tabular-nums' not in (d.get('num_tnum') or ''):
            red.append('数字列丢了等宽数字（%s）⇒ 居中后数位会参差'
                       % d.get('num_tnum'))
    # 表头 / 单元格一律居中
    if d.get('th_align') != 'center':
        red.append('表头未居中（text-align=%s）' % d.get('th_align'))
    if d.get('td_align') != 'center':
        red.append('单元格未居中（text-align=%s）' % d.get('td_align'))
    # 全表普查：水平 + 垂直都必须居中（垂直原为 top，2026-10-19 改 middle）
    if d.get('cell_bad_h'):
        red.append('%s/%s 个单元格未水平居中'
                   % (d.get('cell_bad_h'), d.get('cell_total')))
    if d.get('cell_bad_v'):
        red.append('%s/%s 个单元格未垂直居中（vertical-align 应为 middle）'
                   % (d.get('cell_bad_v'), d.get('cell_total')))
    # 小数位：带小数点的数一律两位，不得出现 3 位及以上
    if d.get('dec_bad'):
        red.append('仍有 3 位以上小数：%s' % ' / '.join(d['dec_bad']))
    # 加粗 = 朱砂
    if d.get('bold_count', 0) > 0 and d.get('bold_red', 0) != d.get('bold_count'):
        red.append('加粗未全部转朱砂：%s/%s 个是 %s'
                   % (d.get('bold_red'), d.get('bold_count'), d.get('bold_color')))
    if d.get('stars', 0) != 0:
        red.append('模块内仍有 %s 个未渲染的 ** 星号' % d['stars'])
    return red


def main():
    a = sys.argv[1:]
    code = next((x for x in a if not x.startswith('--') and x.isdigit()), '002408')
    src = os.environ.get('RPT_SRC', LIVE)
    mods = []
    if '--mod' in a and a.index('--mod') + 1 < len(a):
        mods = [a[a.index('--mod') + 1]]
    else:
        mods = ['1', '6']
    print('源 %s | code=%s | 模块 %s' % (src, code, ','.join(mods)))
    total_red = []
    for mod in mods:
        d = run(src, code, mod)
        if d is None:
            total_red.append('m%s 无数据' % mod)
            continue
        print('\n--- m%s ---' % mod)
        print('  rpt-blockstyle=%s  rpt-txtstyle=%d'
              % (d.get('has_block'), d.get('txtstyle', 0)))
        if not d.get('has_block'):
            total_red.append('m%s rpt-blockstyle 不在线上' % mod)
        red = check_list(d) + check_table(d)
        if d.get('has_top_ul'):
            print('  列表: %d 条  display=%s  row-gap=%s  border-left=%s  左柱=%s/%s  %s'
                  % (d.get('li_count'), d.get('ul_display'), d.get('ul_rowgap'),
                     d.get('li_border_left_w'), d.get('li_pf_width'),
                     (d.get('li_pf_bgcolor') or '?'),
                     '渐变' if (d.get('li_bg_image') or '').startswith('linear-gradient') else d.get('li_bg_image')))
            print('        圆角 左%s/右%s  边框色=%s  行高=%s'
                  % (d.get('li_radius_l'), d.get('li_radius_r'),
                     d.get('li_border_c'), d.get('li_line_height')))
            if d.get('li_gap_px') is not None:
                print('  相邻条目实空间隙 %spx   条目高 %s' % (d['li_gap_px'], d.get('li_heights')))
            if d.get('after_ul_tag') == 'P' and 'summary_pf_bgimage' in d:
                print('  列表后小结段: border-left=%s 左柱=%s/%s  底=%s'
                      % (d.get('summary_border_left_w'), d.get('summary_pf_width'),
                         (d.get('summary_pf_bgimage') or 'none')[:30],
                         (d.get('summary_bg_image') or '')[:32]))
        if d.get('has_table'):
            print('  表格: 表头 th 底=%s 字色=%s' % (d.get('th_bg'), d.get('th_color')))
            print('        表头行 底=%s' % ((d.get('throw_bgimg') or 'none')[:76]))
            print('        表头金线=%s' % (d.get('th_bb') or 'none'))
            print('        容器 圆角=%s 边框=%s' % (d.get('tbl_rad'), d.get('tbl_bb')))
            print('        行分隔=%s' % d.get('td_bb'))
            print('        首列 底=%s' % ((d.get('firstcol_bgimg') or 'none')[:70]))
            print('        首列 左柱=%s 字重=%s 字色=%s'
                  % ((d.get('firstcol_shadow') or 'none')[:56],
                     d.get('td_fw'), d.get('td_color')))
            print('        斑马 奇行=%s(%s) 偶行=%s(%s)'
                  % (d.get('row1_bg'), d.get('row1_bgimg') or 'none',
                     d.get('row2_bg'), d.get('row2_bgimg') or 'none'))
            print('        对齐 表头=%s 单元格=%s 数字列=%s（一律居中）'
                  % (d.get('th_align'), d.get('td_align'), d.get('num_align')))
            print('        全表 %s 格：未水平居中=%s 未垂直居中=%s'
                  % (d.get('cell_total'), d.get('cell_bad_h'), d.get('cell_bad_v')))
            print('        带小数点数值 %s 个：3 位以上=%s %s'
                  % (d.get('dec_total'), len(d.get('dec_bad') or []),
                     ' / '.join(d.get('dec_bad') or [])[:60]))
            print('        数字列 %s 个 等宽数字=%s | 残余 ** 星号=%s'
                  % (d.get('num_count'), d.get('num_tnum'), d.get('stars')))
            print('        加粗 %s 个 已转朱砂=%s（%s）'
                  % (d.get('bold_count'), d.get('bold_red'), d.get('bold_color')))
        if red:
            for x in red:
                print('  ✗ ' + x)
            total_red += ['m%s: %s' % (mod, x) for x in red]
        else:
            print('  ✓ 全绿')
    print('\n总分：' + ('全绿 ✓' if not total_red else '有失败 %d 项' % len(total_red)))
    return 0 if not total_red else 2


if __name__ == '__main__':
    sys.exit(main())

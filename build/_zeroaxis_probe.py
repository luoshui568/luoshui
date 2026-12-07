# -*- coding: utf-8 -*-
"""双轴 0 刻度对齐探针。

读的是**渲染后**的 ECharts 模型（`yAxis[i].axis.scale.getExtent()`），不是源码文本 ——
0 刻度有没有对齐，只有真实 extent 说了算。

判据：同一张图里只要有负 extent，各轴的「0 刻度占比」必须一致（差值 < 0.002）。

⚠️ 必须走本地 http（`file://` 会被 CORS 挡，只读到内嵌种子数据，读数是假的）：
   1) 先把页面存到 `_work/`；2) `cd _work && python -m http.server 8778`；
   3) `python build/_zeroaxis_probe.py _work/ax1.html 000792`

用法：_zeroaxis_probe.py <本地html> [code] [宽]
"""
import io, json, os, re, subprocess, sys
from urllib.parse import quote, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
BASE = os.environ.get('PROBE_BASE', 'http://127.0.0.1:8778/')

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_work/ax1.html')
CODE = sys.argv[2] if len(sys.argv) > 2 else '000792'
W = int(sys.argv[3]) if len(sys.argv) > 3 else 1440

JS = u"""
<script>
function __zaTick(){
  var rows = [], bad = 0, dual = 0, neg = 0, split = 0, nozero = 0;
  document.querySelectorAll('[_echarts_instance_]').forEach(function(el, idx){
    var inst = (window.echarts && echarts.getInstanceByDom) ? echarts.getInstanceByDom(el) : null;
    if(!inst) return;
    var key = el.getAttribute('data-chart') || ('#' + idx);
    var opt = inst.getOption();
    var oy = opt.yAxis;
    oy = Array.isArray(oy) ? oy : (oy ? [oy] : []);
    if(oy.length < 2) return;
    /* 上下分栏图（两个 grid / 两套 x 轴）：两块面板各有自己的 0，隔着屏幕距离谈不上对齐 */
    var ng = Array.isArray(opt.grid) ? opt.grid.length : (opt.grid ? 1 : 0);
    var nx = Array.isArray(opt.xAxis) ? opt.xAxis.length : (opt.xAxis ? 1 : 0);
    if(ng > 1 || nx > 1){ split++; return; }
    dual++;
    var zf = [], ext = [], ok = true, hasNeg = false, outside = false;
    for(var i = 0; i < oy.length; i++){
      var sc = null;
      try{ sc = inst.getModel().getComponent('yAxis', i).axis.scale; }catch(e){ sc = null; }
      if(!sc || !sc.getExtent){ ok = false; break; }
      var e = sc.getExtent();
      if(!e || !(e[1] > e[0])){ ok = false; break; }
      ext.push([e[0], e[1]]);
      zf.push((0 - e[0]) / (e[1] - e[0]));
      if(e[0] < -1e-9) hasNeg = true;
      if(e[0] > 1e-9 || e[1] < -1e-9) outside = true;   /* 0 不在这条轴上（如 IRR 轴 5~10） */
    }
    if(!ok) return;
    if(outside){ nozero++; return; }                    /* 轴上根本没有 0，无从对齐 */
    if(hasNeg) neg++;
    var dev = Math.max.apply(null, zf) - Math.min.apply(null, zf);
    var aligned = dev < 0.002;
    if(!aligned) bad++;
    if(rows.length < 60) rows.push({k:key, zf:zf.map(function(v){ return Math.round(v*1000)/1000; }),
                                    ext:ext, dev:Math.round(dev*1000)/1000, ok:aligned});
  });
  document.documentElement.setAttribute('data-probe',
    encodeURIComponent(JSON.stringify({dual:dual, neg:neg, bad:bad, split:split, nozero:nozero, rows:rows})));
}
window.addEventListener('load', __zaTick);
setInterval(__zaTick, 400);
__zaTick();
</script>
"""

s = io.open(SRC, encoding='utf-8').read()
k = s.rindex('</body>')
name = '_za_probe.html'
tmp = os.path.join(os.path.dirname(os.path.abspath(SRC)), name)
io.open(tmp, 'w', encoding='utf-8').write(s[:k] + JS + s[k:])
url = BASE + quote(name) + ('?code=' + CODE if CODE else '')
print('探针页', url)

cmd = [EDGE, '--headless=new', '--disable-gpu', '--no-sandbox', '--no-proxy-server',
       '--user-data-dir=' + os.path.join(ROOT, '_work/edge-za'), '--window-size=%d,900' % W,
       '--virtual-time-budget=15000', '--dump-dom', url]
r = subprocess.run(cmd, capture_output=True, text=True)
m = re.findall(r'data-probe="([^"]*)"', r.stdout)
if not m:
    print('❌ 取不到读数 —— 检查本地服务是否在跑（%s）、页面是否渲染出图表' % BASE)
    sys.exit(1)
d = json.loads(unquote(m[-1]))
print('双轴图 %d 张（含负 extent 的 %d 张）／0 轴未对齐 %d 张'
      % (d['dual'], d['neg'], d['bad']))
print('不适用而跳过：上下分栏 %d 张 / 轴上没有 0 %d 张'
      % (d.get('split', 0), d.get('nozero', 0)))
for x in d['rows']:
    flag = '✅' if x['ok'] else '⚠️'
    print('  %s %-18s zf=%-20s ext=%-32s 偏差 %s'
          % (flag, x['k'][:18], str(x['zf']),
             ' '.join('[%g,%g]' % (a, b) for a, b in x['ext']), x['dev']))
print('✅ 所有双轴图 0 刻度对齐' if d['bad'] == 0 else '⚠️ 仍有双轴图 0 刻度错位')

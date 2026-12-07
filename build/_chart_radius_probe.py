# -*- coding: utf-8 -*-
"""图表直角探针：读取**渲染后**每张图的 borderRadius（系列级 + 逐项），
   非 0 的列出来。用法：_chart_radius_probe.py <html路径或URL> [宽]"""
import io, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_work/sq_chart.html')
W = int(sys.argv[2]) if len(sys.argv) > 2 else 1440
UD = os.path.join(ROOT, '_work/edge-cr')

JS = u"""
<script>
function __crTick(){
  var out = [], bad = 0, total = 0, charts = 0;
  var els = document.querySelectorAll('[_echarts_instance_]');
  for(var i = 0; i < els.length; i++){
    var inst = (window.echarts && echarts.getInstanceByDom) ? echarts.getInstanceByDom(els[i]) : null;
    if(!inst) continue;
    charts++;
    var opt = inst.getOption();
    var key = els[i].getAttribute('data-chart') || els[i].getAttribute('data-key') || ('#' + i);
    (opt.series || []).forEach(function(s, si){
      var r = s.itemStyle && s.itemStyle.borderRadius;
      var lr = s.label && s.label.borderRadius;
      var hit = (r && String(r) !== '0') || (lr && String(lr) !== '0');
      total++;
      if(hit){ bad++; if(out.length < 40) out.push(key + ' s' + si + ' ' + s.type + ' r=' + JSON.stringify(r) + ' lr=' + JSON.stringify(lr)); }
      (s.data || []).forEach(function(d, di){
        if(!d || typeof d !== 'object') return;
        var dr = d.itemStyle && d.itemStyle.borderRadius;
        if(dr && String(dr) !== '0'){ bad++; if(out.length < 40) out.push(key + ' s' + si + ' d' + di + ' r=' + JSON.stringify(dr)); }
      });
    });
  }
  /* 内联 SVG 的 rx 圆角（CSS border-radius 管不到）：真圆保留，其余必须 0 */
  var svgTot = 0, svgBad = 0, svgSample = [];
  document.querySelectorAll('svg rect[rx], svg rect[ry]').forEach(function(el){
    var w = parseFloat(el.getAttribute('width')), h = parseFloat(el.getAttribute('height'));
    var rx = parseFloat(el.getAttribute('rx') || el.getAttribute('ry') || '0');
    if(!(w && h)) return;
    if(Math.abs(w - h) < .01 && rx * 2 >= w - .01) return;   /* 真圆 */
    svgTot++;
    if(rx > 0){ svgBad++; if(svgSample.length < 12) svgSample.push('rect ' + w + 'x' + h + ' rx=' + rx); }
  });
  document.title = 'CR:' + JSON.stringify({charts: charts, series: total, bad: bad, sample: out,
                                           svgTot: svgTot, svgBad: svgBad, svgSample: svgSample});
}
window.addEventListener('load', function(){ setTimeout(__crTick, 1500); });
setTimeout(__crTick, 4000);
setTimeout(__crTick, 7000);
</script>
"""

if re.match(r'^https?://', TARGET):
    url = TARGET
    tmp = None
else:
    s = io.open(TARGET, encoding='utf-8').read()
    k = s.rindex('</body>')
    tmp = os.path.join(ROOT, '_work/_cr_probe.html')
    io.open(tmp, 'w', encoding='utf-8').write(s[:k] + JS + s[k:])
    url = 'file://' + tmp

cmd = [EDGE, '--headless=new', '--disable-gpu', '--no-sandbox', '--no-proxy-server',
       '--user-data-dir=' + UD, '--window-size=%d,900' % W,
       '--virtual-time-budget=12000', '--dump-dom', url]
r = subprocess.run(cmd, capture_output=True, text=True)
m = re.findall(r'<title>CR:(.*?)</title>', r.stdout, re.S)
if not m:
    print('❌ 取不到读数（页面没渲染出图表？）')
    sys.exit(1)
d = json.loads(m[-1].replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'))
print('图表实例 %d 张 / 系列 %d 条 / 非直角 %d 处' % (d['charts'], d['series'], d['bad']))
for x in d['sample']:
    print('  ⚠️', x)
print('SVG 方框 %d 个 / 仍带 rx %d 个' % (d.get('svgTot', 0), d.get('svgBad', 0)))
for x in d.get('svgSample', []):
    print('  ⚠️', x)
ok = (d['bad'] == 0 and d.get('svgBad', 0) == 0)
print('✅ 图表内无圆角（柱/饼/逐项/SVG）' if ok else '⚠️ 仍有图表圆角')

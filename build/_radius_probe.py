# -*- coding: utf-8 -*-
"""全站直角探针：统计页面上仍带圆角的元素（圆形 50% 视为合法）。"""
import io, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '_work/sq_all.html')
TMP = os.path.join(ROOT, '_work/_radius_probe.html')
UD = os.path.join(ROOT, '_work/edge-radius')

JS = u"""
<script>
window.addEventListener('load', function(){ setTimeout(tick, 1200); });
setTimeout(tick, 3000);
function tick(){
  var bad = [], circ = 0, total = 0;
  document.querySelectorAll('body *').forEach(function(el){
    var st = getComputedStyle(el);
    var r = st.borderTopLeftRadius + ' ' + st.borderTopRightRadius;
    var any = [st.borderTopLeftRadius, st.borderTopRightRadius,
               st.borderBottomLeftRadius, st.borderBottomRightRadius];
    var nonZero = any.some(function(v){ return v && v !== '0px'; });
    if (!nonZero) return;
    total++;
    var pct = any.some(function(v){ return /%/.test(v); });
    if (pct) { circ++; return; }
    var tag = el.tagName.toLowerCase();
    var cls = (el.className && typeof el.className === 'string') ? '.' + el.className.trim().split(/\\s+/).slice(0,3).join('.') : '';
    var key = tag + cls;
    if (bad.length < 400) bad.push({k: key, v: r, txt: (el.textContent||'').trim().slice(0,18)});
  });
  document.title = 'PROBE:' + JSON.stringify({total: total, circ: circ, bad: bad.slice(0, 60), nbad: bad.length});
}
</script>
"""

s = io.open(SRC, encoding='utf-8').read()
k = s.rindex('</body>')
io.open(TMP, 'w', encoding='utf-8').write(s[:k] + JS + s[k:])

cmd = [EDGE, '--headless=new', '--disable-gpu', '--no-sandbox', '--no-proxy-server',
       '--user-data-dir=' + UD, '--window-size=1440,900',
       '--virtual-time-budget=9000', '--dump-dom', 'file://' + TMP]
r = subprocess.run(cmd, capture_output=True, text=True)
m = re.search(r'<title>PROBE:(.*?)</title>', r.stdout, re.S)
if not m:
    print('❌ 取不到读数'); sys.exit(1)
d = json.loads(m.group(1).replace('&quot;', '"').replace('&amp;', '&'))
print('带圆角元素：%d 个（其中圆形 %d 个）' % (d['total'], d['circ']))
print('非圆形圆角残留：%d 个' % d['nbad'])
seen = set()
for x in d['bad']:
    if x['k'] in seen: continue
    seen.add(x['k'])
    print('  %-46s %-22s %s' % (x['k'][:46], x['v'], x['txt']))
if d['nbad'] == 0:
    print('✅ 全站无矩形圆角')
else:
    print('⚠️ 仍有矩形圆角')

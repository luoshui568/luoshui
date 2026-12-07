# -*- coding: utf-8 -*-
"""dump 每张图每个系列的实际颜色（含 colorStops 渐变），找残留暖黄。"""
import http.server, os, socketserver, subprocess, threading, io, shutil, json, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, '_work')
EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
PORT = 8792
CODE = sys.argv[1] if len(sys.argv) > 1 else '000792'
SRC = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, 'new.html')
PAGE = os.path.join(BASE, '_color_dump.html')

JS = r"""
<script>
function dumpColors(){
  var out = [];
  function walk(o, path, acc){
    if(!o) return;
    if(typeof o === 'string'){
      if(/^#|^rgb/.test(o)) acc.push(path + '=' + o);
      return;
    }
    if(typeof o !== 'object') return;
    if(Array.isArray(o)){ o.forEach(function(v,i){ walk(v, path + '[' + i + ']', acc); }); return; }
    for(var k in o){
      if(k === 'data' || k === 'xAxis' || k === 'yAxis' || k === 'legend') continue;
      walk(o[k], path + '.' + k, acc);
    }
  }
  document.querySelectorAll('div[_echarts_instance_]').forEach(function(d){
    var ins = echarts.getInstanceByDom(d); if(!ins) return;
    var o = ins.getOption();
    var box = d.closest('.chart-box') || d.parentNode;
    var title = (box && box.querySelector('h3,.ct,.chart-title')) ? box.querySelector('h3,.ct,.chart-title').innerText : '';
    (o.series || []).forEach(function(s){
      var acc = [];
      walk({itemStyle:s.itemStyle, lineStyle:s.lineStyle, areaStyle:s.areaStyle}, '', acc);
      if(s.color) acc.push('.color=' + (typeof s.color === 'string' ? s.color : JSON.stringify(s.color)));
      out.push({title: title.slice(0,40), name: (s.name||'?'), colors: acc});
    });
    (o.color||[]).forEach(function(c){ out.push({title:title.slice(0,40), name:'palette', colors:[String(c)]}); });
  });
  document.documentElement.setAttribute('data-cdump', JSON.stringify(out));
}
window.addEventListener('load', function(){ setTimeout(dumpColors, 4200); });
</script>
</body>"""

html = io.open(SRC, encoding='utf-8').read()
html = html.rsplit('</body>', 1)[0] + JS + html.rsplit('</body>', 1)[1]
io.open(PAGE, 'w', encoding='utf-8').write(html)

os.chdir(BASE)
class _S(socketserver.TCPServer):
    allow_reuse_address = True
    def handle_error(self, *a): pass
httpd = _S(('127.0.0.1', PORT), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
prof = '/tmp/edge_cdump'
shutil.rmtree(prof, ignore_errors=True)
r = subprocess.run([EDGE, '--headless=new', '--no-sandbox', '--disable-gpu',
                    '--user-data-dir=' + prof, '--virtual-time-budget=26000',
                    '--window-size=1400,1200', '--dump-dom',
                    'http://127.0.0.1:%d/_color_dump.html?code=%s' % (PORT, CODE)],
                   capture_output=True, timeout=240)
httpd.shutdown()
dom = r.stdout.decode('utf-8', 'replace')
m = re.search(r'data-cdump="(.*?)"', dom, re.S)
if not m:
    sys.exit('未写入')
raw = m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&#39;', "'")
data = json.loads(raw)


def warm(hexs):
    mm = re.match(r'#([0-9a-fA-F]{6})', hexs)
    if not mm:
        return None
    hx = mm.group(1)
    r_, g_, b_ = int(hx[0:2], 16) / 255, int(hx[2:4], 16) / 255, int(hx[4:6], 16) / 255
    mx, mn = max(r_, g_, b_), min(r_, g_, b_)
    d = mx - mn
    if not d:
        return None
    if mx == r_:
        h = ((g_ - b_) / d) % 6
    elif mx == g_:
        h = (b_ - r_) / d + 2
    else:
        h = (r_ - g_) / d + 4
    h *= 60
    s = d / mx
    if 18 <= h <= 72 and s > 0.25 and mx > 0.25:
        return '#%s h=%.0f s=%.2f v=%.2f' % (hx, h, s, mx)
    return None


n = 0
for item in data:
    ws = [w for w in (warm(c.split('=')[-1]) for c in item['colors']) if w]
    if ws:
        n += 1
        print('【%s】%s' % (item['title'], item['name']))
        for c, w in zip(item['colors'], [warm(c.split('=')[-1]) for c in item['colors']]):
            print('    ', c, ('  <<< 偏黄 ' + w) if w else '')
print('偏黄系列数:', n)

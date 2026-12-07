# -*- coding: utf-8 -*-
"""三色强调条探针（2026-12-07）。

用法： python build/_acc_probe.py <code> [页面文件，默认 _work/new.html]

确认所有「左侧竖条」都是纯色、且红/蓝/紫三色都在用。
判据：
  · 竖条 = 伪元素，position:absolute，left≈0，宽 2~6px，高 ≥ 12px
  · 竖条 background-image 必须为 none（渐变已废）
  · 颜色集合必须含 红 #a82020 / 蓝 #4084ca（2026-12-07 第 20 轮由浅蓝 #5aa7dd 改宝蓝）/ 紫 #5c3a6e
"""
import http.server, os, socketserver, subprocess, sys, threading, io, shutil, json, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, '_work')
EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
PORT = 8781
SRC  = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, 'new.html')
PAGE = os.path.join(BASE, '_acc_probe.html')
CODE = sys.argv[1] if len(sys.argv) > 1 else '000792'

JS = r"""
function accProbe(){
  var out = {bars:[], grad:0, colors:{}, n:0};
  var all = document.querySelectorAll('#kpis > .stat, .dcards .dcard, #mods .card > ul > li, #mods .card > ul + p, .hist .h-card, .sc-total, .peer-wrap, .gr-txt, .essence .et');
  var seen = [];
  Array.prototype.forEach.call(all, function(el){
    ['::before','::after'].forEach(function(ps){
      var cs = getComputedStyle(el, ps);
      if(cs.content === 'none' || cs.position !== 'absolute') return;
      var w = parseFloat(cs.width), l = parseFloat(cs.left), h = parseFloat(cs.height);
      if(!(w >= 2 && w <= 6 && Math.abs(l) < 0.6)) return;
      if(!(h >= 12)) return;
      var bg = cs.backgroundImage || '';
      var bc = cs.backgroundColor || '';
      if(bg !== 'none') out.grad++;
      out.n++;
      out.colors[bc] = (out.colors[bc] || 0) + 1;
      if(out.bars.length < 60){
        var host = el.className && typeof el.className === 'string' ? el.className : el.tagName;
        out.bars.push(host.split(' ')[0] + ps + ' ' + Math.round(w) + 'x' + Math.round(h) + ' ' + bc + ' img=' + (bg === 'none' ? 'none' : 'YES'));
      }
    });
  });
  document.documentElement.setAttribute('data-probe', JSON.stringify(out));
}
window.addEventListener('load', function(){ setTimeout(accProbe, 3000); });
"""

html = io.open(SRC, encoding='utf-8').read()
html = html.rsplit('</body>', 1)[0] + '<script>' + JS + '</script>\n</body>' + html.rsplit('</body>', 1)[1]
io.open(PAGE, 'w', encoding='utf-8').write(html)

os.chdir(BASE)
class _Srv(socketserver.TCPServer):
    allow_reuse_address = True
    def handle_error(self, *a): pass
httpd = _Srv(('127.0.0.1', PORT), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()

prof = '/tmp/edge_acc_probe'
shutil.rmtree(prof, ignore_errors=True)
url = 'http://127.0.0.1:%d/%s?code=%s' % (PORT, os.path.basename(PAGE), CODE)
r = subprocess.run([EDGE, '--headless=new', '--no-sandbox', '--disable-gpu',
                    '--user-data-dir=' + prof, '--virtual-time-budget=14000',
                    '--window-size=1400,1200', '--dump-dom', url],
                   capture_output=True, timeout=240)
httpd.shutdown()
dom = r.stdout.decode('utf-8', 'replace')
m = re.search(r'data-probe="(.*?)"', dom, re.S)
if not m:
    sys.exit('探针未写入（页面没渲染完？）')
raw = m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&#39;', "'")
d = json.loads(raw)
print('竖条总数:', d['n'])
print('仍为渐变的:', d['grad'])
print('颜色分布:', d['colors'])
for b in d['bars']:
    print('  ', b)

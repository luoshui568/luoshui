# -*- coding: utf-8 -*-
"""清爽色系探针：抓渲染后仍偏暖黄的元素与图表系列色。

用法： python build/_fresh_probe.py <code> [页面文件，默认 _work/new.html]

判据（HSV）：
  偏暖黄 = 色相 18~72 且 饱和 > 0.18 且 明度 > 0.25
  （低饱和的米白底允许存在：明度 > 0.93 且饱和 < 0.10 视为奶白，放行）
"""
import http.server, os, socketserver, subprocess, sys, threading, io, shutil, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, '_work')
EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
PORT = 8785

CODE = sys.argv[1] if len(sys.argv) > 1 else '000792'
SRC = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, 'new.html')
PAGE = os.path.join(BASE, '_fresh_probe.html')

JS = r"""
<script>
function freshProbe(){
  function hsv(c){
    c = String(c==null?'':c);
    var m=/^rgba?\((\d+),\s*(\d+),\s*(\d+)/.exec(c);
    var r,g,b;
    if(m){ r=+m[1]/255; g=+m[2]/255; b=+m[3]/255; }
    else{
      /* ★ 图表 opt 里的颜色是 #rrggbb —— 老版本只解析 rgb() 就把整块图表漏了 */
      var h6=/^#([0-9a-f]{6})$/i.exec(c), h3=/^#([0-9a-f]{3})$/i.exec(c);
      if(h6){ r=parseInt(h6[1].slice(0,2),16)/255; g=parseInt(h6[1].slice(2,4),16)/255; b=parseInt(h6[1].slice(4,6),16)/255; }
      else if(h3){ r=parseInt(h3[1][0]+h3[1][0],16)/255; g=parseInt(h3[1][1]+h3[1][1],16)/255; b=parseInt(h3[1][2]+h3[1][2],16)/255; }
      else return null;
    }
    var mx=Math.max(r,g,b),mn=Math.min(r,g,b),d=mx-mn,h=0;
    if(d){ if(mx===r) h=((g-b)/d)%6; else if(mx===g) h=(b-r)/d+2; else h=(r-g)/d+4; h*=60; if(h<0)h+=360; }
    return {h:h,s:mx?d/mx:0,v:mx};
  }
  function warm(s){
    var c=hsv(s); if(!c) return false;
    if(c.h<18||c.h>72) return false;
    if(c.s<0.18) return false;
    if(c.v<0.25) return false;
    if(c.v<0.45 && c.s<0.35) return false;   /* 深褐灰正文文字放行（不是「黄」） */
    if(c.v>0.93 && c.s<0.10) return false;   /* 奶白放行 */
    return true;
  }
  var out={css:[], chart:[], grad:[], n:0};
  var els=document.querySelectorAll('body *');
  out.n=els.length;
  for(var i=0;i<els.length;i++){
    var el=els[i], cs=getComputedStyle(el);
    /* 首屏 kicker 是用户指定要改回的金色（2026-12-07 第 20 轮），放行 */
    if(el.className&&typeof el.className==='string'&&el.className.indexOf('kicker')>=0) continue;
    var tag=el.tagName.toLowerCase()+(el.className&&typeof el.className==='string'?'.'+el.className.trim().split(/\s+/).slice(0,2).join('.'):'');
    ['color','backgroundColor','borderTopColor','borderLeftColor','borderBottomColor','borderRightColor'].forEach(function(p){
      var v=cs[p];
      if(v && warm(v)) out.css.push(tag+' '+p+'='+v+' :: '+(el.outerHTML||'').slice(0,110));
    });
    var bi=cs.backgroundImage||'';
    if(bi.indexOf('gradient')>=0){
      var cols=bi.match(/rgba?\([^)]+\)/g)||[];
      cols.forEach(function(c){ if(warm(c)) out.grad.push(tag+' '+c); });
    }
  }
  /* 图表系列色 */
  if(window.echarts){
    document.querySelectorAll('div[_echarts_instance_]').forEach(function(d){
      var ins=echarts.getInstanceByDom(d); if(!ins) return;
      var o=ins.getOption();
      /* ★ 必须递归到 colorStops —— 柱子/面积图用的是渐变对象，
         `itemStyle.color` 不是字符串，老版本只判 string 就全漏了（2026-12-07 修）。 */
      function collect(o, acc){
        if(!o) return;
        if(typeof o === 'string'){ if(/^#|^rgb/i.test(o)) acc.push(o); return; }
        if(typeof o !== 'object') return;
        if(Object.prototype.toString.call(o)==='[object Array]'){ o.forEach(function(v){ collect(v, acc); }); return; }
        for(var k in o) collect(o[k], acc);
      }
      (o.series||[]).forEach(function(s){
        var arr=[];
        collect({itemStyle:s.itemStyle, lineStyle:s.lineStyle, areaStyle:s.areaStyle}, arr);
        (s.data||[]).forEach(function(it){
          if(it&&typeof it==='object'&&it.itemStyle) collect(it.itemStyle, arr);
        });
        arr.forEach(function(c){ if(warm(c)) out.chart.push((s.name||'?')+' '+c); });
      });
      (o.color||[]).forEach(function(c){ if(typeof c==='string'&&warm(c)) out.chart.push('palette '+c); });
    });
  }
  out.css=out.css.slice(0,40); out.chart=out.chart.slice(0,40); out.grad=out.grad.slice(0,40);
  document.documentElement.setAttribute('data-fresh', JSON.stringify(out));
}
window.addEventListener('load', function(){ setTimeout(freshProbe, 3200); });
</script>
</body>"""

html = io.open(SRC, encoding='utf-8').read()
html = html.rsplit('</body>', 1)[0] + JS + html.rsplit('</body>', 1)[1]
io.open(PAGE, 'w', encoding='utf-8').write(html)

os.chdir(BASE)
class _Srv(socketserver.TCPServer):
    allow_reuse_address = True
    def handle_error(self, *a):
        pass
httpd = _Srv(('127.0.0.1', PORT), http.server.SimpleHTTPRequestHandler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()

url = 'http://127.0.0.1:%d/_fresh_probe.html?code=%s' % (PORT, CODE)
prof = '/tmp/edge_fresh_probe'
shutil.rmtree(prof, ignore_errors=True)
cmd = [EDGE, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
       '--user-data-dir=' + prof, '--virtual-time-budget=15000', '--dump-dom', url]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
httpd.shutdown()

dom = r.stdout
import re
m = re.search(r'data-fresh="(.*?)"', dom, re.S)
if not m:
    sys.exit('探针未写入（页面没渲染完？）')
raw = m.group(1).replace('&quot;', '"').replace('&amp;', '&').replace('&#39;', "'")
d = json.loads(raw)

print('元素总数', d['n'])
print('偏黄 color/border', len(d['css']))
for x in d['css']:
    print('   ', x)
print('偏黄 渐变停靠点', len(d['grad']))
for x in d['grad']:
    print('   ', x)
print('偏黄 图表系列', len(d['chart']))
for x in d['chart']:
    print('   ', x)

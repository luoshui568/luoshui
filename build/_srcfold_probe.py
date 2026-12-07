# -*- coding: utf-8 -*-
"""来源脚注折叠探针。

判据：
  ① 页面上所有「来源」类 p.src 都已折叠（data-fold=1）；
  ② 默认全部收起（data-open=0，.src-b 的 computed display 为 none）；
  ③ 点一下能展开（display 变 inline、aria-expanded 变 true），再点收回；
  ④ 折叠没有删字：收起状态下 `.src-b` 的 textContent 仍然非空；
  ⑤ 「评分说明 / 填写说明」这类解释性 p.src **不许**被折。

⚠️ 走本地 http（`file://` 只读得到内嵌种子数据）：
   `python build/_srcfold_probe.py _work/ax1.html 000792`

用法：_srcfold_probe.py <本地html> [code] [宽]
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
function __sfTick(){
  var all = document.querySelectorAll('p.src');
  var folded = 0, open = 0, wrong = [], kept = 0, textLost = [], scoreFolded = 0;
  for(var i = 0; i < all.length; i++){
    var p = all[i];
    var raw = (p.textContent || '').replace(/\\s+/g, '');
    /* p.src 不只放来源：口径 / 权益乘数公式 / 评分说明 / 免责声明也用它。
       只折「来源」类，其余必须保持展开 —— 折了等于把口径与免责声明藏起来。 */
    if(!/^(数据|资料|图表)?来源/.test(raw)){
      if(p.getAttribute('data-fold') === '1'){ scoreFolded++; if(wrong.length < 6) wrong.push('误折:' + raw.slice(0, 14)); }
      continue;
    }
    if(p.getAttribute('data-fold') !== '1'){ if(wrong.length < 6) wrong.push('未折:' + raw.slice(0, 16)); continue; }
    folded++;
    var b = p.querySelector('.src-b');
    if(!b){ if(wrong.length < 6) wrong.push('无 src-b:' + raw.slice(0, 14)); continue; }
    if(p.getAttribute('data-open') === '1') open++;
    if(getComputedStyle(b).display !== 'none'){ if(wrong.length < 6) wrong.push('未收起:' + raw.slice(0, 14)); }
    if((b.textContent || '').replace(/\\s+/g, '').length > 4) kept++;
    else if(textLost.length < 6) textLost.push(raw.slice(0, 18));
  }
  var probe = null;
  for(var j = 0; j < all.length; j++){
    if(all[j].getAttribute('data-fold') === '1'){ probe = all[j]; break; }
  }
  var clickOpen = null, clickClose = null, aria = null;
  if(probe){
    var pb = probe.querySelector('.src-b');
    probe.click();
    clickOpen = (probe.getAttribute('data-open') === '1') && getComputedStyle(pb).display !== 'none';
    aria = probe.getAttribute('aria-expanded');
    probe.click();
    clickClose = (probe.getAttribute('data-open') === '0') && getComputedStyle(pb).display === 'none';
  }
  document.documentElement.setAttribute('data-probe',
    encodeURIComponent(JSON.stringify({all: all.length, folded: folded, open: open,
      wrong: wrong, kept: kept, textLost: textLost, scoreFolded: scoreFolded,
      clickOpen: clickOpen, clickClose: clickClose, aria: aria})));
}
window.addEventListener('load', __sfTick);
setInterval(__sfTick, 400);
__sfTick();
</script>
"""

s = io.open(SRC, encoding='utf-8').read()
k = s.rindex('</body>')
name = '_sf_probe.html'
tmp = os.path.join(os.path.dirname(os.path.abspath(SRC)), name)
io.open(tmp, 'w', encoding='utf-8').write(s[:k] + JS + s[k:])
url = BASE + quote(name) + ('?code=' + CODE if CODE else '')
print('探针页', url)

cmd = [EDGE, '--headless=new', '--disable-gpu', '--no-sandbox', '--no-proxy-server',
       '--user-data-dir=' + os.path.join(ROOT, '_work/edge-sf'), '--window-size=%d,900' % W,
       '--virtual-time-budget=15000', '--dump-dom', url]
r = subprocess.run(cmd, capture_output=True, text=True)
m = re.findall(r'data-probe="([^"]*)"', r.stdout)
if not m:
    print('❌ 取不到读数 —— 检查本地服务是否在跑（%s）' % BASE)
    sys.exit(1)
d = json.loads(unquote(m[-1]))
print('p.src 共 %d 个：已折 %d / 默认展开 %d / 正文仍在 %d'
      % (d['all'], d['folded'], d['open'], d['kept']))
print('点击展开 =%s，再点收回 =%s（aria-expanded 点击后 = %s）'
      % (d['clickOpen'], d['clickClose'], d['aria']))
ok = True


def chk(cond, label, got):
    global ok
    if not cond:
        ok = False
    print('  %s %s（%s）' % ('✅' if cond else '❌', label, got))


chk(d['folded'] > 0, '有来源脚注被折叠', d['folded'])
chk(d['open'] == 0, '默认全部收起', '展开 %d 个' % d['open'])
chk(not d['wrong'], '每个都折对且显示 none', d['wrong'][:3] or '无异常')
chk(d['kept'] == d['folded'], '折叠没删字（正文仍在 DOM）', '%d/%d' % (d['kept'], d['folded']))
chk(d['scoreFolded'] == 0, '非来源类（口径/评分/免责）未被折', d['scoreFolded'])
chk(d['clickOpen'] is True, '点击可展开', d['clickOpen'])
chk(d['clickClose'] is True, '再点可收回', d['clickClose'])
chk(d['aria'] == 'true', 'aria-expanded 同步', d['aria'])
print('✅ 来源折叠全部通过' if ok else '❌ 来源折叠有问题')

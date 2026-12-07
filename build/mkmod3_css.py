# -*- coding: utf-8 -*-
"""把模块 3「股东结构」的样式追加进 build/report_theme.css（幂等，用标记块替换）。"""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
CSSP = os.path.join(HERE, 'report_theme.css')

MARK = '/* ===== 模块3 · 股东结构（环形占比 + 股权树） ===== */'

BLOCK = MARK + """
  /* 环形占比：中间镂空放公司 logo */
  .sh3-top{display:grid;grid-template-columns:1.02fr 1fr;gap:20px;align-items:start;}
  .sh3-donut{position:relative;width:100%;max-width:316px;margin:4px auto 0;}
  .sh3-donut svg{display:block;width:100%;height:auto;}
  .sh3-hole{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);
    width:47%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;}
  .sh3-hole img{width:60%;max-width:78px;height:auto;display:block;margin:0 0 2px;}
  .sh3-hole .nm{font-size:14.5px;font-weight:800;color:#232326;letter-spacing:.6px;line-height:1.12;}
  .sh3-hole .cd{font-size:10.5px;color:#85858a;letter-spacing:.9px;margin-top:2px;}
  /* 图例 */
  .sh3-leg{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px;}
  .sh3-leg .it{border:1px solid #e8e7e5;border-left:3px solid #c0392b;border-radius:0;padding:9px 12px;
    background:linear-gradient(160deg,#fff,#fcfcfc);}
  /* 第 23 轮：图例卡按语义配色条 —— 国资朱红、其他流通宝蓝（与环图/圆点同色） */
  .sh3-leg .it:nth-child(2){border-left-color:#2f6fb5;}
  .sh3-leg .hd{display:flex;align-items:center;gap:6px;font-size:12.5px;color:#46464b;line-height:1.3;}
  .sh3-leg .dot{width:10px;height:10px;border-radius:0;flex:none;}
  .sh3-leg .big{font-size:19px;font-weight:800;margin-top:4px;letter-spacing:.5px;}
  .sh3-leg .big small{font-size:11.5px;font-weight:600;color:#85858a;margin-left:3px;}
  .sh3-leg .sub{font-size:11.5px;color:#85858a;margin-top:1px;}
  /* 关键持股指标 */
  .sh3-stats{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 4px;}
  .sh3-stats .it{border:1px solid #e8e7e5;border-left:3px solid #c0392b;border-radius:0;padding:10px 12px;
    background:linear-gradient(160deg,#fff,#fcfcfc);}
  .sh3-stats .it .k{font-size:12px;color:#85858a;}
  .sh3-stats .it .v{font-size:17px;font-weight:800;color:#232326;margin-top:3px;letter-spacing:.3px;}
  .sh3-stats .it .v small{font-size:11.5px;font-weight:600;color:#85858a;margin-left:2px;}
  .sh3-stats .it.gold{background:linear-gradient(160deg,#fffdf6,#fbfaf6);border-color:#f4f1e9;border-left-color:#2f6da8;}
  .sh3-stats .it.gold .v{color:#2f6da8;}
  /* 第 23 轮（2026-12-07）：用户令「股权特点解读这块内容也做成卡片条的形式」
     —— 去掉圆点，每条独立成卡：白底 + 1px 浅框 + 左侧 3px 朱红条，与上方图例卡同族。 */
  .sh3-ul{list-style:none;margin:10px 0 0;padding:0;font-size:13px;line-height:1.72;}
  .sh3-ul li{background:linear-gradient(160deg,#fff,#fcfcfc);border:1px solid #e8e7e5;
    border-left:3px solid #c0392b;border-radius:0;padding:9px 13px;margin-bottom:8px;}
  /* 股权结构树 */
  .sh3-tree{margin:12px 0 6px;border:1px solid #f0f0f0;border-radius:0;
    padding:16px 12px 10px;background:linear-gradient(180deg,#fdfdfd,#fff);}
  .sh3-tree svg{display:block;width:100%;height:auto;}
  .sh3-tree .cap{margin:6px 0 0;text-align:center;font-size:11.5px;color:#85858a;line-height:1.7;}
  @media(max-width:860px){ .sh3-top{grid-template-columns:1fr;} }
"""

s = io.open(CSSP, encoding='utf-8').read()
i = s.find(MARK)
if i >= 0:
    s = s[:i].rstrip() + '\n'
    print('已移除旧样式块，重新追加')
s = s.rstrip() + '\n\n' + BLOCK
io.open(CSSP, 'w', encoding='utf-8').write(s)
print('report_theme.css -> %d bytes, 标记块 %s' % (os.path.getsize(CSSP), 'ok'))

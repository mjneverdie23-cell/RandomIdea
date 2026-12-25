"""out/booklet.json + pictures -> release/instructions.pdf (A4 landscape)"""
import json, os, subprocess, html; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
D = json.load(open('out/booklet.json')); CN = {0: 'black', 1: 'blue', 2: 'green', 4: 'red', 14: 'yellow', 15: 'white', 19: 'tan', 70: 'reddish brown', 71: 'light gray', 72: 'dark gray', 78: 'light nougat', 84: 'medium nougat', 92: 'nougat', 272: 'dark blue', 33: 'trans dark blue', 40: 'trans black', 41: 'trans medium blue', 43: 'trans light blue', 47: 'trans clear'}
def jpg(f): a = f'out/{f}'; b = a[:-3] + 'jpg'; Image.open(a).convert('RGB').save(b, quality=86); return f[:-3] + 'jpg'
fs = [s['img'] for p in D['pages'] for s in p['steps']] + [f'steps/lot_{p}_{c}.png' for p, c, n, t in D['lots']]
with ThreadPoolExecutor(4) as ex: list(ex.map(jpg, fs))
j = lambda f: f[:-3] + 'jpg'; H = ['''<meta charset=utf8><style>@page{size:297mm 210mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Helvetica,Arial,sans-serif;color:#222}
.pg{width:297mm;height:209.8mm;padding:9mm 10mm 8mm;page-break-after:always;position:relative;background:#e8e8e8;overflow:hidden}h1{font-size:15pt;margin:0 0 1mm}.nt{font-size:9.5pt;color:#444;margin:0 0 2mm;max-width:250mm}.g{display:grid;grid-template-columns:1fr 1fr;gap:3mm;height:176mm;grid-template-rows:1fr 1fr}
.s{position:relative;border:.3mm solid #c4c4c4;border-radius:2mm;overflow:hidden}.s img.m{position:absolute;right:0;bottom:0;height:100%;width:78%;object-fit:contain}.no{position:absolute;left:3mm;bottom:2mm;font-size:22pt;font-weight:700}.ti{position:absolute;left:16mm;bottom:4mm;font-size:8pt;color:#555}
.c{position:absolute;left:2mm;top:2mm;background:#f7f7f4;border:.25mm solid #999;border-radius:1.5mm;padding:1mm;display:flex;flex-wrap:wrap;width:37mm;gap:.5mm}.c.w{width:54mm}.c div{width:16.8mm;font-size:7pt;text-align:center;line-height:1.05}.c img{width:14.5mm;height:8.2mm;object-fit:contain;mix-blend-mode:multiply}.pn{position:absolute;right:10mm;bottom:2.5mm;font-size:8pt;color:#666}
.pl{display:grid;grid-template-columns:repeat(10,1fr);gap:1.5mm}.pl div{background:#f7f7f4;border-radius:1.5mm;text-align:center;font-size:6.6pt;padding:1mm;height:27mm;overflow:hidden}.pl img{height:13mm;max-width:100%;mix-blend-mode:multiply}.pl b{font-size:9pt}</style>''']
pn = 1
def page(x, t='', n=''):
    global pn; H.append(f'<div class=pg>{f"<h1>{t}</h1>" if t else ""}{f"<p class=nt>{n}</p>" if n else ""}{x}<div class=pn>{pn}</div></div>'); pn += 1
page(f'<img src="cover.jpg" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover"><div style="position:absolute;left:14mm;top:13mm"><div style="font-size:36pt;font-weight:700;line-height:1.05">Oslo Opera House</div><div style="font-size:14pt;margin-top:3mm">Building instructions · {D["total"]} pieces · 64 × 51 × 22 cm</div></div><div style="position:absolute;left:14mm;bottom:9mm;width:200mm;font-size:8.5pt;line-height:1.4">New pieces are outlined in orange. The box in the corner shows the pieces for the step.<br>Private fan design. Not an official LEGO® set and not made, approved or sponsored by the LEGO Group, the Norwegian National Opera &amp; Ballet or the architects Snøhetta.</div>')
k = 0
for p in D['pages']:
    pass
    st = p['steps']
    for a in range(0, len(st), 4):
        x = ''
        for s in st[a:a + 4]:
            k += 1; c = ''.join(f'<div><img src="steps/lot_{q}_{co}.jpg"><br><b>{n}×</b> {q}</div>' for (q, co), n in s['lots']) if s['lots'] else ''
            x += f'<div class=s><img class=m src="{j(s["img"])}">' + (f'<div class="c{" w" if len(s["lots"]) > 12 else ""}">{c}</div>' if c else '') + f'<div class=no>{k}</div><div class=ti>{html.escape(s["title"])}</div></div>'
        page(f'<div class=g style="{"grid-template-rows:1fr" if len(st) <= 2 else ""}">{x}</div>', p['title'] + (f' <span style="font-weight:400;font-size:10pt;color:#666">continued</span>' if a else ''), p['note'] if not a else '')
L = D['lots']
for a in range(0, len(L), 60): page('<div class=pl>' + ''.join(f'<div><img src="steps/lot_{p}_{c}.jpg"><br><b>{n}×</b> {p}<br>{CN[c]}</div>' for p, c, n, t in L[a:a + 60]) + '</div>', 'Parts list', f'{len(L)} kinds, {D["total"]} pieces. Numbers are LDraw part numbers; the ready-made order lists use the shop numbers.' if a == 0 else '')
open('out/booklet.html', 'w').write(''.join(H)); subprocess.run(['node', '-e', "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file://'+process.cwd()+'/out/booklet.html',{waitUntil:'load'});await p.pdf({path:'release/instructions.pdf',width:'297mm',height:'210mm',printBackground:true});await b.close()})()"], check=True); print('pages', pn - 1, os.path.getsize('release/instructions.pdf') // 1024, 'kB')

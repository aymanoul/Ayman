#!/usr/bin/env python3
"""Foto-Story im @sunnahmoschee-Design (1080x1920, Export 2160x3840 JPG).

  python3 foto_story.py FOTO.jpg AUSGABE.jpg --label "EINGANG" --icon door
        [--balken "PROJEKT MOSCHEE NEUBAU"] [--spende] [--blur-ab 1270] [--karte-y 1695]

Modus 1 (Standard): Vollbild + Logo/Socials oben + goldener Balken + Navy-Label-Pille unter dem Logo.
Modus 2 (--spende): zusätzlich Unschärfe-Verlauf von unten + weiße Spendenkarte (78 %) + Adresse.
Benötigt im Skill-Ordner: assets/, node_modules (npm i @fontsource/montserrat @fontsource/bebas-neue @fontsource/amiri @fortawesome/fontawesome-free)
"""
import argparse, os, numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
ICONS={'door':'&#xf52b;','tree':'&#xf1bb;','parking':'&#xf540;','mosque':'&#xf678;','school':'&#xf19d;','users':'&#xf0c0;','building':'&#xf1ad;','solar':'&#xf5ba;','star':'&#xf005;','book':'&#xf02d;','calendar':'&#xf133;','location':'&#xf3c5;'}
ap=argparse.ArgumentParser(); ap.add_argument('foto'); ap.add_argument('out')
ap.add_argument('--label',default=''); ap.add_argument('--icon',default='mosque')
ap.add_argument('--balken',default='PROJEKT MOSCHEE NEUBAU')
ap.add_argument('--spende',action='store_true'); ap.add_argument('--blur-ab',type=int,default=1270); ap.add_argument('--karte-y',type=int,default=1695)
a=ap.parse_args()
# Bild auf 9:16 (2160x3840)
im=Image.open(a.foto).convert('RGB'); W,H=2160,3840
s=max(W/im.width,H/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
l=(im.width-W)//2; t=(im.height-H)//2; im=im.crop((l,t,l+W,t+H)).filter(ImageFilter.UnsharpMask(radius=2,percent=40,threshold=2))
if a.spende:
    bl=im.filter(ImageFilter.GaussianBlur(28)); y=np.arange(H)[:,None]/2
    m=np.clip((y-a.blur_ab)/170,0,1); m=m*m*(3-2*m)
    out=np.asarray(im).astype(float)*(1-m[...,None])+np.asarray(bl).astype(float)*m[...,None]
    d=np.clip((y-(a.blur_ab-20))/500,0,1)*0.35; out=out*(1-d[...,None])+np.array([16,17,40])*d[...,None]
    im=Image.fromarray(out.astype(np.uint8))
bg=os.path.join(ROOT,'_bg.jpg'); im.save(bg,quality=93)
nm='node_modules'
css=f'''
@font-face{{font-family:Bebas;src:url({nm}/@fontsource/bebas-neue/files/bebas-neue-latin-400-normal.woff2)}}
@font-face{{font-family:Mont;font-weight:500;src:url({nm}/@fontsource/montserrat/files/montserrat-latin-500-normal.woff2)}}
@font-face{{font-family:Mont;font-weight:600;src:url({nm}/@fontsource/montserrat/files/montserrat-latin-600-normal.woff2)}}
@font-face{{font-family:Mont;font-weight:700;src:url({nm}/@fontsource/montserrat/files/montserrat-latin-700-normal.woff2)}}
@font-face{{font-family:Mont;font-weight:800;src:url({nm}/@fontsource/montserrat/files/montserrat-latin-800-normal.woff2)}}
@font-face{{font-family:Mont;font-weight:500;font-style:italic;src:url({nm}/@fontsource/montserrat/files/montserrat-latin-500-italic.woff2)}}
@font-face{{font-family:Amiri;src:url({nm}/@fontsource/amiri/files/amiri-arabic-400-normal.woff2)}}
@font-face{{font-family:FAS;font-weight:900;src:url({nm}/@fortawesome/fontawesome-free/webfonts/fa-solid-900.woff2)}}
@font-face{{font-family:FAB;src:url({nm}/@fortawesome/fontawesome-free/webfonts/fa-brands-400.woff2)}}
:root{{--navy:#212242;--gold:#CA9E4E;--goldd:#B88A38;--gold2:#E2C27F}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden}}
.a{{position:absolute}}
.soc{{position:absolute;right:60px;top:198px;text-align:right}}.soc .ic{{display:flex;gap:10px;justify-content:flex-end}}
.soc .ic span{{width:46px;height:46px;border-radius:10px;background:#fff;color:var(--navy);font-family:FAB;font-size:26px;display:flex;align-items:center;justify-content:center}}
.soc .h{{margin-top:9px;font-family:Mont;font-weight:700;font-size:26px;color:#fff;text-shadow:0 1px 6px rgba(0,0,0,.4)}}
.lab{{position:absolute;left:56px;top:338px;display:flex;flex-direction:column;align-items:flex-start;gap:14px}}
.lab .s{{padding:8px 22px 7px;background:linear-gradient(180deg,#D2A95A,var(--gold) 55%,#BE9344);font-family:Bebas;font-size:38px;color:#fff;transform:skewX(-10deg)}}
.lab .k{{display:flex;align-items:center;gap:16px;padding:16px 32px 15px;border-radius:50px;background:var(--navy);border:3px solid var(--gold);font-family:Mont;font-weight:800;font-size:40px;letter-spacing:.16em;color:#fff;box-shadow:0 10px 26px rgba(4,5,20,.45)}}
.lab .k i{{font-style:normal;font-family:FAS;font-weight:900;color:var(--gold);font-size:36px}}
.don{{position:absolute;width:970px;background:#fff;border-radius:32px;overflow:hidden;box-shadow:0 0 80px rgba(80,105,230,.32),0 26px 50px rgba(4,5,20,.4);zoom:.78}}
.dh{{padding:18px 36px 15px;background:linear-gradient(180deg,#D2A95A,var(--gold) 55%,#BE9344);color:#fff;display:flex;align-items:center;justify-content:space-between}}
.dh small{{font-family:Mont;font-weight:700;font-size:20px;letter-spacing:3.5px}}.dh b{{font-family:Bebas;font-weight:400;font-size:68px;transform:skewX(-10deg);display:inline-block}}
.hd3{{padding:13px 34px 12px;background:#F6F0E2;border-bottom:2px solid rgba(202,158,78,.35);font-family:Mont,Amiri;font-style:italic;font-weight:500;font-size:25.5px;line-height:1.36;color:#34353f;text-align:center}}
.hd3 b{{font-style:normal;font-weight:800;color:var(--navy)}}.hd3 em{{font-style:normal;font-weight:700;color:var(--goldd)}}
.db{{display:flex;align-items:center;gap:26px;padding:18px 34px 20px}}.dl{{flex:1;display:flex;flex-direction:column;gap:12px}}
.hd2{{display:flex;align-items:center;gap:14px;font-family:Bebas;font-size:48px;color:var(--navy)}}
.hd2 i{{font-style:normal;width:54px;height:54px;border-radius:50%;background:var(--navy);color:var(--gold);font-family:FAS;font-weight:900;font-size:23px;display:flex;align-items:center;justify-content:center}}
.kv small{{display:block;font-family:Mont;font-weight:700;font-size:19px;letter-spacing:3px;color:var(--goldd)}}.kv b{{display:block;font-family:Mont;font-weight:700;font-size:27px;color:var(--navy)}}.kv b.ib{{font-weight:800;font-size:31px}}
.qrw{{position:relative;width:266px;height:266px;padding:17px;border-radius:18px;border:3px solid rgba(202,158,78,.55)}}.qrw img{{width:100%;height:100%}}
.pp{{position:absolute;left:50%;top:50%;width:58px;height:58px;margin:-29px 0 0 -29px;border-radius:13px;background:#fff;display:flex;align-items:center;justify-content:center;font-family:FAB;font-size:37px;color:var(--navy)}}
.cap{{margin-top:10px;text-align:center;font-family:Mont;font-weight:800;font-size:23px;letter-spacing:3px;color:var(--navy)}}.cap i{{font-style:normal;font-family:FAB;color:var(--gold)}}
.adr{{position:absolute;left:0;width:1080px;top:1768px;text-align:center;font-family:Mont;font-weight:500;font-size:23.5px;color:rgba(255,255,255,.85)}}.adr i{{font-style:normal;font-family:FAS;color:var(--gold);margin-right:12px}}
'''
lab='' if a.spende and not a.label else f'<div class="lab"><div class="s">{a.balken}</div>'+(f'<div class="k"><i>{ICONS.get(a.icon,a.icon)}</i>{a.label}</div>' if a.label else '')+'</div>'
spende='' if not a.spende else f'''<div class="don" style="top:{a.karte_y}px;left:{(1080-970*.78)/2/.78:.1f}px">
<div class="dh"><small>PROJEKT MOSCHEE NEUBAU</small><b>JETZT SPENDEN</b></div>
<div class="hd3"><b>Der Prophet Muhammad <span style="font-family:Amiri">ﷺ</span> sagte:</b> „Wer für Allah&nbsp;ﷻ eine Moschee baut, dem baut Allah&nbsp;ﷻ ein Haus im Paradies.“ <em>(Sahih Muslim 533)</em></div>
<div class="db"><div class="dl"><div class="hd2"><i>&#xf19c;</i>PER ÜBERWEISUNG</div>
<div class="kv"><small>NAME</small><b>Marokkanischer Kulturverein<br>Ratingen e.V.</b></div>
<div class="kv"><small>IBAN</small><b class="ib">DE35 3345 0000 0042 3034 95</b></div>
<div class="kv"><small>VERWENDUNGSZWECK</small><b>„Neubau“</b></div></div>
<div><div class="qrw"><img src="assets/qr_pp.svg"><div class="pp">&#xf1ed;</div></div><div class="cap"><i>&#xf1ed;</i> PER PAYPAL</div></div></div></div>
<div class="adr"><i>&#xf3c5;</i>Masjid As-Sunnah · Am Westbahnhof 31, 40878 Ratingen</div>'''
html=f'''<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<img class="a" src="_bg.jpg" style="left:0;top:0;width:1080px;height:1920px">
<div class="a" style="left:0;top:0;width:1080px;height:420px;background:linear-gradient(180deg,rgba(16,17,40,.50),rgba(16,17,40,0))"></div>
<div class="a" style="left:0;bottom:0;width:1080px;height:620px;background:linear-gradient(0deg,rgba(16,17,40,.55),rgba(16,17,40,0))"></div>
<img class="a" src="assets/logo-horizontal-weiss.svg" style="left:58px;top:196px;height:102px">
<div class="soc"><div class="ic"><span>&#xf16d;</span><span>&#xe07b;</span><span>&#xf167;</span></div><div class="h">@sunnahmoschee</div></div>
{lab}{spende}
<script>Promise.all([document.fonts.ready,document.fonts.load('100px Bebas'),document.fonts.load('800 40px Mont'),document.fonts.load('40px FAB','\\uf16d'),document.fonts.load('900 40px FAS','\\uf1bb'),...[...document.images].map(i=>i.decode().catch(()=>0))]).then(()=>document.body.dataset.ok=1)</script></body></html>'''
p=os.path.join(ROOT,'_story.html'); open(p,'w',encoding='utf-8').write(html)
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=2)
    pg.goto('file://'+p); pg.wait_for_selector('body[data-ok]',timeout=60000); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(ROOT,'_shot.png')); b.close()
Image.open(os.path.join(ROOT,'_shot.png')).convert('RGB').save(a.out,quality=93)
print('fertig:',a.out)

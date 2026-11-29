#!/usr/bin/env python3
"""Rendert die Overlay-Ebene (Logo, Sprecher, Karaoke-Untertitel, Hook) als transparente PNG-Sequenz.

  python3 render_overlay.py timeline.json out_dir [--fps 30] [--from 0] [--to 88.1] [--only 4.0,10.5]

Erwartet im Arbeitsordner: overlay.html, assets/logo-gestapelt-weiss.svg, node_modules/@fontsource/*.
Danach mit ffmpeg über das 3D-Video legen (siehe SKILL.md, Abschnitt Compositing).
"""
import json, sys, os, argparse
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('timeline'); ap.add_argument('out')
ap.add_argument('--fps', type=float, default=30)
ap.add_argument('--html', default='overlay.html')
ap.add_argument('--from', dest='t0', type=float, default=0)
ap.add_argument('--to', dest='t1', type=float, default=None)
ap.add_argument('--only', default=None, help='kommagetrennte Zeiten für Probebilder')
ap.add_argument('--scale', type=float, default=1)
a = ap.parse_args()

tl = json.load(open(a.timeline, encoding='utf-8'))
os.makedirs(a.out, exist_ok=True)
t1 = a.t1 if a.t1 is not None else tl['duration']
times = [float(x) for x in a.only.split(',')] if a.only else \
        [a.t0 + i / a.fps for i in range(int(round((t1 - a.t0) * a.fps)))]

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=a.scale)
    pg.goto('file://' + os.path.abspath(a.html))
    pg.evaluate('tl => { window.TL = tl; }', tl)
    pg.evaluate('document.fonts.ready')
    pg.wait_for_timeout(400)
    for i, t in enumerate(times):
        pg.evaluate(f'window.setTime({t})')
        name = f't{t:06.2f}.png' if a.only else f'{i:05d}.png'
        pg.screenshot(path=os.path.join(a.out, name), omit_background=True)
        if i % 300 == 0:
            print(f'{i}/{len(times)}', flush=True)
    b.close()
print('fertig:', len(times), 'Bilder in', a.out)

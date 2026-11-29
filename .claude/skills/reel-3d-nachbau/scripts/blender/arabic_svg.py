#!/usr/bin/env python3
"""Arabischen Text korrekt geformt (HarfBuzz) als SVG-Pfade ausgeben.

Blender kann Arabisch NICHT selbst setzen (keine Verbindung der Buchstaben, falsche Richtung).
Deshalb: Text hier formen -> SVG -> in Blender importieren -> extrudieren.

  pip install uharfbuzz fonttools skia-pathops
  python3 arabic_svg.py "أبد الدهر" Amiri-Bold.ttf out.svg [--per-word]

--per-word schreibt jedes Wort als eigene <path id="w0">, <path id="w1">, ... (von rechts nach links
nummeriert = Sprechreihenfolge), damit man in Blender jedes Wort einzeln animieren kann.
Fonts: Amiri-Bold.ttf (github.com/aliftype/amiri/releases) oder ArefRuqaa-Bold.ttf für Wandschrift.
"""
import sys, argparse
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import pathops   # vereinigt überlappende Glyphen (sonst Löcher beim Extrudieren in Blender)


def shape(text, font_path, features=None):
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()          # erkennt RTL + arabische Schrift
    hb.shape(font, buf, features or {"kern": True, "liga": True})
    return buf.glyph_infos, buf.glyph_positions, face.upem


def text_to_svg(text, font_path, per_word=False):
    tt = TTFont(font_path)
    gs = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    infos, poss, upem = shape(text, font_path)
    # Cluster -> Wortindex (Wörter in logischer Reihenfolge, 0 = erstes gesprochenes Wort)
    starts, idx = [], 0
    for w in text.split(' '):
        starts.append(idx); idx += len(w) + 1   # uharfbuzz: Cluster = Zeichenindex
    def word_of(cluster):
        k = 0
        for i, s in enumerate(starts):
            if cluster >= s: k = i
        return k
    paths = {}
    x = 0
    asc = tt['hhea'].ascent
    for info, pos in zip(infos, poss):
        name = order[info.codepoint]
        key = word_of(info.cluster) if per_word else 0
        P = paths.setdefault(key, pathops.Path())
        pen = P.getPen(glyphSet=gs)
        # SVG-y nach unten: spiegeln, an Grundlinie ausrichten
        gs[name].draw(TransformPen(pen, (1, 0, 0, -1, x + pos.x_offset, asc - pos.y_offset)))
        x += pos.x_advance
    out = {}
    for k, P in paths.items():
        P.simplify(fix_winding=True)          # Vereinigung aller Konturen eines Wortes
        sp = SVGPathPen(gs); P.draw(sp); out[k] = [sp.getCommands()]
    paths = out
    h = asc - tt['hhea'].descent
    body = '\n'.join(f'<path id="w{k}" d="{" ".join(v)}" fill="#000"/>' for k, v in sorted(paths.items()))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x} {h}" width="{x/upem*10:.2f}mm" height="{h/upem*10:.2f}mm">\n{body}\n</svg>\n'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('text'); ap.add_argument('font'); ap.add_argument('out')
    ap.add_argument('--per-word', action='store_true')
    a = ap.parse_args()
    open(a.out, 'w', encoding='utf-8').write(text_to_svg(a.text, a.font, a.per_word))
    print('SVG geschrieben:', a.out)

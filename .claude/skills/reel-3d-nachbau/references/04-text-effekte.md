# Text-Effekte im Raum (das Besondere am Vorbild)

Blender kann **kein Arabisch setzen** (Buchstaben verbinden sich nicht, Richtung falsch). Deshalb immer:
`scripts/blender/arabic_svg.py` (HarfBuzz formt den Text, skia-pathops vereinigt überlappende Glyphen) →
SVG mit **einem Pfad pro Wort** (w0 = erstes gesprochenes Wort) → `import_arabic_3d()` in Blender.
Getestet: Ergebnis `frames/test-text3d.png`, `frames/test-wandschrift.png`. Schrift: Amiri Bold.

## 1. Wandkalligrafie mit Schreib-Effekt (S07)
- Text flach auf der Wand: `import_arabic_3d(svg, height=0.45, extrude=0.002, bevel=0, m=mat('Tinte', '#1F2A44'),
  loc=(x, wand_y - 0.02, 1.6))`.
- Jedes Wort mit `wipe_reveal(obj, f_start, f_ende)` von **rechts nach links** sichtbar machen; Startframe =
  Wortbeginn aus der Whisper-Messung, Dauer ≈ Wortdauer.
- Zweiter Satzteil in **Rot `#C21F35`**, leicht transparent (Alpha 0,85), wirkt „eingesickert“.
- Kamera fährt parallel zur Wand von rechts nach links mit (Sprechtempo), Schärfe auf dem gerade
  geschriebenen Wort (Fokus-Empty mitfahren lassen), Nachbarwörter weich.

## 2. 3D-Goldschrift auf der Treppe (S12)
- Pro Satzteil ein SVG, extrudiert 0,08–0,12, Bevel 0,008–0,01, Material `gold_text_mat()` (Gold `#C9962F`,
  leicht metallisch, schwache Emission `#FFC24D`) → durch Bloom cremegold leuchtend.
- Wörter erscheinen nacheinander mit `word_pop_in(obj, frame)` (von unten hochschieben + aufskalieren, 8 Frames).
- Wörter staffeln sich **in der Tiefe** über die Stufen (jede Zeile 0,6–1 m weiter hinten und tiefer), die
  Kamera fährt die Treppe hinab **durch** die Buchstaben (Kamera-Clipping 0,05 m), Geländer davor/dahinter.
- Schluss („أبد الدهر“): Material dunkel `#2E1A1C`, Buchstaben riesig nah; in den letzten 0,8 s
  Spot von rechts in Terrakotta `#C77452` anschalten.

## 3. Text im gerahmten Bild (S11)
Am einfachsten als **Video-Textur**: Landschaftsfoto + Text in HTML animieren und als MP4 rendern
(Playwright-Frames → ffmpeg), dann mit `add_picture(..., img='bild_text.mp4')` an die Wand.
- Schrift Amiri Bold, Gold `#F2C65B` mit Glühen (`text-shadow: 0 0 18px #FFB84A`), Schlüsselwörter Rot
  `#FF3B3B` mit rotem Glühen; Wörter blenden einzeln ein (0,3 s, leichte Unschärfe → scharf).
- Foto: warm-vintage getönt (Sepia 25 %, Kontrast leicht hoch, Vignette).

## 4. Wörter über dem Handy (S14)
Wie 3. aber im dunklen Raum: Wörter (Amiri Bold, weiß; Verbot „لا تؤخر“ in Rot `#E5384B`) poppen nacheinander
über dem Handy auf (Skalierung 0,6 → 1 mit Überschwinger, 0,25 s). Entweder als 2D-Overlay (Kamera steht fast
still) oder als flache 3D-Wörter mit `word_pop_in`.

## 5. Hologramm-Handy (S01b) und schwebendes Handy (S09)
- UI-Bild aus `templates/ui-texturen.html` (Masjid-As-Sunnah-Gebetszeiten statt „Daar us Sunnah“).
- Hologramm: Fläche mit der UI (Emission 1,5) + Rahmen als dünner `rbox` mit Emission Cyan `#7FE3FF`
  Stärke 6 → Bloom ergibt den hellblauen Schein; dazu ein halbtransparenter Lichtkegel (Kegel, Emission,
  Alpha 0,15) vom echten Handy zum Hologramm.
- S09: Handy groß, um ~25° gekippt, langsame Drehung, dunkler Hintergrund mit leichtem Violett.

## 6. Hook-Overlays (2D)
Rotes X, Warn-Chip, Neon-Titelkarte → alles in `templates/overlay.html` (siehe 02-overlay-design.md).

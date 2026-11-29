---
name: reel-3d-nachbau
description: 3D-Erklär-Reel (9:16) für @sunnahmoschee im Stil des Vorbilds „تؤخّر الصلاة؟“ nachbauen – gesichtslose 3D-Figuren, Räume, Schrift im Raum, Karaoke-Untertitel Arabisch + Deutsch, Originalton. Komplett per Code (Blender-Python headless + HTML-Overlay + ffmpeg).
---

# 3D-Reel-Nachbau (Vorbild „تؤخّر الصلاة؟“)

Ayman (Masjid As-Sunnah Ratingen, @sunnahmoschee) liefert den **Originalton** des Vorbilds (bzw. eines
ähnlichen Vortrags-Zusammenschnitts). Daraus entsteht ein **neues Video 1080×1920, 30 fps**: jeder Satz bekommt
eine eigene 3D-Einstellung, Untertitel **Arabisch (Karaoke) + Deutsch**, Logo der Masjid weiß. Keine Musik.

**Zuerst lesen:** `references/szenen-uebersicht.png` und `references/styleboard.png` (Bilder!), dann
`references/01-szenen-analyse.md`. Die Originalframes liegen in `references/frames/k_<sekunde>.jpg`.

## Werkzeug-Entscheidung: Blender per Code
- Die 3D-Szenen werden mit **Blender über Python** gebaut und gerendert – ohne Blender-Oberfläche:
  `pip install bpy` (Python 3.11/3.13, getestet mit bpy 5.3) **oder** installiertes Blender 4.2+ mit
  `blender -b -P szene.py`. EEVEE rendert auch headless.
- Warum nicht reines Three.js/Canvas: weiche Schatten, Ambient Occlusion, Bloom, Motion Blur, Schärfentiefe,
  Regenpartikel und extrudierte 3D-Schrift sind in Blender eingebaut und sehen dem Vorbild viel ähnlicher.
- Text-Overlays (Untertitel, Sprecher, Hook) sind **HTML/CSS → Playwright → transparente PNGs**, weil
  Browser arabische Schrift perfekt setzen und Karaoke dort einfach ist.

## Ablauf

1. **Einrichten**
   ```bash
   pip install bpy uharfbuzz fonttools skia-pathops playwright faster-whisper
   npm i @fontsource/amiri @fontsource/amiri-quran @fontsource/lora @fontsource/montserrat
   ```
   Amiri-TTF für die 3D-Schrift: github.com/aliftype/amiri/releases (Amiri-Bold.ttf).
   Arbeitsordner: `overlay.html`, `ui-texturen.html` aus `templates/`, `assets/logo-gestapelt-weiss.svg`,
   `node_modules/` daneben.
2. **Ton + Zeiten:** Audio aus Aymans Datei ziehen. `references/timeline-original.json` ist die gemessene
   Zeitachse (Segmente, Sprecher, Arabisch, deutsche Übersetzung). Mit faster-whisper (`large-v3-turbo`,
   `language="ar"`, `word_timestamps=True`) die **Wortzeiten** messen und als `words: [{w, t}]` in jedes
   Segment schreiben (Wörter = Wörter der `ar`-Zeile, nicht Whispers Schreibweise). Segmentgrenzen nur
   nachjustieren, wenn sie mehr als 0,15 s danebenliegen. Felder mit `"check": true` per Gehör bestätigen.
3. **Übersetzungen** in der Timeline mit Ayman abstimmen, bevor gerendert wird (Regeln unten).
4. **Szenen bauen:** Für jede Szene S01–S17 ein Skript `scenes/sXX_name.py` auf Basis von
   `scripts/blender/reel_lib.py` (Beispiel: `example_s03_wohnzimmer.py`). Länge = Zeitfenster aus
   `01-szenen-analyse.md`. Figuren, Räume, Licht, Kamera: `03-figuren-umgebung.md`. Schrift im Raum
   (Wandschrift, 3D-Gold, Text im Bild, Wörter über Handy, Hologramm): `04-text-effekte.md`.
   S18 (Sturmwiese) ist **kein 3D**: realistisches Stock-Video oder selbst erzeugt – vorher Ayman fragen,
   keine Higgsfield-Credits ausgeben.
5. **Vorschau zuerst:** jede Szene mit `preview=True` (50 %) als Einzelbild in der Mitte der Einstellung
   rendern, neben das passende `frames/k_*.jpg` legen und vergleichen (Proportionen, Farben, Licht,
   Kamerawinkel). Erst wenn es passt, die volle Sequenz rendern.
6. **Overlay rendern:** `python3 scripts/render_overlay.py timeline.json overlay_png --fps 30`
   (Probebilder: `--only 0.8,4.5,23.8,75`). Design-Maße: `02-overlay-design.md`.
7. **Zusammensetzen:** `05-compositing.md` (Szenen → Übergänge → Echo-Effekt → Farblook → Overlay → Ton).
8. **Prüfen** (Frames bei 0,5/4/10/18/40/47/63/80 s) und dann Ayman schicken.

## Inhaltliche Regeln (fest)
- Untertitel: **Arabisch + Deutsch**. Die englische dritte Zeile des Vorbilds entfällt.
- Deutsch sinngetreu und einfach; Hadith-/Gelehrtenaussagen **genau** übersetzen, nicht umdeuten.
- Nach „Allah“ ﷻ, nach dem Propheten ﷺ – **nie** im Quranvers oder seiner Übersetzung.
  Quran-Übersetzung: Bubenheim (107:4 „Wehe nun den Betenden,“ · 107:5 „denjenigen, die auf ihre Gebete nicht achten,“).
- Sprecher-Ehrung: verstorben `رحمه الله`, lebend `حفظه الله` (in der Timeline gesetzt).
- Lateinische Namen einfach schreiben (z. B. „Shaykh Salih al-Fawzan“, keine Sonderzeichen wie ṣ, ḥ, ā).
- **Figuren ohne Gesicht/Augen.** Keine Musik. Logo und Kalligrafie immer **weiß**.
- Nichts ins Video, was die Instagram-Oberfläche der Aufnahme zeigt (rechte Icons, „Folgen“-Leiste).

## Dateien
- `references/szenen-uebersicht.png` – alle Einstellungen mit Zeit und Beschreibung (Bild)
- `references/styleboard.png` – Farben, Schrift, Maße, Figur, Testrenders (Bild)
- `references/frames/` – 35 Originalframes `k_*.jpg`, Detailausschnitte `d_*.jpg`, Testrenders `test-*.png`
- `references/timeline-original.json` – Zeitachse + Arabisch + Deutsch
- `references/01…05-*.md` – Szenen, Overlay-Design, Figuren/Umgebung, Text-Effekte, Compositing
- `templates/overlay.html` – Overlay (Karaoke, Sprecher, Hook) · `templates/ui-texturen.html` – Handy-UI + Gebetszeit-Tafeln
- `scripts/render_overlay.py` – Overlay → PNG-Sequenz
- `scripts/blender/reel_lib.py` – Figuren, Posen, Räume, Uhr, Fenster, Regen, 3D-Arabisch, Kamera
- `scripts/blender/arabic_svg.py` – arabischer Text → SVG (für 3D-Schrift)
- `scripts/blender/example_s03_wohnzimmer.py` – Beispielszene
- `assets/logo-gestapelt-weiss.svg`

## Renderzeit
Mit Grafikkarte ca. 1–3 s pro Bild in 1080×1920 → das ganze Video (~2640 Bilder) etwa 1–2 Stunden.
Szenen einzeln rendern, damit eine Änderung nur ihre eigene Szene neu rendert.

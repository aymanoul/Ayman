# Figuren, Räume, Licht, Kamera

Alles ist in `scripts/blender/reel_lib.py` als Funktion vorhanden und headless getestet (Blender 5.3 / pip-bpy).
Testbilder: `frames/test-*.png`. Werte unten sind die Startwerte – immer gegen `frames/k_*.jpg` vergleichen.

## Figur „Mann“ (casual) – `make_character('casual')`
Spielzeughafte Proportionen, Gesamthöhe ~1,75 m, alles aus gerundeten Grundkörpern:
- **Kopf:** Kugel r 0,158, leicht hochoval, **ohne Gesicht** (keine Augen/Nase/Mund), Haut `#A86F4C`.
- **Mütze:** schwarz-navy `#14161D`, obere Kopfhälfte (~45 % des Kopfes), glatt, keine Krempe.
- **Rumpf:** abgerundeter Quader 0,42 × 0,25 × 0,60, **Hemd schieferblau `#34445E`**, matt.
- **Arme:** Oberarm-Ärmel (Kapsel r 0,07) bis zum Ellbogen mit Umschlag/Manschette → **hochgekrempelt**;
  Unterarm + Hand = eine hautfarbene Kapsel (r 0,058), **keine Finger** (Fäustling-Form).
- **Beine:** navy Hose `#1D2335`, gerade Kapseln; Schuhe fast schwarz, flach.
- Hängende Arme liegen eng am Körper, Schultern rund.

## Figur „Beter“ – `make_character('thobe')`
Weißer Thobe `#ECEAE4` bis zu den Knöcheln, lange Ärmel, **weiße Kufi** `#F4F2EC`, gleiche Kopfform/Haut.

## Posen (`pose(J, name, frame)`) und Bewegungen
`stand`, `sit`, `phone` (sitzend, Handy vor der Brust, Kopf gesenkt), `qiyam` (Hände auf der Brust),
`ruku`, `sujood`, `lie` (auf dem Rücken), `lie_side` (schlafend, eingerollt), `walk_cycle()` (ruhig, steif,
Arme pendeln gegenläufig). Konvention: Figur schaut nach −Y; negative X-Rotation = Glied nach vorne.
Für die Gebetsfolge Posen im Abstand von 10–14 Frames keyen; das **Geister-Echo** entsteht im Compositing
(siehe 05-compositing.md) – im Original bleiben vorherige Posen ~0,5 s halbtransparent stehen.

## Räume
| Raum | Bausteine | Farben / Details |
|---|---|---|
| Wohnzimmer (S01–S03) | `build_room`, `add_sofa`, `add_table`, `add_clock`, `add_picture`, `add_window` | Wände beige `#CDBB9C`, Fußleiste weiß, Holzdielen warm (`#A8784F`/`#8E623F`, 15 cm breit), Sofa navy `#2E3446`, Tisch dunkelrot-braun `#5A2E22`, TV schwarz mit Naturbild |
| Gebetsecke (S04, S15) | `add_window` (groß, 2,2×1,6), `add_prayer_mat` | Ausblick: Garten mit **weiß-rosa Blütenbaum**, grüne Wiese, Regen; Teppich navy `#22305A` mit Goldrand |
| Uhr (S05) | `add_clock(fast=True)` | Rand `#2B2B33`, Blatt `#EDEBE6`, schwarze Striche (60, jede 5. lang), roter Sekundenzeiger `#C8102E` |
| Flur (S08, S13) | `build_room(w=3, d=12)`, Handlauf (dünne Kapsel an der Wand), `add_clock`, `add_plaque` | lange Flucht, Deckenlicht, Tafeln navy `#1E2540`, aktuelle Tafel rot `#7E1C28` |
| Schlafzimmer (S10) | Bett = `rbox` (Matratze weiß, Decke navy, Kopfteil Holz), 2 Kissen (abgeflachte Kugeln) | Kamera schräg von oben |
| Treppenhaus (S12) | Stufen aus `rbox`, Geländer dunkelrotes Holz `#6B2A22` (Pfosten + Handlauf), Bilder an der Wand | heller, cremiger Raum; Deckenspots |
| Außen Nacht (S16) | Hauswand weinrot-dunkel `#3A2228`, Fenster = Fläche mit Emission `#FFD9A0`, Stärke 8 | Regen **vor** der Kamera (Emitter zwischen Kamera und Wand), Licht bei 65,7 s ausschalten (Emission keyen) |
| Dunkler Raum (S09, S14) | fast schwarz-violett `#1C1828`, Handy = flacher `rbox` + UI-Textur | UI aus `templates/ui-texturen.html` |
| Sturmwiese (S18) | **kein 3D** – realistisches Video (Stock oder selbst erzeugt) | dunkle Wolken, Wind im Gras, pinker Baum, Regen |

Bilder/Videos an Wänden (Regenstraße, Landschaft, TV, Fensterausblick) als Textur über `image_mat()` /
`add_picture()` – akzeptiert PNG, JPG **und MP4** (z. B. Landschaft mit animiertem Text).

## Licht
- Grundlicht: weiches Flächenlicht an der Decke (warm `1.0, 0.93, 0.84`) + Welt `#D8CFC0`.
- Hauptlicht: Sonne mit **weicher Kante** (Winkel 10–15°), warm, **von vorne auf die Figur** – der Rücken
  zur Kamera bleibt etwas im Schatten (so wirkt das Hemd dunkel-schieferblau wie im Original).
- Fenster: kühles Flächenlicht `0.85, 0.9, 1.0` von außen.
- Farbmanagement **Standard** (nicht AgX/Filmic – die waschen Hemdblau und Gold aus), Belichtung −0,15.
- Bloom über den Compositor (Glare „Fog Glow“) – in `setup_render()` schon eingebaut.

## Kamera-Rezepte
- Brennweite 26–35 mm für Räume, 50–85 mm für Nahaufnahmen (Uhr, Kopf), Blende 2,8–4 bei Nahaufnahmen.
- Jede Einstellung bewegt sich: `move(cam, [(f0, start), (f1, ende)])` mit Ease, dazu `handheld(cam)`.
- Typisch: Rückenansicht über die Schulter, Kamera 20–40 cm höher als der Kopf, Blick leicht nach unten.
- Render: 1080×1920, 30 fps, EEVEE, Motion Blur an (Shutter 0,5). Vorschau mit `preview=True` (50 %).

# Overlay: Schrift, Maße, Animation (1080 × 1920)

Alle Maße auf das fertige 1080×1920-Video umgerechnet (Bildschirmaufnahme 1206×2622, Video bedeckt dort
y 0–2366 ⇒ Faktor 1/1,2324, seitlich 50 px Rand). `templates/overlay.html` setzt das 1:1 um und wurde gegen
die Originalframes geprüft (siehe `frames/vergleich-overlay.jpg`).

## Ebenen (von hinten nach vorne)
1. 3D-Render
2. **Abdunklung unten:** linearer Verlauf von unten: schwarz 62 % → 42 % (28 %) → 12 % (60 %) → 0 (Höhe 900 px)
3. **Abdunklung oben links:** weiche Ellipse schwarz 42 % hinter Logo + Sprecher
4. Logo, Sprecher-Label, Untertitel-Block, Hook-Elemente

## Logo (oben links)
- Original: „سبيل السلف“ rot/weiß + „Sabil As-Salaf“. **Bei uns:** gestapeltes Masjid-As-Sunnah-Logo,
  **immer weiß** (`assets/logo-gestapelt-weiss.svg`), links 58 px, oben 220 px, Breite 178 px, kleiner Schatten.

## Sprecher-Label (oben links unter dem Logo)
- Position: links 62, oben 462. Goldener senkrechter Balken links, 3 px, `#D9B45A`, 16 px Abstand zum Text.
- Zeile 1: arabischer Name, **Amiri Bold 40 px**, weiß, Schatten. Dahinter klein `رحمه الله` (verstorben)
  bzw. `حفظه الله` (lebend), Amiri 17 px, Gold `#E8C35E`.
- Zeile 2–3: lateinischer Name, **Montserrat ExtraBold 14,5 px, Versalien, Laufweite 0,17 em**, `#EEE7D6`,
  max. 320 px breit (bricht auf 2 Zeilen um).
- Wechselt mit dem Sprecher: 0,35 s ein-, 0,3 s ausblenden (Unschärfe 5 px → 0). Während Quran: kein Label.

## Untertitel-Block (unten mittig, von unten aufgebaut)
Unterkante des Blocks bei y = 1628 (`bottom: 292px`), Breite 880, zentriert.

| Zeile | Schrift | Größe | Farbe | Hinweis |
|---|---|---|---|---|
| Arabisch | Amiri Bold | 52 px, Zeilenhöhe 1,5 | Karaoke (s. u.) | voll vokalisiert |
| Übersetzung (Original Spanisch → **bei uns Deutsch**) | **Lora Bold Italic** | 53 px, Zeilenhöhe 1,16 | weiß | Schatten 0 2 3 / 0 4 16 schwarz |
| Englisch (Original, 3. Zeile) | Lora Italic | 29 px | `rgba(238,233,222,.86)` | **bei uns weglassen** (Arabisch + Deutsch) |
| Quellen-Pill | Montserrat Bold 25,5 px | – | `#F4F1EA` auf `rgba(16,16,20,.60)` | Radius 7, links Goldbalken 4×34 px `#D9B45A`, 14 px Abstand, 20 px über der Pill |
| Quran-Quelle (statt Pill) | Montserrat ExtraBold 18 px, Laufweite 0,22 em, Versalien | – | Gold `#E8C35E` | z. B. `AL-MAUN · 107:4` |

**Karaoke (wichtigstes Detail):** Die arabische Zeile steht von Anfang an komplett da.
- noch nicht gesprochene Wörter: weiß **40 %** Deckkraft (grau wirkend)
- **aktuelles Wort: Gold `#E8C35E`** mit leichtem Goldschein
- bereits gesprochene Wörter: **voll weiß**
- Wortzeiten aus faster-whisper (`word_timestamps=True`) auf das Originalaudio; ohne Messung verteilt das
  Template die Wörter nach Buchstabenlänge über die Segmentdauer.
- Quranverse: **kein Karaoke**, Schrift Amiri Quran 54 px, cremeweiß `#F6F1E4`.

**Segmentwechsel:** neuer Block blendet in 0,25 s ein (8 px von unten, Unschärfe 6 px → 0), alter in 0,2 s aus.
Bei `hideAr: true` (Text steht in der Szene) fällt die arabische Zeile weg, der Block rutscht nach unten.

## Hook (0–2,27 s)
- **Warn-Chip** oben mittig (y 232): Rahmen 2 px `#E0303F`, Radius 11, Grund `rgba(44,16,22,.88)`;
  gelbes ⚠ `#F7C948`, „ACHTUNG!“ Montserrat Black 24 px weiß, darunter „DAS GEBET AUFSCHIEBEN“ Montserrat
  ExtraBold 18 px `#FF8C8C`, Laufweite 0,11 em; rechts „احذر“ Amiri Bold 34 px.
- **Neon-Titelkarte** unten (y 1318, 680 breit): Rahmen 3 px `#FF2E45`, Radius 26, Grund `rgba(118,14,28,.58)` +
  3 px Hintergrund-Unschärfe, Glühen außen (14 px + 42 px rot) und innen.
  „تؤخّر الصلاة؟“ Amiri Bold 100 px mit rotem Glühen · „تأخير الصلاة عن وقتها“ Amiri Bold 42 px ·
  „SCHIEBST DU DAS GEBET AUF?“ Montserrat Black 30 px, Laufweite 0,1 em, `#FFE4E4`.
- **Rotes X** über der Figur: zwei Balken 640×68 px, ±45°, `rgba(255,30,60,.74)`, starkes rotes/pinkes Glühen,
  2,5 px weich, Mischmodus „Screen“; springt mit 18 % Überschwinger auf (0,25 s) und pulsiert leicht.
- Alles blendet bei 2,0–2,27 s mit Unschärfe aus; der erste Untertitel kommt bei 2,27 s.

## Farben (Kurzliste)
Gold `#E8C35E` · Gold Balken `#D9B45A` · Neonrot `#FF2E45` · Rahmenrot `#E0303F` · Warngelb `#F7C948` ·
Text weiß `#FFFFFF` · gedimmt `rgba(255,255,255,.40)` · Quran-Creme `#F6F1E4` · Pill `rgba(16,16,20,.60)`

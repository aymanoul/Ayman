---
name: sunnahmoschee-design
description: Design-System von Masjid As-Sunnah Ratingen (@sunnahmoschee) – Farben, Schriften, Logos, Bausteine und fertige Skripte, um aus einem Foto oder Text Storys, Posts, Slides und Druck-Grafiken im einheitlichen Navy-Gold-Stil zu bauen.
---

# Design-System @sunnahmoschee (Masjid As-Sunnah Ratingen)

Für alles, was Ayman für die Moschee gestaltet: Instagram-/TikTok-Storys (1080×1920), Posts/Slides (1080×1350),
Roll-ups und Druck. Ayman schreibt Deutsch und arbeitet am iPad – Ergebnisse immer fertig zum Posten liefern.

**Zuerst die Beispielbilder in `references/` ansehen** – das ist der Maßstab für jedes neue Design.

## 1. Einrichten (einmal pro Arbeitsordner)
```bash
npm i @fontsource/montserrat @fontsource/bebas-neue @fontsource/amiri @fontsource/mirza \
      @fontsource/noto-naskh-arabic @fortawesome/fontawesome-free
pip install playwright pillow numpy && playwright install chromium
```
`node_modules/` muss neben `assets/` und den HTML-Dateien liegen (oder per Symlink).

## 2. Schnellweg: Foto → Story
```bash
# Foto-Story mit Kennzeichnung (z. B. Neubau-Bilder)
python3 scripts/foto_story.py foto.jpg story-eingang.jpg --label "EINGANG" --icon door
# Spenden-Story: Foto + Unschärfe-Verlauf unten + Spendenkarte
python3 scripts/foto_story.py foto.jpg story-spenden.jpg --spende --blur-ab 1270 --karte-y 1695
```
Icons: `door, tree, parking, mosque, school, users, building, solar, star, book, calendar, location` (oder FA-Code `&#x…;`).
`--balken` ändert den goldenen Balken (Standard „PROJEKT MOSCHEE NEUBAU“).
`--blur-ab` = Story-Pixel, ab dem die Unschärfe beginnt → immer knapp **unter** das Hauptmotiv
(z. B. unter Eingangstreppe/Pflanzen) und knapp **über** die Karte legen. Ergebnis immer ansehen und nachjustieren.

## 3. Design-Tokens
| Token | Wert |
|---|---|
| Navy | `#212242` (Flächen-Verlauf `#25274f → #212242 → #191a36`) |
| Tief-Navy | `#0F1024` / Overlay `rgba(16,17,40,.5)` |
| Gold | `#CA9E4E`, dunkel `#B88A38`, hell `#E2C27F` |
| Gold-Verlauf (Balken/Karten) | `linear-gradient(180deg,#D2A95A,#CA9E4E 55%,#BE9344)` |
| Gold-Text-Verlauf (Arabisch) | `linear-gradient(180deg,#F4E2B4,#D9B26A 50%,#B08640)` per background-clip:text |
| Papier | `#F4F2ED` + `assets/paper_bg.jpg` (Papierstruktur) |
| Creme | `#F3E9D2` |

## 4. Schriften
- **Titel (Slides/Roll-up):** Bebas Neue, `transform: skewX(-10deg)`, Navy oder Gold, Versalien.
- **Text/Labels:** Montserrat (Text 500/600, Labels 700/800 in Versalien mit Sperrung .15–.3em).
- **Story-Titel (Hadith-Storys):** Montserrat 900, 2. Zeile gold.
- **Arabisch:** Mirza 600 („Schrift Nr. 9“) mit Gold-Text-Verlauf; für Fließtext/arabische Layouts **Noto Naskh Arabic („Nr. 11“)**; Ehrenformeln (ﷺ, رضي الله عنه) in Amiri.
- **Icons:** Font Awesome 6 (Solid für Symbole, Brands für Instagram `f16d`, TikTok `e07b`, YouTube `f167`, WhatsApp `f232`, PayPal `f1ed`).

## 5. Logos (`assets/`)
- `logo-horizontal-navy.svg` / `-weiss.svg` – Standard oben links (Höhe ~102–118 px).
- `logo-gestapelt-navy.svg` / `-weiss.svg` – für Reels/zentrierte Layouts.
- `kalligrafie-weiss/navy/gold.svg` – großes Wasserzeichen (3–13 % Deckkraft, angeschnitten).
- **Auf Fotos/dunklem Grund: Logo und Kalligrafie immer WEISS.** Auf Papier: Navy.
- Social-Block rechts oben: drei Icon-Kästchen 46×46 (Radius 10) + „@sunnahmoschee“ (Montserrat 700, 26 px).

## 6. Bausteine
- **Goldener Schrägbalken** (Kategorie): Gold-Verlauf, rechts schräg abgeschnitten `clip-path:polygon(0 0,100% 0,calc(100% - 22px) 100%,0 100%)`, Bebas 38–46 px weiß, läuft bis zum linken Rand.
- **Navy-Balken** (Unterzeile): wie oben in Navy, 2. Zeile hellgold.
- **Label-Pille:** Navy, 3 px Goldrand, Radius 50, Montserrat 800, Gold-Icon links.
- **Bildrahmen (Video-Stil):** Gold-Verlauf-Rahmen 10 px, Radius 34/28, Glow `0 0 80px rgba(80,105,230,.4)` + Schatten, Label-Pille halb über der Oberkante. Bilder **immer komplett** zeigen (nicht zuschneiden, wenn Ayman „voller Umfang“ sagt).
- **Navy-Fläche mit Goldstreifen:** diagonal (`clip-path` Höhe 92–110 px), 9 px Goldstreifen an der Schräge, Kalligrafie-Wasserzeichen weiß 6 %.
- **Spendenkarte:** weiß, Radius 32, Goldkopf („JETZT SPENDEN“ Bebas), Hadith-Zeile creme, links Bankdaten, rechts PayPal-QR (`assets/qr_pp.svg`, Vektor).
- **Story-Karten (Hadith/Gelehrte):** siehe `templates/story-template.html` (Klassen `.card .lab .big .qm .ij .grid .cta .foot`).

## 7. Feste Daten (nicht ändern)
- Verein: **Marokkanischer Kulturverein Ratingen e.V.**
- IBAN: **DE35 3345 0000 0042 3034 95** · Verwendungszweck: **„Neubau“**
- PayPal-QR: `assets/qr_pp.svg` (verifiziert; nie neu „erfinden“)
- Adresse: Am Westbahnhof 31, 40878 Ratingen · www.masjid-sunnah.de · WhatsApp +49 163 6831832 · mkverein@hotmail.com
- Hadith für Spenden: „Wer für Allah ﷻ eine Moschee baut, dem baut Allah ﷻ ein Haus im Paradies.“ (Sahih Muslim 533)

## 8. Layout-Regeln
- Story 1080×1920: Inhalte zwischen y ≈ 190 und 1800 (oben Instagram-Profilzeile, unten Antwortfeld frei lassen).
- Export immer `device_scale_factor=2` → 2160×3840 JPG Qualität 93 (Posts 2160×2700).
- Alles einheitlich, keine großen Lücken; Titel auf jeder Seite einer Serie gleich hoch und gleich groß.
- Arabische Layouts **gespiegelt** (Logo/Titel/Balken rechts, Schräge spiegelverkehrt); Bankdaten/Adresse bleiben Deutsch.
- Druck (Roll-up 85×200 cm): Datenformat 856×2106 mm (3 mm Beschnitt, unten 100 mm Kassette ohne Inhalt), Fotos hochskalieren (EDSR ×2), PDF via Chromium `page.pdf`.

## 9. Inhaltliche Regeln
- Deutsch einfach und natürlich; Hadithe wörtlich übersetzen und im Original prüfen, Quelle mit Nummer.
- ﷻ nach Allah, ﷺ nach dem Propheten – **nie** im Quranvers oder seiner Übersetzung. رضي الله عنه nach Gefährten, رحمه الله nach verstorbenen, حفظه الله nach lebenden Gelehrten. Schreibweise „Aisha“.
- Keine KI-typischen Ornamente (Linie mit Raute), keine Emojis in Grafiken.
- Menschen/Figuren: keine Augen sichtbar; Gelehrten-Fotos nur auf Wunsch, Gesicht stark verschwommen.
- Keine Higgsfield-Credits oder kostenpflichtigen Dienste ohne ausdrückliche Erlaubnis.

## 10. Dateien
- `scripts/foto_story.py` – Foto → Story (Label- und Spenden-Modus)
- `templates/story-template.html` – Hadith-/Gelehrten-/Info-Storys (Navy-Hintergrund)
- `assets/` – Logos, Kalligrafie, Papierstruktur, PayPal-QR
- `references/` – abgenommene Beispiele (Foto-Story, Spenden-Story, Hadith-Story, Slideshow)

Du baust für mich (Ayman, Masjid As-Sunnah Ratingen, Instagram @sunnahmoschee) ein 3D-Reel nach einem Vorbild nach.
Ich bin kein Techniker: erkläre alles einfach und auf Deutsch. Du arbeitest auf meinem MacBook im Ordner „Reel“.

## Was schon erledigt ist (in der Cloud-Sitzung vorbereitet)
Alles liegt im GitHub-Repository **aymanoul/Ayman**, Branch **claude/exciting-planck-xjdkte**:
- `.claude/skills/reel-3d-nachbau/` – mein Skill (SKILL.md, references/, scripts/, templates/, assets/)
- `reel-nachbau/timeline.json` – fertige Zeitachse mit Wortzeiten (faster-whisper) und Korrekturen
- `reel-nachbau/audio_original.m4a` – Ton 0,00–88,10 s, am Ende 0,3 s ausgeblendet, sonst unverändert
- `reel-nachbau/fonts/Amiri-Bold.ttf`, `AmiriQuran.ttf`, `overlay.html`, `ui-texturen.html`, `assets/`
- `reel-nachbau/PRUEFPUNKT1_tabelle.md` – Tabelle Zeit | Sprecher | Arabisch | Deutsch

Schritt 1: Hol dir diese Dateien. Versuche `git clone -b claude/exciting-planck-xjdkte https://github.com/aymanoul/Ayman.git`
in diesen Ordner. Wenn das nicht klappt (privates Repo), sag mir Bescheid – dann lege ich die Dateien selbst hinein.
Die Sturmwiese für S18 (`clip_18s.mov`, 18 s, ohne Ton) und die Bildschirmaufnahme lege ich selbst in den Ordner.

## Wichtige Korrekturen gegenüber der Vorlage (schon in timeline.json)
- Satz 7: „لَمَاتَ عَلَى غَيْرِ الْمِلَّةِ“ (nicht „مات على غير ملة الإسلام“)
- Satz 16: „وَقَدْ ذَهَبَ بَعْضُهُمْ إِلَى تَكْفِيرِهِ“ (nicht „وقيل: إنه كفر“)
- Satz 17: „مَنْ تَعَمَّدَ إِخْرَاجَ صَلَاةٍ مَا عَنْ وَقْتِهَا“
- Grenze Satz 8/9 bei 21,88 s
- Gebetszeiten Ratingen: 22.02.2027 – Fajr 06:13, Dhuhr 12:47, Asr 15:28, Maghrib 18:04, Isha 19:20 (aus meinem Gebetsplan 2027)

## Weiter ab hier
Lies zuerst `.claude/skills/reel-3d-nachbau/SKILL.md` und alle references (auch die Bilder szenen-uebersicht.png,
styleboard.png, frames/k_*.jpg). Prüfpunkt 1 ist erledigt (außer ich korrigiere noch etwas). Mach weiter mit:
- Blender: /Applications/Blender.app/Contents/MacOS/Blender (sonst `pip install bpy`). Testrender
  `scripts/blender/example_s03_wohnzimmer.py --still 30`, prüfe dass EEVEE die Grafikkarte nutzt (Metal),
  miss die Zeit pro Bild in 1080×1920 und sag mir die Gesamtrenderzeit (~2640 Bilder).
- **Schritt 2 – Stil-Test:** S01 (Hook), S07 (Wandschrift, zweiter Teil rot), S12 (Treppenhaus 3D-Goldschrift,
  Ende „أبد الدهر“ dunkel). Je ein Standbild in voller Auflösung mit Overlay, links Original, rechts unseres.
  Selbst vergleichen und nachbessern. **PRÜFPUNKT 2:** mir die 3 Vergleichsbilder schicken.
- **Schritt 3 – alle Szenen** S01–S18 nach references/01-szenen-analyse.md, je ein Skript scenes/sXX_name.py,
  Renders in render/sXX/. Erst Vorschau (50 %, Mitte), mit Original vergleichen, dann Sequenz.
  S18: clip_18s.mov (auf 1080×1920, langsamer Push-in, dunkel-kühler Look).
  **PRÜFPUNKT 3:** Vorschau-Video des ganzen Reels (540×960, mit Overlay und Ton).
- **Schritt 4 – finale Fassung** reel_final.mp4 (1080×1920, 30 fps, H.264 crf 18, AAC 192k, +faststart),
  Prüfung der Frames bei 0,5/4/10/18/40/47/63/80 s, dazu Instagram-Beschreibung (Hook, 2–3 Sätze, Kernaussage,
  „Speichern und teilen“, genau 5 deutsche Hashtags).

## Feste Regeln
- Figuren OHNE Gesicht (keine Augen, Nase, Mund). Keine Musik. Logo und Kalligrafie immer weiß.
- Untertitel nur Arabisch (Karaoke: gesprochen weiß, aktuelles Wort gold, kommende gedimmt) und Deutsch.
- ﷻ nach Allah, ﷺ nach dem Propheten, NIE in Quranversen/Übersetzung. Quran: Bubenheim.
- Übersetzungen genau nach Wortlaut. Lateinische Namen ohne Sonderzeichen.
- Nichts von der Instagram-Oberfläche übernehmen. Keine kostenpflichtigen Dienste, keine Higgsfield-Credits.
- Vor Renders über 10 Minuten: geschätzte Zeit nennen; Mac mit `caffeinate` wach halten.

---
name: neubau-higgsfield-bilder
description: Fotorealistische Standbilder vom Moschee-Neubau (Masjid As-Sunnah Ratingen) – erst Blender-Bild aus unserem Modell, nach Aymans Go mit Higgsfield (Nano Banana 2.1, 4K) echt machen, mit echten Fotos als Material-Vorlage. Für Hochformat 9:16 (Eingang, Parkplatz, Hof, Keller …), Querformat und Serien (z. B. Bau-Roadmap). Verwenden, wenn Ayman „ein Bild vom …“, „im selben Stil“, „9:16“, „mit Higgsfield echt machen“ sagt.
---

# Neubau-Bilder: Blender → Higgsfield (so wie immer)

Projekt: `neubau-video/` (Branch `claude/exciting-planck-xjdkte`). Vorher `neubau-video/CLAUDE.md` lesen (feste Regeln).
Ayman schreibt Deutsch, ist kein Techniker: kurz und einfach antworten.

## Ablauf (immer in dieser Reihenfolge)
1. **Blender-Bild** (kostenlos) – Testbilder klein (540×960 bzw. 720×480, 12–16 Samples), selbst ansehen, verbessern.
   Dann das beste als `out/higgsfield/<ordner>/<nr>_<name>_blender.jpg` (auf 1080×1920 hochskaliert genügt, Ayman:
   „die müssen nicht hochgerendert werden“). Ayman schicken, kurz beschreiben. **Nichts bei Higgsfield.**
2. **Ayman prüft** → Änderungen nur in Blender.
3. **Upload-Übersicht + Prompt zeigen** (Ayman: „zeige mir vorher welche Bilder du hochladen willst“, „bitte den Prompt
   detailliert“): `UEBERSICHT_upload.jpg` (nummerierte Kacheln mit Beschriftung, PIL) + `PROMPTS_ZUR_FREIGABE.md`
   (Tabelle „welches Bild bekommt welche Vorlagen“, Prompt-Text, **Kosten** und Guthaben vorher/nachher).
4. **Erst nach „los“/„Go“/„top“/„absenden“:** hochladen (media_upload mit files[] → `curl -X PUT --data-binary` →
   media_confirm), dann `generate_image_batch`. Antwort von media_upload ist groß → mit `jq` aus der gespeicherten Datei lesen.
5. **Prüfen** (heranzoomen!): Perspektive wie Blender? Kennzeichen leer? Logos/Schriftzüge der Autos korrekt? Keine
   Menschen/Schrift? Teppich sauber? Anzahl Gläser/Autos/Wohnwagen? Fehler ehrlich nennen und Neuversuch mit Kosten anbieten
   (nicht selbst starten).
6. **Speichern:** PNG + JPG (`*_echt_4k`), PNGs per `.gitignore` nicht einchecken, JPGs committen und pushen;
   Job-IDs in `docs/higgsfield_prompts.md`. Bilder per SendUserFile schicken. ZIP auf Wunsch (`zip -j`, *.zip ignorieren).

## Blender-Befehle (aus `neubau-video/`)
`PY=../iqama-video/.venv-blender/bin/python`
- Außen/Hof/Parkplatz: `$PY blender/hero_916.py -- "(x,y,z)" "(zx,zy,zz)" BRENNWEITE out.png B H SAMPLES [SONNE_GRAD PROPS HOF_OFFEN]`
  - `SONNE_GRAD` (z. B. 6) = tiefe Abendsonne; dazu `HERO_ABENDHIMMEL=1` (warmer Himmel mit rosa Schleierwolken),
    `HERO_SONNE_AZ=-0.9,-0.45`, `HERO_SONNE_E=5.5`, `HERO_HIMMEL_E=1.5`.
  - `PROPS=1`: Atay-Kanne, EIN Glas, Gebäckteller auf dem Lounge-Couchtisch im Hof.
  - `HERO_FRAME=<Bild>`: Bauphase aus der Animation (Aushub 171, Keller 233, EG 352, OG 429, Dach/PV 508, fertig 2019).
  - `HERO_OHNE=Präfix1,Präfix2`: Objekte ausblenden (z. B. `Innen2_Pflanze,Innen2_Topf,Innen_Ringleuchte`).
  - `HERO_ERDE=1`: Baugrube als braune Erde.
- Keller/Festsaal: `$PY blender/festsaal_bild.py -- "(x,y,z)" "(zx,zy,zz)" BRENNWEITE out.png B H SAMPLES [BELICHTUNG]`
  (Hochformat: Belichtung 0, sonst überstrahlt).

## Bewährte Kameras
| Bild | Position → Ziel | mm |
|---|---|---|
| Eingang von unten, Abend (9:16) | (19.6,-6.2,0.35) → (18.3,0,5.4) | 15 |
| Parkplatz, 4 Autos, links Eingang (9:16) | (29.5,-4.5,1.6) → (22.3,2.4,2.6) | 17 |
| Hof, Ecke sitzend, Atay (9:16) | (7.67,26.85,1.1) → (7.67,12.3,0.9), PROPS=1 | 22 |
| Keller sitzend am runden Tisch mit Atay (9:16) | (6.5,7.0,-1.9) → (11.5,22,-2.75), Belichtung 0 | 18 |
| Keller sitzend (16:9) | (6.2,6.4,-2.0) → (12,22,-2.3), Belichtung 2 | 20 |
| Parkplatz Augenhöhe (16:9) | (31.5,-5.8,1.7) → (22,5,3.3) | 18 |
| Drohne schräg (Roadmap 3:2) | (30,-16,48) → (15,11,0) | 26 |
Grenzen: Gasse y −6,5 … 0 (Kamera nicht tiefer als y −6,5), Hof x 3,8–19,8 / y 12,3–29, Glaswand Moschee y = 12,3.

## Higgsfield
- Modell `nano_banana_2_1`, `resolution: "4k"`, `thinking_level: "high"`, `use_unlim: false`, Rolle `image_references`
  (max. 14). 4K = **3 Credits** pro Bild. Seitenverhältnis `9:16`, `3:2` oder `16:9`.
- Vorher `balance` prüfen und Kosten nennen. Max. 8 Jobs gleichzeitig. NSFW-Fehlalarm → Credits kommen zurück, kürzerer Prompt.
- **Reihenfolge der Vorlagen = „image 1, 2 …“ im Prompt.** Image 1 ist immer das Blender-Bild.

### Vorlagen-Bibliothek (`neubau-video/`)
- Autos (Logos bleiben, Kennzeichen leer): `assets/autos/auto_weiss_audi_a3.png`, `auto_schwarz_suv_vw_t_roc.png`,
  `auto_grau_mercedes_a_klasse.png`, `auto_schwarz_sport_vw_golf_r.png`. Reihenfolge von der Gasse aus: Audi, T-Roc, Mercedes, Golf R.
- Wohnwagen: `assets/autos/wohnwagen_vorlage.png` (ohne Schrift). Ayman: „immer mitgeben“, wenn Wohnwagen zu sehen sind.
- Teppich echt: `out/higgsfield/roadmap/ref_teppich_echt.jpg` (Ausschnitt OHNE Personen aus `assets/moschee_teppich_vorlage_ayman.png`).
- Atay-Set / Gebäck: `out/higgsfield/hochformat_916/ref_atay_set.jpg`, `ref_gebaeck.jpg`.
- Frühere echte Bilder (Look/Material): `out/higgsfield/alle_einzeln/` (z. B. 05_front, 07_hof, 13_4s_grundstueck_tief,
  14_8s_keller_rohbau, 19_24s_eingang, 20_27s_eingang_nah, 23_32-5s_keller_saal_neu, 26_44s_hof_von_oben, 28_52s_hof_glaswand),
  `parkplatz_hero/echt_4k.jpg`, `hero2/keller_echt_4k.jpg`, `hochformat_916/*_echt_4k.jpg`, `roadmap/*_echt_4k.jpg`.
- **Nicht verwenden:** `22_32-5s_keller_FALSCH_aussortiert.jpg`, `k10_falsch`, `31_65s_parkplatz_autos.jpg` (Autos anders),
  Bilder mit Menschen.

### Prompt-Bausteine (Englisch, immer ausführlich)
> Goal: an unedited photograph taken with a real full-frame camera – it must look 100 % like a real photo of a real place,
> not a 3D render: no flat colours, no smooth plastic surfaces, no CG look.
> Image 1 is ONLY the blueprint for composition: keep exactly its framing, camera position, height, angle and the shape,
> position, size and number of every element (list them!). Do not add or remove objects.
> Images 2–n (real photos of this place) are the master for materials and look: [Materialien konkret aufzählen]. Replace EVERY
> surface with real material and real detail (required).
> Light: [konkret, für eine Serie in allen Bildern identisch].
> Brand-new and well-kept, with the natural irregularity of real materials – no dirt, damage or stains.
> Forbidden: people, faces, hands, animals; any writing, letters, numbers, signs or logos (except the original logos on the
> cars); domes, minarets, flags; no new objects.
- Teppich: „plain red prayer carpet, deep red velvet pile with straight light beige row stripes – perfectly clean, no ornaments“.
- Autos: „exactly four … each with its original logo and model lettering, licence plates completely blank“.
- Atay: „ONE silver Moroccan teapot … exactly ONE tea glass … only one glass“ (Anzahl immer ausdrücklich).
- Bei Serien mit gleicher Kamera (Roadmap): ein fertiges echtes Bild derselben Serie als Vorlage für Kamera und Licht mitgeben,
  sonst weicht die Perspektive ab (Roadmap Aushub kam senkrecht von oben).

## Feste Regeln (Ayman)
- Higgsfield NUR nach ausdrücklichem Go; Kosten vor jedem Job nennen; keine anderen kostenpflichtigen Dienste.
- Videos nie ohne ausdrücklichen Befehl rendern (Standbilder ja).
- Keine Menschen, keine Gesichter/Augen, keine Musik; nie Text/Logo/QR per Higgsfield (Schrift setzen wir selbst, z. B. HTML).
- Grafiken/Zusammenstellungen im Design-System @sunnahmoschee (Navy #212242, Gold #CA9E4E, Bebas Neue schräg, Montserrat,
  Logo weiß auf dunkel) – Vorlage Roadmap: `out/higgsfield/roadmap/zusammensetzen/`.
- Nur auf Branch `claude/exciting-planck-xjdkte` pushen; keine Modell-ID in Commits/Dateien; Fahrschul-Dateien nicht anfassen.
- Roadmap neu setzen: `assets/` aus `.claude/skills/sunnahmoschee-design/assets` und `npm i @fontsource/montserrat
  @fontsource/bebas-neue @fortawesome/fontawesome-free` neben `roadmap.html` legen, Bilder nach `bilder/<name>_echt.jpg`,
  dann `node render.js _echt.jpg ausgabe.jpg` (Playwright, 2×).

# Zusammensetzen mit ffmpeg

Reihenfolge: 3D-Szenen (PNG-Sequenzen) → je Szene MP4 → Übergänge → Overlay-Sequenz darüber → Originalton.

## 1. Szenen kodieren
```bash
ffmpeg -framerate 30 -i render/s03_%04d.png -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p clips/s03.mp4
```
Jede Szene exakt so lang wie in `timeline-original.json` (Start/Ende des Satzes bzw. der Einstellung).

## 2. Übergänge
- **Harter Schnitt:** concat demuxer, `-c copy`.
- **Whip-Pan** (S12→S13, S14→S15, S15→S16): `xfade=transition=hblur:duration=0.35:offset=<t>` – noch besser:
  in Blender die Kamera in den letzten 6 Frames schnell seitlich drehen (Motion Blur macht den Wisch).
- **Weiche Blende mit Unschärfe** (S01→S02, S07→S08): `xfade=transition=fade:duration=0.3`, davor
  `gblur=sigma=12` auf den letzten 0,2 s.

## 3. Geister-Echo beim Beten (S04)
```bash
ffmpeg -i clips/s04.mp4 -filter_complex \
 "[0]split=3[a][b][c];[b]setpts=PTS+0.35/TB,format=rgba,colorchannelmixer=aa=0.38[g1];\
  [c]setpts=PTS+0.7/TB,format=rgba,colorchannelmixer=aa=0.22[g2];[a][g1]overlay[t];[t][g2]overlay,format=yuv420p" \
 -c:v libx264 -crf 16 clips/s04_echo.mp4
```

## 4. Farblook (auf das fertige 3D-Video, vor dem Overlay)
`eq=contrast=1.04:saturation=0.92:gamma=0.98, vignette=PI/5, noise=alls=4:allf=t` → warm-gedämpft,
leichte Vignette, feines Korn wie im Original.

## 5. Overlay + Ton
```bash
python3 scripts/render_overlay.py timeline.json overlay_png --fps 30
ffmpeg -i video_3d.mp4 -framerate 30 -i overlay_png/%05d.png -i original_audio.m4a \
 -filter_complex "[0][1]overlay=0:0:format=auto,format=yuv420p[v]" -map "[v]" -map 2:a \
 -c:v libx264 -crf 18 -preset veryfast -c:a aac -b:a 192k -shortest -movflags +faststart reel_final.mp4
```
Audio aus Aymans Datei: `ffmpeg -i quelle.mp4 -vn -c:a aac -b:a 192k original_audio.m4a`.
Keine Musik hinzufügen.

## 6. Prüfen (Pflicht vor dem Senden)
Frames bei 0,5 / 4 / 10 / 18 / 40 / 47 / 63 / 80 s ziehen und neben `frames/k_*.jpg` legen:
Untertitel lesbar, Karaoke-Wort stimmt mit der Stimme, keine Gesichter/Augen, Logo weiß, Schnitt auf Satzgrenze.

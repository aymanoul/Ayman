# Timeline aus der Vorlage + Korrekturen + gemessene Wortzeiten -> timeline.json
import json, re, difflib
tl = json.load(open('../.claude/skills/reel-3d-nachbau/references/timeline-original.json', encoding='utf-8'))
ww = [w for w in json.load(open('whisper_words.json', encoding='utf-8')) if w['s'] < 86.2]
KORR = {
  7:  {'ar': 'لَمَاتَ عَلَى غَيْرِ الْمِلَّةِ', 'de': 'dann stirbt er nicht auf der Religion.',
       'notiz': 'Bild + Ton: „لمات على غير الملة“ (Vorlage hatte „مات على غير ملة الإسلام“)'},
  6:  {'de': 'Wenn er in diesem Zustand stirbt, bevor er gebetet hat,'},
  15: {'notiz': 'Bild zeigt „الشبيهة بأهل النفاق“, Ton klingt wie „من مشابهة أهل النفاق“ – bitte abhören'},
  16: {'ar': 'وَقَدْ ذَهَبَ بَعْضُهُمْ إِلَى تَكْفِيرِهِ', 'de': 'und manche Gelehrte haben ihn sogar für ungläubig erklärt.',
       'notiz': 'Bild: „وقد ذهب …“, Ton: „وقد ذهب بعضهم إلى تكفيره“ – Vorlage hatte „وقيل: إنه كفر“; bitte abhören'},
  17: {'ar': 'مَنْ تَعَمَّدَ إِخْرَاجَ صَلَاةٍ مَا عَنْ وَقْتِهَا', 'notiz': 'Bild zeigt „صلاة ما عن وقتها“'},
}
def norm(s):
    s = re.sub(r'[ً-ْٰـ]', '', s)
    s = re.sub('[إأآٱ]', 'ا', s).replace('ة', 'ه').replace('ى', 'ي')
    return re.sub(r'[^ء-ي]', '', s)
GRENZEN = {8: ('end', 21.88), 9: ('start', 21.88)}   # Ton: „إذا“ beginnt bei 21,88 s (Vorlage 22,45)
for seg in tl['segments']:
    if seg['id'] in GRENZEN: seg[GRENZEN[seg['id']][0]] = GRENZEN[seg['id']][1]
    seg.update({k: v for k, v in KORR.get(seg['id'], {}).items()})
    arw = [w for w in seg['ar'].replace(':', '').replace('،', '').split() if norm(w)]
    cand = [w for w in ww if seg['start'] - 0.2 <= w['s'] < seg['end'] - 0.05]
    a = [norm(w) for w in arw]; b = [norm(w['w']) for w in cand]
    t = [None] * len(arw)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ('equal', 'replace'):
            for k in range(i2 - i1):
                j = j1 + min(k * max(1, j2 - j1) // max(1, i2 - i1), j2 - j1 - 1) if j2 > j1 else None
                if j is not None: t[i1 + k] = cand[j]['s']
    # Lücken linear füllen, monoton halten, in Segment klemmen
    known = [(i, x) for i, x in enumerate(t) if x is not None]
    if not known: known = [(0, seg['start'])]
    for i in range(len(t)):
        if t[i] is None:
            prev = max([k for k in known if k[0] < i], default=(-1, seg['start']), key=lambda k: k[0])
            nxt = min([k for k in known if k[0] > i], default=(len(t), seg['end']), key=lambda k: k[0])
            t[i] = prev[1] + (nxt[1] - prev[1]) * (i - prev[0]) / (nxt[0] - prev[0])
    for i in range(len(t)):
        t[i] = min(max(t[i], seg['start']), seg['end'] - 0.1)
        if i and t[i] < t[i - 1] + 0.06: t[i] = t[i - 1] + 0.06
    seg['words'] = [{'w': w, 't': round(x, 2)} for w, x in zip(arw, t)]
    # erste Wortzeit vs. Segmentstart prüfen (nur >0,15 s korrigieren)
    if not seg.get('quran') and cand and abs(cand[0]['s'] - seg['start']) > 0.15:
        seg['_hinweis_start'] = round(cand[0]['s'], 2)
tl['_info'] = 'Arbeitsfassung: Vorlage + Korrekturen (siehe notiz) + Wortzeiten faster-whisper large-v3-turbo.'
json.dump(tl, open('timeline.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for s in tl['segments']:
    print(s['id'], s['start'], s['end'], ' '.join(f"{w['w']}@{w['t']}" for w in s['words']), s.get('_hinweis_start',''))

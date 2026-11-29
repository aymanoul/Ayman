# Wortzeiten mit faster-whisper messen (large-v3-turbo, ar, word_timestamps) -> whisper_words.json
import json
from faster_whisper import WhisperModel
m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
from faster_whisper.audio import decode_audio
import numpy as np, subprocess
raw = subprocess.run(['ffmpeg','-loglevel','error','-i','audio_original.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
aud = np.frombuffer(raw, np.float32)
segs, info = m.transcribe(aud, language='ar', word_timestamps=True, vad_filter=False, beam_size=5)
out = []
for s in segs:
    for w in s.words:
        out.append({'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3), 'p': round(w.probability, 2)})
    print(f'{s.start:6.2f}-{s.end:6.2f} {s.text}', flush=True)
json.dump(out, open('whisper_words.json', 'w'), ensure_ascii=False, indent=0)
print('Wörter:', len(out))

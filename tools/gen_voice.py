"""Voix clonée (Qwen3-TTS) pour une histoire.
Usage : python tools/gen_voice.py <slug>
Lit histoires/<slug>/script.json (scènes[].spoken), écrit build/<slug>/narration.wav, timing.json, words.json.
"""
import sys, re, json, time, difflib, subprocess, pathlib
import numpy as np, soundfile as sf, torch
from faster_whisper import WhisperModel
from qwen_tts import Qwen3TTSModel

ROOT = pathlib.Path(__file__).resolve().parent.parent
slug = sys.argv[1]
S = json.load(open(ROOT / f"histoires/{slug}/script.json"))
B = ROOT / f"build/{slug}"; B.mkdir(parents=True, exist_ok=True)
REF = ROOT / "assets/ref/ref10.wav"; RT = (ROOT / "assets/ref/ref10.txt").read_text().strip()

NUM = set("zéro un une deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize vingt vingts trente quarante cinquante soixante cent cents mille million millions milliard milliards et".split())
def norm(s):
    s = s.lower(); s = re.sub(r"\d+", " ", s); s = re.sub(r"[^a-zàâçéèêëîïôûùüÿ ]", " ", s)
    return " ".join(w for w in s.split() if w not in NUM)
def l16(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, dtype=np.float32)
def trim(d, sr):
    idx = np.where(np.abs(d) > 0.01)[0]
    return d[max(0, idx[0] - int(.03 * sr)): min(len(d), idx[-1] + int(.12 * sr))]

# 1) découpage : un bloc = 1 à 2 phrases
chunks = []  # (scene_index, text)
for i, sc in enumerate(S["scenes"]):
    sents = re.findall(r"[^.!?]+[.!?]?", sc["spoken"]); sents = [x.strip() for x in sents if x.strip()]
    for j in range(0, len(sents), 2):
        chunks.append((i, " ".join(sents[j:j + 2])))
print(len(chunks), "blocs", flush=True)

model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-Base", device_map="cpu", dtype=(torch.float32 if __import__("os").environ.get("TTS_DTYPE")=="fp32" else torch.bfloat16))
wh = WhisperModel("small", compute_type="int8")
t0 = time.time(); takes = []
for k, (si, txt) in enumerate(chunks):
    best = None
    for attempt in range(3):
        w, sr = model.generate_voice_clone(text=txt, language="French", ref_audio=str(REF), ref_text=RT)
        d = np.asarray(w[0]).squeeze(); p = B / f"c{k}_{attempt}.wav"; sf.write(p, d, sr)
        seg, _ = wh.transcribe(l16(p), language="fr"); g = " ".join(s.text for s in seg)
        r = difflib.SequenceMatcher(None, norm(txt), norm(g)).ratio()
        if best is None or r > best[0]: best = (r, d, sr)
        if r >= 0.93: break
    print(k, round(best[0], 2), round(time.time() - t0), "s", flush=True)
    takes.append(best)

# 2) assemblage + timings par scène
out = []; t = 0.0; starts = {}; ends = {}
for k, ((si, txt), (r, d, sr)) in enumerate(zip(chunks, takes)):
    d = trim(d, sr).copy(); n = int(.04 * sr); d[-n:] *= np.linspace(1, 0, n)
    L = len(d) / sr
    starts.setdefault(si, t); ends[si] = t + L
    nxt_same = k + 1 < len(chunks) and chunks[k + 1][0] == si
    gap = 0.22 if nxt_same else 0.3
    out += [d, np.zeros(int(sr * gap))]; t += L + gap
full = np.concatenate(out[:-1]); sf.write(B / "narration.wav", full, sr)
N = len(S["scenes"]); tot = ends[N - 1]
json.dump({"starts": [starts[i] for i in range(N)], "ends": [ends[i] for i in range(N)], "total": tot}, open(B / "timing.json", "w"))
seg, _ = wh.transcribe(l16(B / "narration.wav"), language="fr", word_timestamps=True)
json.dump([[w.word.strip(), w.start, w.end] for s in seg for w in s.words], open(B / "words.json", "w"), ensure_ascii=False)
for f in B.glob("c*_*.wav"): f.unlink()
print("OK narration", round(tot, 1), "s")

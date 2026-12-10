#!/usr/bin/env python3
"""Machine check of the narration: transcribe every recorded unit with
Whisper and compare its words with the script.

This is not a listening review. It catches dropped, repeated or badly
misread words; it cannot judge voice, tone or naturalness. Each unit is
compared with both the written text and the respelled text sent to TTS,
and the closer one counts. Writes tmp/transcription-check.json.

Run: ../papers/projects/hd-intro/scripts/py.sh scripts/transcribe_check.py [de-0NN …]
"""
from difflib import SequenceMatcher
from pathlib import Path
import json, re, sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narration
from tts import tts_text
from mlx_audio.stt import load

MODEL = "mlx-community/whisper-large-v3-turbo"
ROOT = Path(narration.ROOT)
NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine", "10": "ten"}

def words(text):
    out = []
    for w in re.findall(r"[a-z0-9']+", text.lower().replace("-", " ").replace(".", " ")):
        out.append(NUM.get(w, w))
    return out

model = load(MODEL)
if getattr(model, "_processor", None) is None:
    from transformers import WhisperProcessor
    model._processor = WhisperProcessor.from_pretrained("openai/whisper-large-v3-turbo")

only = set(sys.argv[1:])
report = []
for _, units in narration.parse():
    for uid, text in units:
        if only and uid not in only:
            continue
        wav = ROOT / "speech" / (narration.key(text) + ".wav")
        heard = model.generate(str(wav), language="en").text.strip()
        best = None
        for expected in (text, tts_text(text)):
            a, b = words(expected), words(heard)
            m = SequenceMatcher(None, a, b, autojunk=False)
            if best is None or m.ratio() > best[0]:
                diffs = [{"expected": " ".join(a[i1:i2]), "heard": " ".join(b[j1:j2])}
                         for tag, i1, i2, j1, j2 in m.get_opcodes() if tag != "equal"]
                best = (m.ratio(), diffs)
        report.append({"unit": uid, "wordSimilarity": round(best[0], 4), "heard": heard, "differences": best[1]})
        print(f"{uid} {best[0]:.3f} {best[1] if best[1] else ''}", flush=True)

(ROOT / "tmp" / ("transcription-check.json" if not only else "transcription-check-partial.json")).write_text(json.dumps({
    "status": "machine transcription only; not a listening review",
    "model": MODEL, "units": report}, ensure_ascii=False, indent=1) + "\n")
worst = min(report, key=lambda r: r["wordSimilarity"])
print(f"COMPLETE: lowest word similarity {worst['wordSimilarity']} in {worst['unit']}")

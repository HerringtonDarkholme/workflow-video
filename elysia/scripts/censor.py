#!/usr/bin/env python3
"""Bleep words in the recorded narration, anime-meme style.

    python3 scripts/censor.py        # from the video's folder, after tts.py align

The owner's note on el-002 (2026-12-17): the Honkai name is semi-censored
with a beep, "Mi-[beep]'s Honkai [beep]", for the meme's tension. The words
stay in the manuscript (and the recording's key), and only the audio is
bleeped: each listed word's span, from a share of its length to its end,
is replaced by a 1 kHz tone with 6 ms fades.

The first run keeps the untouched take in tmp/voice-cache/<id>-uncensored.wav
and every run bleeps from that copy, so running it twice changes nothing.
"""

from pathlib import Path
import json
import shutil
import wave

import numpy as np

ROOT = Path.cwd()
UNITS = json.loads((ROOT / "voiceover/units.json").read_text())
CACHE = ROOT / "tmp/voice-cache"

# (unit, word as written, start share of the word, end share)
BLEEPS = [
    ("el-002", "miHoYo's", 0.32, 1.0),
    ("el-002", "Impact.", 0.0, 1.0),
]
TONE_HZ = 1000.0
LEVEL = 0.11  # about -19 dBFS: the owner's reviewer found -13 too loud (2026-12-17)
FADE = 0.006


def main() -> None:
    keys = {u["id"]: u["key"] for u in UNITS}
    for uid in sorted({b[0] for b in BLEEPS}):
        wav_path = ROOT / "speech" / f"{keys[uid]}.wav"
        record = json.loads((ROOT / "speech" / f"{keys[uid]}.json").read_text())
        clean = CACHE / f"{uid}-uncensored.wav"
        if not clean.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            shutil.copy(wav_path, clean)
        with wave.open(str(clean)) as w:
            params = w.getparams()
            rate = w.getframerate()
            samples = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
        for b_uid, word, a, b in BLEEPS:
            if b_uid != uid:
                continue
            found = [x for x in record["words"] if x["text"] == word]
            assert len(found) == 1, (uid, word, len(found))
            start, end = found[0]["start"], found[0]["end"]
            s = int((start + a * (end - start)) * rate)
            e = int((start + b * (end - start)) * rate)
            n = e - s
            t = np.arange(n) / rate
            tone = LEVEL * np.sin(2 * np.pi * TONE_HZ * t)
            f = min(int(FADE * rate), n // 2)
            ramp = np.linspace(0.0, 1.0, f)
            env = np.ones(n)
            env[:f] = ramp
            env[n - f:] = ramp[::-1]
            # fade the voice out and the tone in, so neither edge clicks
            samples[s:e] = samples[s:e] * (1.0 - env) + tone * env
            print(f"bleep {uid} {word!r} {start + a * (end - start):.2f}-{end:.2f}s")
        out = (np.clip(samples, -1.0, 1.0) * 32767.0).astype(np.int16)
        with wave.open(str(wav_path), "wb") as w:
            w.setparams(params)
            w.writeframes(out.tobytes())


if __name__ == "__main__":
    main()

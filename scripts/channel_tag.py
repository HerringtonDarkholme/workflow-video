#!/usr/bin/env python3
"""The channel intro's spoken tag, "Miku Teach Tech!", in the series voice.

Same model, reference and sampling as the narration (scripts/tts.py and
voiceover/durable-execution/reference/reference.json); only the seed varies
between takes. Each take is cached in tmp/voice-cache/ by its inputs, so a
rerun only generates what is missing. Leading and trailing silence is
trimmed.

Writes review/channel/tag/take-<n>.wav and audition.wav (all takes, 1 s
apart), and the chosen take to assets/audio/channel/tag.wav.
Run: ../papers/projects/hd-intro/scripts/py.sh scripts/channel_tag.py
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from tts import CACHE, REF  # noqa: E402

TEXT = "Miku Teach Tech!"
SEEDS = [0, 1, 2, 3]  # added to the narration's seed
CHOSEN = 0  # the take that goes into the intro
OUT = ROOT / "review/channel/tag"


def key(seed: int) -> str:
    inputs = {"model": REF["model"], "ref": REF["referenceSha256"], "refText": REF["referenceText"], "text": TEXT, **REF["sampling"]}
    inputs["seed"] = REF["sampling"]["seed"] + seed
    return "tag-" + hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()[:20]


def synth() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    model = None
    for seed in SEEDS:
        raw = CACHE / f"{key(seed)}.wav"
        if raw.exists():
            continue
        import mlx.core as mx
        import numpy as np
        from mlx_audio.audio_io import write
        if model is None:
            from mlx_audio.tts.utils import load_model
            model = load_model(REF["model"])
        mx.random.seed(REF["sampling"]["seed"] + seed)
        settings = {k: v for k, v in REF["sampling"].items() if k != "seed"}
        results = list(model.generate(
            text=TEXT,
            ref_audio=str(ROOT / REF["referenceAudio"]),
            ref_text=REF["referenceText"],
            lang_code=REF["language"],
            verbose=False,
            **settings,
        ))
        write(raw, np.asarray(results[0].audio), results[0].sample_rate, format="wav")
        print(f"synth tag seed+{seed}", flush=True)


def trim(src: Path, dest: Path) -> None:
    """48 kHz mono, silence trimmed at both ends, 20 ms fades."""
    f = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,afade=t=in:d=0.01,aresample=48000"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f, "-ac", "1", str(dest)], check=True)


if __name__ == "__main__":
    synth()
    OUT.mkdir(parents=True, exist_ok=True)
    takes = []
    for n, seed in enumerate(SEEDS, 1):
        dest = OUT / f"take-{n}.wav"
        trim(CACHE / f"{key(seed)}.wav", dest)
        takes.append(dest)
    inputs = []
    for t in takes:
        inputs += ["-i", str(t)]
    graph = "".join(f"[{i}]apad=pad_dur=1[a{i}];" for i in range(len(takes))) + "".join(f"[a{i}]" for i in range(len(takes))) + f"concat=n={len(takes)}:v=0:a=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, str(OUT / "audition.wav")], check=True)
    dest = ROOT / "assets/audio/channel/tag.wav"
    dest.parent.mkdir(parents=True, exist_ok=True)
    trim(CACHE / f"{key(SEEDS[CHOSEN])}.wav", dest)
    for t in takes:
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(t)], capture_output=True, text=True).stdout.strip()
        print(f"{t.name} {float(d):.2f} s")

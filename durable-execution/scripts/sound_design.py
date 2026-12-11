#!/usr/bin/env python3
"""The film's sound vocabulary: one short, snappy hit per idea.

The owner asked for short, snappy effects (2026-12-09), so every motif is
a recorded UI hit: loud within ~15 ms, gone within ~0.3 s, cut at 0.6 s.
Sources are in assets/audio/se-src/ (Kenney Interface Sounds and Digital
Audio, CC0; two Freesound CC0 recordings). Two motifs are built from
several hits: `twice` is the remote commit happening two times, `scatter`
is plucks thrown around. Two are synthesized here (soft noise, nothing
metallic): `dissolve`, under a worker card burning into stardust, and
`transition`, under each chapter's shatter.

Writes assets/audio/se/<name>.wav (48 kHz mono, each at the same loudness,
soft-limited) and review/se/audition.wav (every motif, 1 s of silence between).
Run: ../../papers/projects/hd-intro/scripts/py.sh scripts/sound_design.py
"""
import os
import re
import subprocess

import numpy as np
from scipy.io import wavfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets/audio/se-src")
OUT = os.path.join(ROOT, "assets/audio/se")
REVIEW = os.path.join(ROOT, "review/se")
SR = 48000
TARGET = -27.0  # momentary-peak loudness of every file
MAX = 0.6  # no effect is longer than this, except:
LONG = {"dissolve": 2.0, "transition": 1.0}  # the owner's cap for any effect is 2 s

# motif: [(source file, start in s, gain in dB), ...]
MOTIFS = {
    "record": [("kenney-glass_005.ogg", 0.0, 0.0)],  # a crisp tick: written down
    "recall": [("kenney-glass_001.ogg", 0.0, 0.0)],  # the same glass, longer: read back
    "remote": [("kenney-bong_001.ogg", 0.0, 0.0)],  # a low, far thud: the outside world
    "die": [("kenney-phaserDown2.ogg", 0.0, 0.0)],  # powers down
    "resume": [("kenney-phaserUp5.ogg", 0.0, 0.0)],  # powers back up
    "wait": [("kenney-minimize_008.ogg", 0.0, 0.0)],  # tucked away
    "wake": [("kenney-glass_006.ogg", 0.0, 0.0), ("kenney-glass_005.ogg", 0.09, 0.0)],  # two rising ticks
    "gap": [("kenney-question_002.ogg", 0.0, 0.0)],  # a question
    "twice": [("kenney-bong_001.ogg", 0.0, 0.0), ("kenney-bong_001.ogg", 0.16, 0.0)],  # remote, two times
    "freeze": [("freesound-431588-camera-capture.mp3", 0.0, 0.0)],  # a snapshot
    "rewind": [("kenney-scratch_001.ogg", 0.0, 0.0)],  # tape pulled back
    "key": [("freesound-422852-door-unlocking.mp3", 0.0, 0.0)],  # a lock opens
    "reject": [("kenney-error_008.ogg", 0.0, 0.0)],  # a refusal, not a crash
    "scatter": [("kenney-pluck_001.ogg", 0.0, 0.0), ("kenney-pluck_002.ogg", 0.07, -3.0), ("kenney-tick_004.ogg", 0.15, -2.0), ("kenney-pluck_001.ogg", 0.24, -6.0)],
    "idea": [("kenney-confirmation_001.ogg", 0.0, 0.0)],  # this is the point
    "chapter": [("kenney-maximize_008.ogg", 0.0, 0.0)],  # a short sweep up
    "transition": "reverse",  # synthesized: under the chapter shatter (the owner's pick of four takes)
    "dissolve": "sigh",  # synthesized: under a card burning into stardust (the owner's pick of ten takes)
}


# ---- synthesized sounds. Soft noise only, with a smooth wash for space:
# no hard clicks and no comb-filter rooms, which the owner hears as metal
# (2026-12-09: bell-like and metallic dissolve takes were rejected).


def _soft(seed):
    from scipy.signal import butter, sosfilt, fftconvolve

    rng = np.random.default_rng(seed)
    n = int(2.0 * SR)
    t = np.arange(n) / SR

    def lowpass(x, f):
        return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)

    def wash(x, tail=0.9, dark=3500, mix=0.3):
        """Space without metal: a decaying, darkened noise impulse."""
        k = np.arange(int(tail * SR)) / SR
        ir = lowpass(rng.standard_normal(len(k)), dark) * np.exp(-k / (tail / 5))
        wet = fftconvolve(x, ir)[:n]
        wet *= np.abs(x).max() / (np.abs(wet).max() + 1e-12)
        return (1 - mix) * x + mix * wet

    def breath(top, bottom, fall, q=0.6):
        """Noise through a gentle band that falls from top to bottom."""
        import sound_synth as ss
        cut = bottom + (top - bottom) * np.exp(-t / fall)
        return lowpass(ss.svf(rng.standard_normal(n), cut, q=q, mode="bp"), 6000)

    unit = lambda v: v / (np.abs(v).max() + 1e-12)
    shape = np.minimum(t / 0.08, 1) ** 2 * np.exp(-np.maximum(t - 0.25, 0) / 0.5)
    return n, t, shape, wash, breath, lowpass, unit


def dust_sigh():
    """dissolve, 2 s: a slow, dark swell and fall of soft noise (2.5 → 0.4
    kHz) with a slow swirl."""
    n, t, shape, wash, breath, lowpass, unit = _soft(34)
    slow = np.minimum(t / 0.25, 1) ** 2 * np.exp(-np.maximum(t - 0.35, 0) / 0.5)
    air = breath(2500, 400, 0.8, q=0.6) * (1 + 0.3 * np.sin(2 * np.pi * 2.2 * t)) * slow
    return wash(unit(air) * 0.7, tail=1.2, dark=2500, mix=0.35)


def _short(x, n=int(1.0 * SR)):
    x = x[:n].copy()
    k = int(0.12 * SR)
    x[-k:] *= np.linspace(1, 0, k) ** 2
    return x


def trans_reverse():
    """transition, 1 s: soft air rising into the moment the new chapter
    shows (0.45 s), then a quick fall away."""
    n, t, shape, wash, breath, lowpass, unit = _soft(45)
    rise = np.where(t < 0.45, (t / 0.45) ** 2.5, np.exp(-(t - 0.45) / 0.12))
    import sound_synth as ss
    cut = 900 + 2600 * np.clip(t / 0.45, 0, 1)  # opens as it rises
    air = ss.svf(np.random.default_rng(46).standard_normal(n), cut, q=0.7, mode="lp") * rise
    return _short(wash(unit(air) * 0.7, tail=0.5, mix=0.3))


SYNTH = {"sigh": dust_sigh, "reverse": trans_reverse}


def decode(name):
    """A source file, mono 48 kHz, from its first sound on."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(SRC, name), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    start = max(int(np.argmax(np.abs(x) > np.abs(x).max() * 0.05)) - int(0.003 * SR), 0)
    return x[start:]


def build(parts, cap=MAX):
    if isinstance(parts, str):
        x = SYNTH[parts]()[: int(cap * SR)]
        n = int(0.15 * SR)
        x[-n:] *= np.linspace(1, 0, n) ** 2
        return x
    pieces = [(decode(f), int(at * SR), 10 ** (g / 20)) for f, at, g in parts]
    x = np.zeros(max(len(p) + at for p, at, _ in pieces))
    for p, at, g in pieces:
        x[at : at + len(p)] += p * g
    x = x[: int(cap * SR)]
    n = int(0.06 * SR)  # end on silence
    x[-n:] *= np.linspace(1, 0, n) ** 2
    return x


def write(path, x):
    wavfile.write(path, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))


def read(path):
    return wavfile.read(path)[1].astype(float) / 32767


def audition(folder, takes):
    """Takes for a new sound, for the owner to pick from: `takes` maps a
    label to a function returning 2 s or less of audio. Writes each take,
    levelled like the motifs (+6 dB to hear it alone), and all of them in
    one audition.wav with a README. Not part of the build: call it by hand."""
    os.makedirs(folder, exist_ok=True)
    lines, reel, at = [], [], 0.0
    gap = np.zeros(int(1.5 * SR))
    for label, fn in takes.items():
        path = os.path.join(folder, f"{label}.wav")
        x = fn()
        write(path, x / np.abs(x).max() * 0.5)
        x = x / np.abs(x).max() * 0.5 * 10 ** ((TARGET - momentary_peak(path)) / 20) * 2  # +6 dB to hear it alone
        write(path, x)
        lines.append(f"{label}.wav  (audition {int(at // 60)}:{at % 60:04.1f})  " + " ".join(fn.__doc__.split()))
        reel += [read(path), gap]
        at += (len(x) + len(gap)) / SR
    write(os.path.join(folder, "audition.wav"), np.concatenate(reel))
    with open(os.path.join(folder, "README.txt"), "w") as f:
        f.write(f"Takes for one sound ({os.path.basename(folder)}).\n"
                "audition.wav has them all in order, 1.5 s apart.\n\n" + "\n".join(lines) + "\n")


def momentary_peak(path):
    # pad with silence so the 400 ms window sees the whole hit
    out = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "apad=pad_dur=1,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = [float(v) for v in re.findall(r"M:\s*(-?[\d.]+)", out)]
    return max(m) if m else -70.0


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(REVIEW, exist_ok=True)
    reel = []
    for name, parts in MOTIFS.items():
        x = build(parts, LONG.get(name, MAX))
        path = os.path.join(OUT, f"{name}.wav")
        write(path, x / np.abs(x).max() * 0.5)
        x = x / np.abs(x).max() * 0.5 * 10 ** ((TARGET - momentary_peak(path)) / 20)
        c = 10 ** (-12 / 20)  # soft ceiling: the film is raised ~8 dB at the loudness pass
        x = c * np.tanh(x / c)
        write(path, x)
        print(f"{name:8s} {len(x) / SR:4.2f} s  peak {20 * np.log10(np.abs(x).max()):5.1f} dBFS  M {momentary_peak(path):6.1f}")
        reel += [x, np.zeros(SR)]
    write(os.path.join(REVIEW, "audition.wav"), np.concatenate(reel) * 2)
    with open(os.path.join(REVIEW, "audition.txt"), "w") as f:
        f.write("review/se/audition.wav: each motif, 1 s of silence between, in this order:\n" + " ".join(MOTIFS) + "\n")


if __name__ == "__main__":
    main()

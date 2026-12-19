#!/usr/bin/env python3
"""Sound effects for the cold open, synthesized: no samples, no licences.

    python3 scripts/hook_sfx.py      # writes assets/sfx/*.wav (48 kHz stereo)

Each is one short, dry hit; src/hook/ places them on cue words, so a
retimed voice moves them with it. scripts/story_sfx.py later rewrites pop,
whoosh and sparkle with scripts/semantic_sfx.py's, and levels them all.
"""

from pathlib import Path
import wave

import numpy as np

RATE = 48000
OUT = Path.cwd() / "assets/sfx"
rng = np.random.default_rng(7)


def t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * RATE)) / RATE


def env(n: int, attack: float, decay: float) -> np.ndarray:
    x = np.arange(n) / RATE
    return np.minimum(x / max(attack, 1e-4), 1.0) * np.exp(-x / decay)


def lowpass(x: np.ndarray, cutoff) -> np.ndarray:
    """One-pole low pass; `cutoff` in Hz, a number or one per sample."""
    c = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = 1 - np.exp(-2 * np.pi * c / RATE)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def bandsweep(x: np.ndarray, lo, hi) -> np.ndarray:
    return lowpass(x, hi) - lowpass(x, lo)


def write(name: str, left: np.ndarray, right: np.ndarray | None = None, peak: float = 0.8) -> None:
    right = left if right is None else right
    s = np.stack([left, right], axis=1)
    s *= peak / (np.max(np.abs(s)) + 1e-9)
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((s * 32767).astype(np.int16).tobytes())


def whoosh(length: float = 0.55, peak: float = 0.6) -> None:
    n = int(length * RATE)
    x = np.arange(n) / n
    noise = rng.standard_normal(n)
    shape = np.sin(np.pi * x) ** 1.6
    lo = 300 + 1500 * x
    hi = 900 + 7000 * np.sin(np.pi * x)
    a = bandsweep(noise, lo, hi) * shape
    pan = x  # moves left to right
    write("whoosh", a * (1 - 0.6 * pan), a * (0.4 + 0.6 * pan), peak)


def pop() -> None:
    x = t(0.14)
    f = 520 * np.exp(-x * 9) + 380
    ph = 2 * np.pi * np.cumsum(f) / RATE
    write("pop", np.sin(ph) * env(len(x), 0.002, 0.045), peak=0.55)


def impact() -> None:
    x = t(1.1)
    f = 40 + 110 * np.exp(-x * 22)
    body = np.sin(2 * np.pi * np.cumsum(f) / RATE) * env(len(x), 0.001, 0.32)
    crack = lowpass(rng.standard_normal(len(x)), 3500) * env(len(x), 0.0005, 0.05)
    tail = lowpass(rng.standard_normal(len(x)), 900) * env(len(x), 0.01, 0.35) * 0.35
    write("impact", np.tanh(1.6 * (body + 0.8 * crack + tail)), peak=0.9)


def sparkle() -> None:
    x = t(1.2)
    left, right = np.zeros(len(x)), np.zeros(len(x))
    notes = [2093, 2637, 3136, 3951, 4186, 5274]
    for i, f in enumerate(notes):
        start = int(i * 0.055 * RATE)
        n = len(x) - start
        tone = np.sin(2 * np.pi * f * np.arange(n) / RATE) * env(n, 0.002, 0.25)
        p = i / (len(notes) - 1)
        left[start:] += tone * (1 - p * 0.7)
        right[start:] += tone * (0.3 + p * 0.7)
    write("sparkle", left, right, peak=0.4)


def tick() -> None:
    x = t(0.04)
    click = bandsweep(rng.standard_normal(len(x)), 1800, 6000) * env(len(x), 0.0005, 0.006)
    write("tick", click, peak=0.35)


def scratch() -> None:
    """A record stop: a tone dropping fast, with grit."""
    x = t(0.45)
    f = 900 * np.exp(-x * 7)
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / RATE)) * 0.3 + np.sin(2 * np.pi * np.cumsum(f) / RATE)
    grit = bandsweep(rng.standard_normal(len(x)), 800, 4000) * 0.4
    write("scratch", lowpass(tone + grit, 3000) * env(len(x), 0.002, 0.18), peak=0.55)


def gacha() -> None:
    """A rising arpeggio and a shimmer: the summon."""
    x = t(2.0)
    left, right = np.zeros(len(x)), np.zeros(len(x))
    notes = [523, 659, 784, 1047, 1319, 1568, 2093]
    for i, f in enumerate(notes):
        start = int(i * 0.09 * RATE)
        n = len(x) - start
        k = np.arange(n) / RATE
        tone = (np.sin(2 * np.pi * f * k) + 0.3 * np.sin(4 * np.pi * f * k)) * env(n, 0.003, 0.5)
        left[start:] += tone * (1.0 if i % 2 else 0.6)
        right[start:] += tone * (0.6 if i % 2 else 1.0)
    shimmer = bandsweep(rng.standard_normal(len(x)), 5000, 12000) * np.clip((x - 0.5) / 0.3, 0, 1) * np.exp(-np.clip(x - 0.8, 0, None) / 0.5) * 0.25
    write("gacha", left + shimmer, right + shimmer, peak=0.5)


def hum() -> None:
    """A low dramatic swell for the question."""
    x = t(2.4)
    f = 55
    s = sum(np.sin(2 * np.pi * f * k * x) / k for k in range(1, 6))
    swell = np.clip(x / 1.6, 0, 1) ** 2 * np.exp(-np.clip(x - 1.8, 0, None) / 0.25)
    write("swell", lowpass(s, 600) * swell, peak=0.45)


if __name__ == "__main__":
    for make in (whoosh, pop, impact, sparkle, tick, scratch, gacha, hum):
        make()
    print("wrote", sorted(p.name for p in OUT.glob("*.wav")))

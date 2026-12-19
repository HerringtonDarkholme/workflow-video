#!/usr/bin/env python3
"""Sound effects for the film's and the shorts' story moments.

    python3 scripts/story_sfx.py     # writes assets/sfx/*.wav (48 kHz stereo)

Most are synthesized like scripts/hook_sfx.py's (same helpers). The ones a
synth can't fake (a laugh, paper, glass, a page, keys, a horn) are CC0
recordings from Freesound, listed in RECORDED and assets/sfx/README.md;
their previews are in tmp/se-candidates/freesound/ (hd run se_candidates).
Each is trimmed to its sound, under 3 s, and faded. Last, `level` sets every
file in assets/sfx (the hook's too) to one loudness, so the mix needs one
gain for all of them (src/sfx.hd, LEVEL): the owner's note of 2026-12-18,
"keep SE loudness consistent".
"""

import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from hook_sfx import OUT, RATE, env, lowpass, t, write  # noqa: E402

rng = np.random.default_rng(11)

# name: (Freesound id, its preview, seconds to keep, start)
RECORDED = {
    # "Witch Cackle": high and mean (the first laugh was too low, not evil)
    "laugh": (417826, 2.0, 0.0),
    "slap": (444407, 1.1, 0.0),
    "rip": (181773, 1.5, 0.0),
    "crack": (418194, 0.7, 0.0),
    "shatter": (221528, 1.9, 0.0),
}
PREVIEWS = Path.cwd() / "tmp/se-candidates/freesound"


def recorded() -> None:
    for name, (sid, keep, start) in RECORDED.items():
        src = next(PREVIEWS.glob(f"*-{sid}.mp3"))
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(min(keep, 3.0)), "-i", str(src),
             "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"],
            check=True, capture_output=True).stdout
        s = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(float)
        # trim leading silence, fade the end
        loud = np.where(np.max(np.abs(s), axis=1) > 0.02 * np.max(np.abs(s)))[0]
        s = s[max(loud[0] - int(0.005 * RATE), 0):]
        fade = min(int(0.08 * RATE), len(s))
        s[-fade:] *= np.linspace(1, 0, fade)[:, None]
        write(name, s[:, 0].copy(), s[:, 1].copy(), peak=0.8)


def tone(f, seconds, decay, attack=0.004, partials=((1, 1.0),)):
    x = t(seconds)
    f = np.broadcast_to(np.asarray(f, dtype=float), x.shape)
    phase = 2 * np.pi * np.cumsum(f) / RATE
    out = sum(a * np.sin(k * phase) for k, a in partials)
    return out * env(len(x), attack, decay)


def bell(f, seconds=1.4, decay=0.45):
    return tone(f, seconds, decay, partials=((1, 1.0), (2.01, 0.35), (3.02, 0.15), (4.2, 0.06)))


def place(total, *parts):
    out = np.zeros(int(total * RATE))
    for at, x in parts:
        i = int(at * RATE)
        n = min(len(x), len(out) - i)
        out[i:i + n] += x[:n]
    return out


def click(seconds=0.03, cutoff=5000):
    n = int(seconds * RATE)
    return lowpass(rng.standard_normal(n), cutoff) * env(n, 0.0005, 0.006)


def power() -> None:
    x = t(0.9)
    f = 60 + 120 * np.minimum(x / 0.6, 1) ** 0.7
    hum = tone(f, 0.9, 10, attack=0.25, partials=((1, 1.0), (2, 0.5), (3, 0.25)))
    hum *= np.minimum(1, (0.9 - x) / 0.25)
    write("power", place(0.9, (0, hum * 0.6), (0.6, click(0.04, 3500) * 2.5)), peak=0.75)


def stamp() -> None:
    thump = tone(np.linspace(120, 55, int(0.4 * RATE)), 0.4, 0.09, attack=0.001)
    paper = lowpass(rng.standard_normal(int(0.12 * RATE)), 2500) * env(int(0.12 * RATE), 0.001, 0.03)
    write("stamp", place(0.5, (0, thump), (0, paper * 0.8)), peak=0.85)


def boom_fall() -> None:
    boom = tone(np.linspace(90, 40, int(0.6 * RATE)), 0.6, 0.18, attack=0.002) + \
        lowpass(rng.standard_normal(int(0.6 * RATE)), 600) * env(int(0.6 * RATE), 0.002, 0.12) * 0.7
    x = t(0.8)
    whistle = tone(1400 * np.exp(-x * 1.8), 0.8, 10, attack=0.05) * np.minimum(1, (0.8 - x) / 0.3) * 0.25
    write("boom_fall", place(1.4, (0, boom), (0.35, whistle)), peak=0.8)


def bonk() -> None:
    hit = tone(np.linspace(420, 260, int(0.3 * RATE)), 0.3, 0.06, attack=0.001, partials=((1, 1), (2.7, 0.3)))
    x = t(0.5)
    ric = tone(2600 * np.exp(-x * 2.2), 0.5, 0.25, attack=0.01) * 0.25
    write("bonk", place(0.9, (0, hit), (0.12, ric)), peak=0.8)


def double() -> None:
    a = place(0.12, (0, tone(1800, 0.12, 0.02, attack=0.001)), (0, click(0.02) * 0.5))
    write("double", place(0.45, (0, a), (0.13, a), (0.3, a * 0.7)), peak=0.6)


def buzzer() -> None:
    x = t(0.22)
    sq = np.sign(np.sin(2 * np.pi * 150 * x)) * 0.5 + np.sign(np.sin(2 * np.pi * 153 * x)) * 0.5
    b = lowpass(sq, 2500) * np.minimum(1, np.minimum(x / 0.01, (0.22 - x) / 0.02))
    write("buzzer", place(0.6, (0, b), (0.3, b)), peak=0.55)


def error() -> None:
    x = t(0.3)
    sq = np.sign(np.sin(2 * np.pi * 220 * x))
    b = lowpass(sq, 1800) * env(len(x), 0.004, 0.12)
    write("error", place(0.4, (0, b), (0, click() * 0.6)), peak=0.55)


def chime(star: bool) -> None:
    notes = [1046.5, 1318.5, 1568.0]
    parts = [(i * 0.09, bell(f, 1.6 - i * 0.09)) for i, f in enumerate(notes)]
    if star:
        # the asterisk: a fourth note that bends down a little, a wry wobble
        x = t(1.2)
        parts.append((0.42, tone(2093 * (1 - 0.035 * np.minimum(x / 0.5, 1)), 1.2, 0.4, partials=((1, 0.7), (2.01, 0.2)))))
    write("chime_star" if star else "chime", place(1.7, *parts), peak=0.6)


def swish() -> None:
    n = int(0.5 * RATE)
    x = np.arange(n) / n
    noise = rng.standard_normal(n)
    s = lowpass(noise, 400 + 5000 * x ** 1.5) * np.sin(np.pi * x) ** 1.5
    glint = bell(3520, 0.5, 0.12) * 0.3
    write("swish", place(0.7, (0, s), (0.38, glint)), peak=0.6)


def switch() -> None:
    write("switch", place(0.2, (0, click(0.02, 7000)), (0.035, click(0.03, 3000) * 1.4)), peak=0.7)


def shimmer() -> None:
    parts = []
    for i in range(14):
        f = 1200 * 2 ** (i / 7) * (1 + 0.01 * rng.standard_normal())
        parts.append((i * 0.06, bell(f, 0.7, 0.18) * (0.6 + 0.4 * rng.random())))
    write("shimmer", place(1.6, *parts), peak=0.55)


def reveal() -> None:
    hit = tone(np.linspace(110, 55, int(0.7 * RATE)), 0.7, 0.2, attack=0.002) * 0.9
    chord = sum(bell(f, 1.6, 0.7) for f in (523.3, 659.3, 784.0, 1046.5)) * 0.35
    write("reveal", place(1.7, (0, hit), (0.02, chord)), peak=0.75)


def subscribe() -> None:
    mouse = place(0.06, (0, click(0.02, 6000)), (0.03, click(0.02, 3000)))
    write("subscribe", place(1.4, (0, mouse * 2), (0.12, bell(1760, 1.2, 0.5)), (0.12, bell(2637, 1.2, 0.4) * 0.5)), peak=0.6)


def ding() -> None:
    write("ding", place(1.2, (0, bell(1318.5, 1.2, 0.5))), peak=0.5)


def poof() -> None:
    n = int(0.6 * RATE)
    x = np.arange(n) / RATE
    puff = lowpass(rng.standard_normal(n), 2500 * np.exp(-x * 5) + 200) * env(n, 0.01, 0.15)
    write("poof", place(0.8, (0, puff), (0.08, bell(2349, 0.5, 0.12) * 0.15)), peak=0.7)


def fan() -> None:
    """A laptop fan spinning up: broadband air rising, a blade whine
    gliding up, then easing off."""
    n = int(2.2 * RATE)
    x = np.arange(n) / RATE
    rise = np.minimum(x / 1.4, 1) ** 1.3
    air = lowpass(rng.standard_normal(n), 300 + 3500 * rise)
    whine = tone(140 + 420 * rise, 2.2, 100, attack=0.2, partials=((1, 0.5), (2, 0.3), (7, 0.08)))
    shape = np.minimum(1, x / 0.3) * np.minimum(1, (2.2 - x) / 0.5)
    write("fan", (air * 0.5 + whine * 0.25) * (0.3 + 0.7 * rise) * shape, peak=0.6)


def keys() -> None:
    """`bun create elysia store` typed in 1.0 s (its 24 characters on screen),
    then Enter: single keystrokes from two CC0 recordings, each a little
    different in pitch and weight, so it doesn't sound like a loop."""
    def load(sid):
        src = next(PREVIEWS.glob(f"*-{sid}.mp3"))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
                             check=True, capture_output=True).stdout
        return np.frombuffer(raw, dtype=np.float32).astype(float)
    a, b = load(348239), load(194799)
    strokes = [a[int(0.005 * RATE):int(0.075 * RATE)], b[int(0.005 * RATE):int(0.075 * RATE)],
               b[int(0.125 * RATE):int(0.195 * RATE)]]
    fade = np.linspace(1, 0, int(0.02 * RATE))
    for s in strokes:
        s[-len(fade):] *= fade
    parts = []
    at = 0.0
    for i in range(24):
        s = strokes[i % 3] if rng.random() > 0.3 else strokes[rng.integers(3)]
        rate = 1 + 0.06 * rng.standard_normal()
        idx = np.arange(0, len(s) - 1, rate)
        parts.append((at, np.interp(idx, np.arange(len(s)), s) * (0.6 + 0.4 * rng.random())))
        at += 1.0 / 24 * (0.75 + 0.5 * rng.random())
    # Enter: the heavier full press and release
    enter = a[int(0.005 * RATE):int(0.2 * RATE)].copy()
    enter[-len(fade):] *= fade
    parts.append((1.08, enter * 1.3))
    write("keys", place(1.35, *parts), peak=0.8)


def buzz() -> None:
    """A subtle error buzz, like a phone on a desk: two short low pulses."""
    x = t(0.16)
    sq = np.sign(np.sin(2 * np.pi * 118 * x)) * 0.6 + np.sin(2 * np.pi * 236 * x) * 0.4
    pulse = lowpass(sq, 900) * np.minimum(1, np.minimum(x / 0.008, (0.16 - x) / 0.03))
    write("buzz", place(0.45, (0, pulse), (0.22, pulse * 0.8)), peak=0.6)


def deflate() -> None:
    """A comic sag as the ghost shrinks away: a slide whistle falling."""
    x = t(0.9)
    f = 900 * np.exp(-x * 1.6) + 180
    s = tone(f, 0.9, 10, attack=0.03, partials=((1, 1.0), (2, 0.15))) * (1 + 0.15 * np.sin(2 * np.pi * 7 * x))
    s *= np.minimum(1, (0.9 - x) / 0.25)
    write("deflate", s, peak=0.6)


def rise() -> None:
    """Bars growing on a chart: a soft synth pad gliding up a fifth, its
    filter opening as the bars stretch, then settling (the owner's note of
    2026-12-18: "the bar movement can make some subtle synth se")."""
    x = t(1.0)
    glide = np.minimum(x / 0.7, 1) ** 0.6
    f = 220 * 2 ** (7 / 12 * glide)
    saw = sum(np.sin(2 * np.pi * np.cumsum(f * d) / RATE * k) / k for d in (0.996, 1.0, 1.004) for k in (1, 2, 3, 4))
    s = lowpass(saw, 400 + 2600 * glide) * np.minimum(1, x / 0.08) * np.minimum(1, (1.0 - x) / 0.35)
    shine = bell(1318.5, 0.6, 0.15) * 0.12
    write("rise", place(1.1, (0, s), (0.62, shine)), peak=0.6)


def level() -> None:
    """Every file to one loudness: the loudest 200 ms, K-weighted (BS.1770's
    filters), at LEVEL dB; a sound that rings on (over 1 s) 2 dB under it,
    because it reads louder for longer. Peaks stay under -1 dBFS."""
    import wave
    from scipy.signal import lfilter
    LEVEL = -16.0
    # BS.1770 K-weighting at 48 kHz
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    for f in sorted(OUT.glob("*.wav")):
        with wave.open(str(f)) as w:
            s = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(float) / 32767
        k = lfilter(b2, a2, lfilter(b1, a1, s, axis=0), axis=0)
        ms = (k ** 2).sum(1)
        n = int(0.2 * RATE)
        win = np.convolve(ms, np.ones(n) / n, "full")[: len(ms) + n - 1]
        loud = -0.691 + 10 * np.log10(win.max() + 1e-12)
        env_db = 10 * np.log10(np.convolve(ms, np.ones(n) / n, "same") + 1e-12)
        rings = (env_db > env_db.max() - 20).sum() / RATE > 1.0
        g = 10 ** ((LEVEL - (2.0 if rings else 0.0) - loud) / 20)
        g = min(g, 0.89 / (np.abs(s).max() + 1e-9))
        out = s * g
        with wave.open(str(f), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
            w.writeframes((out * 32767).astype(np.int16).tobytes())
        print(f"{f.stem:11} {loud:6.1f} -> {LEVEL - (2.0 if rings else 0.0):5.1f}{'  (peak-limited)' if g < 10 ** ((LEVEL - (2.0 if rings else 0.0) - loud) / 20) else ''}")


if __name__ == "__main__":
    recorded()
    keys()
    buzz()
    deflate()
    rise()
    for make in (power, stamp, boom_fall, bonk, double, buzzer, error, lambda: chime(False), lambda: chime(True),
                 swish, switch, shimmer, reveal, subscribe, ding, poof, fan):
        make()
    level()
    print("ok")

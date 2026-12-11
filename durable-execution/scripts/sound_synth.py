#!/usr/bin/env python3
"""Not part of the build (replaced 2026-12-09 by short recorded hits in
scripts/sound_design.py; the owner asked for short, snappy effects).
The film's sound vocabulary: one motif per concept, synthesized.

Like the colors (mint survives, amber can vanish, sky is outside, red
fails, violet is captured state), each sound means one thing and comes
back whenever that thing happens, so the ear learns it. Everything is
tuned to D, so motifs that land close together agree.

  record   a result is written to the record      glass bell A5+D6, data tick
  recall   replay hands back a recorded result   reversed swell into the bell
  remote   an outside service commits            the bell far away: dull, echoing
  die      a process dies                        glitch, power-down, dust
  resume   the execution carries on elsewhere    plucked fifth D5 → A5
  wait     the execution suspends                pad sinking into a held hum
  wake     the awaited event arrives             rising D arpeggio, shimmer
  gap      committed there, unrecorded here      unresolved tritone D/G#
  twice    a duplicate effect or attempt         flammed double hit, out of tune
  freeze   a snapshot or capture                 shutter clicks, crystal, cut
  rewind   run it again from the top             reverse tape scrub
  key      a key is recognized                   lock clicks, then the bell
  reject   a failure that isn't a crash          dull double buzz
  scatter  state scattered across the code       amber plucks falling apart
  idea     a key statement (sparingly)           soft deep impact, airy tail
  chapter  a chapter card                        whoosh into a D chord

Writes assets/audio/se/<name>.wav (48 kHz mono, at most 2 s, each at the same loudness,
-27 LUFS momentary peak) and, for review, review/se/audition.wav (every
motif in turn, 1 s apart) and review/se/spectra.png. PRE below is how much
of each file comes before its hit; film.hd starts the file that much
before the word.

Run: ../../papers/projects/hd-intro/scripts/py.sh scripts/sound_design.py
"""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, lfilter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/audio/se")
REVIEW = os.path.join(ROOT, "review/se")
SR = 48000
TARGET = -27.0  # momentary-peak loudness of every file
MAX = 2.0  # no effect is longer than this, pre-roll included
RNG = np.random.default_rng(42)

# note frequencies
D3, A3, D4, Fs4, A4, B4, D5, E5, Fs5, Gs5, A5, B5, D6, E6, Fs6, A6 = (
    146.83, 220.0, 293.66, 369.99, 440.0, 493.88, 587.33, 659.26, 739.99, 830.61, 880.0, 987.77, 1174.66, 1318.51, 1479.98, 1760.0)

# seconds of each file before its hit
PRE = {"recall": 0.42, "idea": 0.22, "chapter": 0.45}

# ---------------------------------------------------------------- parts


def t_(dur):
    return np.arange(int(dur * SR)) / SR


def place(buf, x, at):
    a = int(at * SR)
    b = min(a + len(x), len(buf))
    buf[a:b] += x[: b - a]
    return buf


def env(dur, attack=0.004, decay=0.5, curve=1.0):
    t = t_(dur)
    e = np.minimum(t / max(attack, 1e-4), 1.0) * np.exp(-np.maximum(t - attack, 0) / decay) ** curve
    return e


def fade_out(x, last=0.05):
    n = min(int(last * SR), len(x))
    x = x.copy()
    x[-n:] *= np.linspace(1, 0, n) ** 2
    return x


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def svf(x, cutoff, q=0.7, mode="lp"):
    """State-variable filter with a cutoff that can move every sample."""
    cutoff = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    f = 2 * np.sin(np.pi * np.minimum(cutoff, SR / 6) / SR)
    damp = 1.0 / q
    low = band = 0.0
    out = np.empty_like(x)
    for i in range(len(x)):
        high = x[i] - low - damp * band
        band += f[i] * high
        low += f[i] * band
        out[i] = low if mode == "lp" else band if mode == "bp" else high
    return out


def glass(f, dur=0.9, index=2.2, ratio=1.414, decay=0.45, bright=1.0):
    """An FM glass bell: an inharmonic modulator whose depth dies away."""
    t = t_(dur)
    i = index * np.exp(-t / (decay * 0.35)) * bright
    tone = np.sin(2 * np.pi * f * t + i * np.sin(2 * np.pi * f * ratio * t))
    tone += 0.22 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / (decay * 0.3))
    return tone * env(dur, 0.002, decay)


def pluck(f, dur=0.8, bright=0.5, decay=0.996):
    """Karplus–Strong: a noise burst circulating through a damped delay."""
    n = int(dur * SR)
    period = int(SR / f)
    buf = RNG.uniform(-1, 1, period)
    buf = lp(buf, 1500 + 6000 * bright)
    out = np.empty(n)
    for i in range(n):
        j = i % period
        out[i] = buf[j]
        buf[j] = decay * 0.5 * (buf[j] + buf[(j + 1) % period])
    return out


def noise(dur):
    return RNG.uniform(-1, 1, int(dur * SR))


def tick(level=1.0):
    return hp(noise(0.004), 5000) * np.linspace(1, 0, int(0.004 * SR)) * level


def thump(f0=110, f1=45, dur=0.18, level=1.0):
    t = t_(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(dur, 0.002, dur / 3) * level


def echo(x, ms=180, fb=0.45, taps=4, dull=3000):
    out = np.concatenate([x, np.zeros(int(ms / 1000 * SR * taps) + SR // 2)])
    d = int(ms / 1000 * SR)
    y = x.copy()
    for k in range(1, taps + 1):
        y = lp(y, dull) * fb
        out[k * d : k * d + len(y)] += y
    return out


def allpass(x, d, g):
    a = np.zeros(d + 1)
    a[0], a[d] = 1.0, -g
    b = np.zeros(d + 1)
    b[0], b[d] = -g, 1.0
    return lfilter(b, a, x)


def room(x, mix=0.25, size=1.0, tail=1.2, dark=5000, feedback=0.84, damp=0.3):
    """A Freeverb-style room: short allpasses smear the input, eight combs
    with a lowpass in each loop (so the tail darkens as it decays), then
    four allpasses diffuse the result."""
    x = np.concatenate([x, np.zeros(int(tail * SR))])
    k = SR / 44100 * size
    pre = x
    for d in (142, 107, 379, 277):
        pre = allpass(pre, int(d * k), 0.7)
    wet = np.zeros_like(x)
    for d in (1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617):
        d = int(d * k)
        # y[n] = x[n-d] + f·lowpass(y)[n-d], lowpass: (1-damp) / (1 - damp z^-1)
        a = np.zeros(d + 1)
        a[0], a[1], a[d] = 1.0, -damp, -feedback * (1 - damp)
        b = np.zeros(d + 1)
        b[d - 1], b[d] = 0.0, 1.0
        b2 = np.convolve(b, [1.0, -damp])[: d + 1]
        wet += lfilter(b2, a, pre)
    for d in (556, 441, 341, 225):
        wet = allpass(wet, int(d * k), 0.5)
    wet = lp(wet, dark) / 8.0
    return (1 - mix) * x + mix * wet


def grains(dur, count, lo=2500, hi=9000, start=0.0, density_fall=2.0, level=0.3):
    """A cloud of tiny sine grains thinning out: dust in the air."""
    out = np.zeros(int((start + dur + 0.05) * SR))
    for k in range(count):
        at = start + dur * (RNG.uniform() ** density_fall)
        f = RNG.uniform(lo, hi)
        g = t_(RNG.uniform(0.003, 0.012))
        w = np.sin(2 * np.pi * f * g) * np.hanning(len(g))
        place(out, w * level * (1 - (at - start) / dur) * RNG.uniform(0.3, 1), at)
    return out


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[: len(p)] += p
    return out

# ---------------------------------------------------------------- motifs


def record():
    bell = mix(glass(A5, 1.1, decay=0.42), np.concatenate([np.zeros(int(0.035 * SR)), 0.8 * glass(D6, 1.0, decay=0.38)]))
    body = mix(tick(0.9), 0.55 * bell, 0.35 * thump(160, 80, 0.06))
    return room(body, mix=0.28, tail=0.9)


def recall():
    bell = record()
    swell = bell[: int(0.6 * SR)][::-1] * np.linspace(0, 1, int(0.6 * SR)) ** 2
    swell = lp(swell, 4000)[-int(PRE["recall"] * SR) :]
    return mix(0.7 * swell, np.concatenate([np.zeros(len(swell)), 0.9 * bell]))


def remote():
    bell = mix(glass(B5, 1.0, decay=0.5, bright=0.7), np.concatenate([np.zeros(int(0.05 * SR)), 0.7 * glass(E6, 0.9, decay=0.45, bright=0.7)]))
    far = bp(bell, 500, 2600)
    return room(echo(0.6 * far, ms=190, fb=0.5, taps=4, dull=1800), mix=0.45, size=1.2, tail=1.4, dark=3000)


def die():
    n = int(0.11 * SR)
    # glitch: a grain of noise held and repeated, crushed to 8 levels
    grain = noise(0.014)
    glitch = np.tile(grain, n // len(grain) + 1)[:n]
    glitch = np.round(glitch * 4) / 4 * np.linspace(1, 0.4, n)
    glitch = hp(glitch, 400) * 0.5
    # power-down: a saw falling from 320 to 38 Hz, closing a filter
    t = t_(0.5)
    f = 38 + (320 - 38) * np.exp(-t / 0.11)
    saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
    down = svf(saw, 300 + 3000 * np.exp(-t / 0.08), q=1.4) * env(0.5, 0.002, 0.2) * 0.55
    dust = grains(1.3, 140, lo=1800, hi=7000, start=0.08, density_fall=1.8, level=0.35)
    dust = lp(dust, 9000)
    body = mix(glitch, np.concatenate([np.zeros(int(0.02 * SR)), down]), thump(90, 38, 0.25, 0.7), dust)
    return room(body, mix=0.2, tail=0.8, dark=4000)


def resume():
    a = pluck(D5, 1.0, 0.55) * 0.6
    b = np.concatenate([np.zeros(int(0.13 * SR)), pluck(A5, 1.1, 0.6) * 0.65])
    pad_t = t_(1.2)
    pad = (np.sin(2 * np.pi * D4 * pad_t) + 0.5 * np.sin(2 * np.pi * A4 * pad_t)) * env(1.2, 0.25, 0.4) * 0.12
    return room(mix(a, b, pad), mix=0.3, tail=1.0)


def wait():
    t = t_(2.4)
    bend = 1 - 0.025 * (1 - np.exp(-t / 0.6))
    voices = []
    for f, det in ((D4, 0.0), (D4, 0.18), (A4, -0.12), (A3, 0.1)):
        ph = np.cumsum(f * bend + det) / SR
        voices.append(2 * (ph % 1.0) - 1)
    pad = svf(sum(voices) / 4, 1400 * np.exp(-t / 1.0) + 250, q=0.9)
    pad *= np.minimum(t / 0.18, 1) * np.exp(-t / 0.9)
    hum = np.sin(2 * np.pi * D3 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.2 * t)) * np.minimum(t / 0.5, 1) * np.exp(-t / 0.8) * 0.35
    return room(fade_out(mix(0.8 * pad, hum), 0.4), mix=0.3, tail=1.0, dark=2500)


def wake():
    out = np.zeros(int(1.6 * SR))
    for k, f in enumerate((D5, Fs5, A5, D6)):
        place(out, glass(f, 0.9, index=1.4, decay=0.35) * (0.45 + 0.1 * k), 0.065 * k)
    t = t_(0.5)
    shimmer = hp(noise(0.5), 6000) * (t / 0.5) ** 2 * np.exp(-np.maximum(t - 0.3, 0) / 0.05) * 0.18
    out = mix(out, shimmer)
    return room(out, mix=0.32, tail=1.1)


def gap():
    t = t_(2.2)
    a = np.sin(2 * np.pi * D5 * t)
    b = np.sin(2 * np.pi * (Gs5 + 1.3) * t)  # a slow beat against the tritone
    shape = np.minimum(t / 0.35, 1) * np.exp(-np.maximum(t - 0.9, 0) / 0.45)
    tone = lp((a + 0.8 * b) * shape, 3000) * 0.35
    static = bp(noise(2.2), 3000, 7000) * shape * 0.03 * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t))
    return room(fade_out(mix(tone, static), 0.3), mix=0.35, tail=1.2, dark=3500)


def twice():
    first = mix(pluck(A4, 0.6, 0.7) * 0.6, thump(140, 60, 0.12, 0.6))
    second = mix(pluck(A4 * 2 ** (45 / 1200), 0.7, 0.8) * 0.7, thump(150, 60, 0.12, 0.7), pluck(A4 * 2 ** (1 / 12), 0.7, 0.5) * 0.25)
    out = mix(first, np.concatenate([np.zeros(int(0.085 * SR)), second]))
    return room(out, mix=0.2, tail=0.7)


def freeze():
    click = bp(noise(0.003), 1800, 4000) * 1.2
    clicks = mix(click, np.concatenate([np.zeros(int(0.045 * SR)), click * 0.8]))
    t = t_(0.62)
    crystal = sum(np.sin(2 * np.pi * f * t + RNG.uniform(0, 6)) for f in (A6 * 1.0, A6 * 1.5, A6 * 2.25, D6 * 2.0)) / 4
    crystal *= np.minimum(t / 0.01, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t)) * 0.35
    crystal[-int(0.006 * SR) :] *= np.linspace(1, 0, int(0.006 * SR))  # the cut
    body = mix(clicks, np.concatenate([np.zeros(int(0.05 * SR)), crystal]))
    return room(body, mix=0.15, tail=0.5, dark=8000)


def rewind():
    t = t_(0.7)
    f = 3200 * np.exp(-t / 0.25) + 260
    scrub = svf(noise(0.7), f, q=5.0, mode="bp") * 0.5
    warble = np.sin(2 * np.pi * np.cumsum(f * 0.5 * (1 + 0.05 * np.sin(2 * np.pi * 14 * t))) / SR) * 0.12
    shape = np.minimum(t / 0.05, 1) * np.exp(-np.maximum(t - 0.45, 0) / 0.06)
    body = mix((scrub + warble) * shape, np.concatenate([np.zeros(int(0.66 * SR)), tick(0.8), thump(120, 70, 0.05, 0.4)]))
    return room(body, mix=0.15, tail=0.5)


def key():
    def metal(f):
        x = bp(noise(0.004), f * 0.8, f * 1.2) * 1.4
        r = t_(0.06)
        return mix(x, np.sin(2 * np.pi * f * r) * np.exp(-r / 0.012) * 0.3)
    lock = mix(metal(1800), np.concatenate([np.zeros(int(0.07 * SR)), metal(3100)]), thump(95, 50, 0.1, 0.5))
    bell = np.concatenate([np.zeros(int(0.16 * SR)), 0.45 * glass(D6, 0.9, decay=0.38)])
    return room(mix(lock, bell), mix=0.22, tail=0.8)


def reject():
    out = np.zeros(int(0.6 * SR))
    for k in range(2):
        t = t_(0.11)
        sq = np.sign(np.sin(2 * np.pi * 110 * t)) + 0.5 * np.sign(np.sin(2 * np.pi * 116.5 * t))
        place(out, lp(sq, 900) * env(0.11, 0.004, 0.08) * 0.35, 0.15 * k)
    return room(out, mix=0.12, tail=0.4, dark=2000)


def scatter():
    out = np.zeros(int(1.4 * SR))
    notes = (A4, D5, B4, E5, Fs4, A5)
    at = 0.0
    for k, f in enumerate(notes):
        place(out, pluck(f * 2 ** (RNG.uniform(-12, 12) / 1200), 0.7, 0.4) * 0.45 * (1 - 0.08 * k), at)
        at += RNG.uniform(0.07, 0.16)
    return room(lp(out, 5000), mix=0.3, tail=0.9)


def idea():
    pre = int(PRE["idea"] * SR)
    t = t_(PRE["idea"])
    swoosh = svf(noise(PRE["idea"]), 400 + 5000 * (t / PRE["idea"]) ** 2, q=1.2) * (t / PRE["idea"]) ** 2 * 0.25
    hit_t = t_(2.6)
    sub = np.sin(2 * np.pi * np.cumsum(45 + 30 * np.exp(-hit_t / 0.1)) / SR) * env(2.6, 0.004, 0.45) * 0.7
    body = lp(noise(0.25), 700) * env(0.25, 0.002, 0.06) * 0.5
    chord = sum(np.sin(2 * np.pi * f * hit_t) for f in (D4, Fs4, A4, D5)) / 4 * env(2.6, 0.08, 0.9) * 0.22
    air = hp(noise(2.6), 7000) * env(2.6, 0.05, 0.7) * 0.05
    hit = room(mix(sub, body, chord, air), mix=0.3, tail=1.2, dark=4000)
    return mix(swoosh, np.concatenate([np.zeros(pre), hit]))


def chapter():
    pre = int(PRE["chapter"] * SR)
    t = t_(PRE["chapter"])
    whoosh = svf(noise(PRE["chapter"]), 300 + 7000 * (t / PRE["chapter"]) ** 3, q=2.0) * (t / PRE["chapter"]) ** 1.5 * 0.35
    hit_t = t_(2.2)
    bells = mix(*[np.concatenate([np.zeros(int(0.02 * k * SR)), glass(f, 1.6, index=1.6, decay=0.6) * 0.32]) for k, f in enumerate((D5, A5, Fs6))])
    sub = thump(80, 42, 0.5, 0.6)
    hit = room(mix(bells, sub, hp(noise(0.08), 3000) * env(0.08, 0.001, 0.02) * 0.4), mix=0.35, size=1.2, tail=1.5)
    return mix(whoosh, np.concatenate([np.zeros(pre), hit]))


# Two motifs are recordings, because a real camera and a real lock say
# "snapshot" and "key" better than synthesis (both CC0, Freesound previews):
RECORDED = {
    "freeze": "assets/audio/se-src/freesound-431588-camera-capture.mp3",  # pooky1, "iPhone Camera Capture.wav"
    "key": "assets/audio/se-src/freesound-422852-door-unlocking.mp3",  # IPaddeh, "Door_Unlocking.wav"
}


def recorded(path):
    """A recording, decoded, with the silence before its first sound cut."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    start = max(int(np.argmax(np.abs(x) > np.abs(x).max() * 0.05)) - int(0.004 * SR), 0)
    return x[start:]


def freeze_rec():
    return recorded(RECORDED["freeze"])


def key_rec():
    return recorded(RECORDED["key"])


freeze_rec.__name__, key_rec.__name__ = "freeze", "key"
MOTIFS = [record, recall, remote, die, resume, wait, wake, gap, twice, freeze_rec, rewind, key_rec, reject, scatter, idea, chapter]

# ---------------------------------------------------------------- output


def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def momentary_peak(path):
    out = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "apad=pad_dur=1,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = [float(v) for v in re.findall(r"M:\s*(-?[\d.]+)", out)]
    return max(m) if m else -70.0


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(REVIEW, exist_ok=True)
    made = []
    for fn in MOTIFS:
        x = fn()
        if len(x) > MAX * SR:  # end the tail inside MAX: a 0.35 s fade to silence
            x = fade_out(x[: int(MAX * SR)], 0.35)
        x = fade_out(x, 0.08)
        x = x / (np.abs(x).max() + 1e-9) * 0.5
        path = os.path.join(OUT, fn.__name__ + ".wav")
        write(path, x)
        gain = 10 ** ((TARGET - momentary_peak(path)) / 20)
        x = x * gain
        # a soft ceiling at -12 dBFS: the film is raised about 8 dB at the
        # loudness pass, and a sharp click must not clip there
        c = 10 ** (-12 / 20)
        x = c * np.tanh(x / c)
        write(path, x)
        made.append((fn.__name__, x))
        print(f"{fn.__name__:8s} {len(x) / SR:4.2f} s  pre {PRE.get(fn.__name__, 0):.2f}  peak {20 * np.log10(np.abs(x).max()):5.1f} dBFS  M {momentary_peak(path):6.1f}")
    # audition: every motif in turn
    gapn = np.zeros(SR)
    write(os.path.join(REVIEW, "audition.wav"), np.concatenate([np.concatenate([x, gapn]) for _, x in made]))
    open(os.path.join(REVIEW, "audition.txt"), "w").write("".join(f"{n}\n" for n, _ in made))
    # spectrograms, 4 × 4
    pics = []
    for name, _ in made:
        pic = os.path.join(REVIEW, name + ".png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, name + ".wav"), "-lavfi", "showspectrumpic=s=440x220:legend=0:scale=log:fscale=log:color=intensity", pic], check=True)
        pics.append(pic)
    args = []
    for p in pics:
        args += ["-i", p]
    lay = "|".join(f"{(i % 4) * 440}_{(i // 4) * 220}" for i in range(len(pics)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f"xstack=inputs={len(pics)}:layout={lay}", os.path.join(REVIEW, "spectra.png")], check=True)


if __name__ == "__main__":
    main()

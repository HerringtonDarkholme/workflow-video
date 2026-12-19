#!/usr/bin/env python3
"""The film's and the shorts' frequent sounds, synthesized with a body and a
room, and made to mean something (owner, 2026-12-18: the first synths were
"too synth and no depth"; "write some more interesting, more semantic synth").

    python3 scripts/story_sfx.py     # calls `make_all` here, then levels

What each sound means decides how it is built:

- Musical sounds sit in C major pentatonic (C D E G A), the key of the music
  bed (assets/music/dreams.mp3 measures C major / A minor), so they never
  clash with it.
- A request moving along the lifecycle climbs a scale: `dot0` .. `dot8` are
  its nine stops, low to high. Things filed one after another climb too:
  `paper0` .. `paper7`.
- `ok` and `buzz` are a pair: a marimba rising a major third (yes), and a
  soft buzzy tone falling a minor third (no).
- Physical things have a physical build: a stamp is a low thud, a rubbery
  squish and a table knock; paper is grain and a soft tuck; a strike-out is
  a felt-tip stroke that pans left to right as its line draws; a gate or a
  pan is a modal wood block; a switch is two clicks and a little power-on
  blip.
- Every sound is stereo and has a small room, short for small things and
  longer for blooms and bells, so the sounds sit in one space.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

sys.path.insert(0, str(Path(__file__).parent))
from hook_sfx import RATE, write  # noqa: E402

rng = np.random.default_rng(23)

# C major pentatonic, from C5 up: the notes the climbing sounds step through
PENTA = [0, 2, 4, 7, 9]


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def step_note(base_midi: int, step: int) -> int:
    """The `step`th note of C major pentatonic at or above `base_midi` (a C)."""
    return base_midi + 12 * (step // 5) + PENTA[step % 5]


def t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * RATE)) / RATE


def decay(n: int, attack: float, tau: float) -> np.ndarray:
    x = np.arange(n) / RATE
    return np.minimum(x / max(attack, 1e-4), 1.0) * np.exp(-x / tau)


def band(x: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
    sos = butter(order, [lo, hi], btype="band", fs=RATE, output="sos")
    return sosfilt(sos, x)


def low(x: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    return sosfilt(butter(order, cutoff, fs=RATE, output="sos"), x)


def high(x: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    return sosfilt(butter(order, cutoff, btype="high", fs=RATE, output="sos"), x)


def svf(x: np.ndarray, cutoff, q: float = 0.7) -> np.ndarray:
    """A band pass whose centre moves: `cutoff` is Hz, one per sample."""
    c = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    f = 2 * np.sin(np.pi * np.minimum(c, RATE / 6) / RATE)
    lo = bp = 0.0
    out = np.zeros_like(x)
    damp = 1.0 / q
    for i in range(len(x)):
        hp = x[i] - lo - damp * bp
        bp += f[i] * hp
        lo += f[i] * bp
        out[i] = bp
    return out


def modal(f0: float, seconds: float, modes) -> np.ndarray:
    """A struck object: decaying sines at `f0` times each mode's ratio,
    each (ratio, amplitude, decay seconds)."""
    x = t(seconds)
    out = np.zeros_like(x)
    for ratio, amp, tau in modes:
        if f0 * ratio < RATE / 2.2:
            out += amp * np.sin(2 * np.pi * f0 * ratio * x + rng.uniform(0, 0.3)) * np.exp(-x / tau)
    return out * np.minimum(x / 0.0008, 1.0)


def fm_bell(f: float, seconds: float, tau: float, ratio: float = 3.5, index: float = 1.6) -> np.ndarray:
    """A bell: frequency modulation whose brightness fades as it rings."""
    x = t(seconds)
    idx = index * np.exp(-x / (tau * 0.5))
    y = np.sin(2 * np.pi * f * x + idx * np.sin(2 * np.pi * f * ratio * x))
    return y * decay(len(x), 0.002, tau)


def mallet(seconds: float = 0.012, cutoff: float = 3000) -> np.ndarray:
    n = int(seconds * RATE)
    return low(rng.standard_normal(n), cutoff) * decay(n, 0.0003, seconds / 4)


def add(*xs: np.ndarray) -> np.ndarray:
    """Sounds of different lengths, summed from their starts."""
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[: len(x)] += x
    return out


def grains(n: int, rate_hz: float, depth: float = 0.8) -> np.ndarray:
    """A rough, papery or felt texture: noise, its loudness flickering."""
    flicker = low(rng.standard_normal(n), rate_hz, order=1)
    flicker = flicker / (np.abs(flicker).max() + 1e-9)
    return rng.standard_normal(n) * (1 - depth + depth * np.abs(flicker))


def pan(x: np.ndarray, p) -> tuple[np.ndarray, np.ndarray]:
    """Constant-power pan; `p` from -1 (left) to 1 (right), or one per sample."""
    p = np.broadcast_to(np.asarray(p, dtype=float), x.shape)
    a = (p + 1) * np.pi / 4
    return x * np.cos(a), x * np.sin(a)


def room(left: np.ndarray, right: np.ndarray, tau: float, wet: float, tail: float = 0.0):
    """The shared space: a few early reflections and a diffuse tail that
    darkens as it decays, different in each ear. `tau` is the tail's decay
    in seconds; `wet` its level against the dry sound."""
    length = int((tau * 5 + 0.05) * RATE)
    x = np.arange(length) / RATE

    def ir(seed: int) -> np.ndarray:
        r = np.random.default_rng(seed)
        bright = high(r.standard_normal(length), 300) * np.exp(-x / (tau * 0.55))
        dark = low(r.standard_normal(length), 2500) * np.exp(-x / tau)
        out = 0.5 * bright + dark
        out[: int(0.012 * RATE)] = 0
        for ms, g in ((7 + seed % 3, 0.5), (13 + seed % 5, 0.35), (21 + seed % 4, 0.25), (31, 0.18)):
            out[int(ms / 1000 * RATE)] += g * 6
        return out / np.sqrt((out ** 2).sum())

    total = len(left) + length + int(tail * RATE)
    out = []
    for dry, seed in ((left, 1), (right, 2)):
        w = fftconvolve(dry, ir(seed))
        d = np.zeros(total)
        d[: len(dry)] = dry
        n = min(total, len(w))
        d[:n] += wet * w[:n]
        out.append(d)
    # fade the very end so nothing clicks
    fade = int(0.03 * RATE)
    for ch in out:
        ch[-fade:] *= np.linspace(1, 0, fade)
    return out[0], out[1]


def put(total: float, *parts) -> np.ndarray:
    out = np.zeros(int(total * RATE))
    for at, x in parts:
        i = int(at * RATE)
        n = min(len(x), len(out) - i)
        if n > 0:
            out[i: i + n] += x[:n]
    return out


def save(name: str, left: np.ndarray, right: np.ndarray, peak: float = 0.8) -> None:
    write(name, left, right, peak=peak)


# ---- the lifecycle's stops: a kalimba tine, one pentatonic step per stop

def dot(step: int) -> np.ndarray:
    f = hz(step_note(72, step))   # from C5
    tine = modal(f, 0.5, ((1, 1.0, 0.22), (5.4, 0.18, 0.03), (2.0, 0.08, 0.08)))
    body = modal(f / 2, 0.5, ((1, 0.12, 0.06),))
    return add(tine, body, 0.15 * mallet(0.006, 6000))


def dots() -> None:
    for s in range(9):
        x = dot(s)
        # later stops sit a little to the right, like the track on screen
        l, r = pan(x, -0.35 + 0.7 * s / 8)
        save(f"dot{s}", *room(l, r, 0.22, 0.28), peak=0.6)
    l, r = pan(dot(4), 0.0)
    save("dot", *room(l, r, 0.22, 0.28), peak=0.6)


# ---- a card or a slip filed into a slot: a papery flutter and a soft tuck,
# with a faint wooden note that climbs when several are filed in a row

def paper(step: int | None) -> np.ndarray:
    n = int(0.09 * RATE)
    flutter = band(grains(n, 60, 0.9), 1800, 7000) * decay(n, 0.02, 0.03)
    k = t(0.12)
    tuck = np.sin(2 * np.pi * np.cumsum(170 - 80 * k / 0.12) / RATE) * decay(len(k), 0.001, 0.03)
    thud = band(rng.standard_normal(len(k)), 250, 1100) * decay(len(k), 0.001, 0.015)
    parts = [(0, 0.55 * flutter), (0.06, 0.9 * tuck), (0.06, 0.35 * thud)]
    if step is not None:
        note = modal(hz(step_note(72, step)), 0.35, ((1, 1.0, 0.12), (3.9, 0.25, 0.03)))
        parts.append((0.06, 0.22 * note))
    return put(0.5, *parts)


def papers() -> None:
    for s in range(8):
        l, r = pan(paper(s), -0.2 + 0.4 * s / 7)
        save(f"paper{s}", *room(l, r, 0.18, 0.25), peak=0.6)
    l, r = pan(paper(None), 0.0)
    save("paper", *room(l, r, 0.18, 0.25), peak=0.6)


# ---- a strike-out: a felt-tip line drawn left to right

def strike() -> None:
    seconds = 0.26
    n = int(seconds * RATE)
    k = np.arange(n) / n
    felt = svf(grains(n, 140, 0.7), 1200 + 2300 * k, q=1.4)
    squeak = np.sin(2 * np.pi * np.cumsum(1900 - 350 * k + 25 * np.sin(2 * np.pi * 9 * k)) / RATE)
    shape = np.minimum(k / 0.12, 1.0) * np.minimum((1 - k) / 0.18, 1.0)
    line = (felt + 0.06 * squeak) * shape
    lift = put(0.05, (0, 0.25 * mallet(0.004, 7000)))
    x = np.concatenate([line, lift])
    p = np.concatenate([-0.65 + 1.3 * k, np.full(len(lift), 0.65)])
    l, r = pan(x, p)
    save("strike", *room(l, r, 0.18, 0.22), peak=0.6)


# ---- a rubber stamp pressed onto paper on a desk

def stamp() -> None:
    k = t(0.35)
    thud = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(150 * np.exp(-k / 0.04) + 46) / RATE)) * decay(len(k), 0.001, 0.09)
    m = int(0.07 * RATE)
    squish = band(grains(m, 90, 0.6), 280, 950) * decay(m, 0.004, 0.025)
    desk = modal(215, 0.3, ((1, 1.0, 0.07), (2.32, 0.5, 0.04), (3.9, 0.25, 0.025)))
    crisp = high(rng.standard_normal(int(0.02 * RATE)), 4000) * decay(int(0.02 * RATE), 0.0005, 0.004)
    x = put(0.6, (0, 1.0 * thud), (0.002, 0.45 * squish), (0, 0.35 * desk), (0, 0.18 * crisp))
    l, r = pan(x, 0.0)
    save("stamp", *room(l, r, 0.45, 0.3), peak=0.85)


# ---- a pop: a round bubble, not a click

def pop() -> None:
    k = t(0.12)
    f = 330 * (1100 / 330) ** np.minimum(k / 0.03, 1.0)
    bubble = np.sin(2 * np.pi * np.cumsum(f) / RATE) * decay(len(k), 0.001, 0.035)
    octave = np.sin(2 * np.pi * np.cumsum(2 * f) / RATE) * decay(len(k), 0.001, 0.015)
    puff = low(rng.standard_normal(int(0.02 * RATE)), 1500) * decay(int(0.02 * RATE), 0.0005, 0.006)
    x = put(0.2, (0, bubble + 0.2 * octave), (0, 0.3 * puff))
    l, r = pan(x, 0.0)
    save("pop", *room(l, r, 0.2, 0.25), peak=0.65)


# ---- a gate, a latch, a pan of the scale: a wood block that settles

def clack() -> None:
    block = modal(820, 0.25, ((1, 1.0, 0.06), (2.57, 0.45, 0.025), (4.1, 0.2, 0.015), (0.5, 0.25, 0.05)))
    settle = modal(640, 0.2, ((1, 1.0, 0.04), (2.57, 0.3, 0.02)))
    x = put(0.35, (0, add(block, 0.3 * mallet(0.005, 5000))), (0.045, 0.3 * settle))
    l, r = pan(x, 0.0)
    save("clack", *room(l, r, 0.3, 0.3), peak=0.7)


# ---- yes and no: a pair

def marimba(f: float, seconds: float = 0.6) -> np.ndarray:
    bar = modal(f, seconds, ((1, 1.0, 0.28), (3.99, 0.3, 0.06), (10.6, 0.08, 0.02)))
    return add(bar, 0.12 * mallet(0.008, 2500))


def ok() -> None:
    # C6, then E6 over a soft G5: a rising major third, "yes"
    first = marimba(hz(84))
    second = marimba(hz(88)) + 0.4 * marimba(hz(79))
    l1, r1 = pan(put(0.8, (0, first)), -0.15)
    l2, r2 = pan(put(0.8, (0.085, second)), 0.15)
    save("ok", *room(l1 + l2, r1 + r2, 0.3, 0.3), peak=0.6)


def buzz() -> None:
    # C4, then A3: falling a minor third, soft and buzzy, "no"
    def note(f: float, seconds: float) -> np.ndarray:
        k = t(seconds)
        x = np.zeros_like(k)
        for cents in (-7, 7):
            ph = 2 * np.pi * f * 2 ** (cents / 1200) * k
            x += sum(np.sin(h * ph) / h for h in range(1, 16, 2))
        x = low(x, 1600)
        growl = 1 - 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 32 * k))
        return x * growl * decay(len(k), 0.006, seconds * 0.6) * np.minimum((seconds - k) / 0.02, 1)

    x = put(0.45, (0, note(hz(60), 0.13)), (0.15, 0.85 * note(hz(57), 0.2)))
    l, r = pan(x, 0.0)
    save("buzz", *room(l, r, 0.2, 0.2), peak=0.55)


# ---- air: something flies across the frame

def whoosh(name: str, seconds: float, lo: float, hi: float) -> None:
    n = int(seconds * RATE)
    k = np.arange(n) / n
    shape = np.sin(np.pi * np.minimum(k / 0.65, 1.0) * 0.5) * np.minimum((1 - k) / 0.35, 1.0)
    centre = lo + (hi - lo) * np.sin(np.pi * k) ** 1.5
    air = svf(rng.standard_normal(n), centre, q=0.9) * shape
    rumble = low(rng.standard_normal(n), 220) * shape * 0.6
    l, r = pan(air + rumble, -0.7 + 1.4 * k)
    save(name, *room(l, r, 0.3, 0.2), peak=0.6)


# ---- bells: a bud blooms, an asterisk twinkles, a fact lands

def sparkle() -> None:
    l = np.zeros(int(1.6 * RATE))
    r = np.zeros_like(l)
    notes = [96, 100, 103, 105, 108, 103, 100]   # C7 E7 G7 A7 C8 ...
    for i, m in enumerate(notes):
        at = 0.035 * i + rng.uniform(0, 0.02)
        b = put(1.6, (at, fm_bell(hz(m), 0.8, 0.25, ratio=3.01, index=0.8) * (0.8 - 0.07 * i)))
        bl, br = pan(b, rng.uniform(-0.8, 0.8))
        l += bl
        r += br
    air = put(1.6, (0, high(rng.standard_normal(int(0.4 * RATE)), 8000) * decay(int(0.4 * RATE), 0.05, 0.1) * 0.15))
    save("sparkle", *room(l + air, r + air, 0.7, 0.35), peak=0.6)


def chime(star: bool) -> None:
    # a soft C major chord, arpeggiated up: C5 E5 G5 C6
    l = np.zeros(int(2.0 * RATE))
    r = np.zeros_like(l)
    for i, m in enumerate((72, 76, 79, 84)):
        b = put(2.0, (0.06 * i, fm_bell(hz(m), 1.6, 0.6, ratio=3.5, index=1.2) * 0.7))
        bl, br = pan(b, -0.4 + 0.27 * i)
        l += bl
        r += br
    if star:
        # the asterisk: a small twinkle up high, off to the right
        for at, m in ((0.32, 98), (0.4, 105)):
            b = put(2.0, (at, fm_bell(hz(m), 0.6, 0.18, ratio=3.01, index=0.6) * 0.45))
            bl, br = pan(b, 0.6)
            l += bl
            r += br
    save("chime_star" if star else "chime", *room(l, r, 0.8, 0.35), peak=0.6)


def ding() -> None:
    # a desk bell: G6, bright, ringing
    x = put(1.4, (0, fm_bell(hz(91), 1.3, 0.45, ratio=2.76, index=2.0)), (0, 0.25 * mallet(0.004, 8000)))
    l, r = pan(x, 0.1)
    save("ding", *room(l, r, 0.6, 0.3), peak=0.55)


# ---- a switch flips on: two clicks and a little power-on blip

def switch() -> None:
    click1 = band(rng.standard_normal(int(0.008 * RATE)), 2000, 6000) * decay(int(0.008 * RATE), 0.0003, 0.0015)
    body = modal(620, 0.06, ((1, 1.0, 0.012), (2.3, 0.4, 0.006)))
    click2 = band(rng.standard_normal(int(0.008 * RATE)), 1500, 5000) * decay(int(0.008 * RATE), 0.0003, 0.002)
    k = t(0.12)
    blip = np.sin(2 * np.pi * np.cumsum(hz(79) * (1 + 0.5 * np.minimum(k / 0.06, 1))) / RATE) * decay(len(k), 0.01, 0.04)
    x = put(0.3, (0, 0.8 * click1), (0, 0.5 * body), (0.022, 0.9 * click2), (0.03, 0.12 * blip))
    l, r = pan(x, 0.0)
    save("switch", *room(l, r, 0.2, 0.22), peak=0.6)


# ---- something vanishes: a soft breath of air, a speck of glitter

def poof() -> None:
    n = int(0.5 * RATE)
    k = np.arange(n) / RATE
    sweep = 2500 * np.exp(-k / 0.12) + 250
    # a different breath in each ear, so it spreads wide
    l = svf(rng.standard_normal(n), sweep, q=0.6) * decay(n, 0.015, 0.12)
    r = svf(rng.standard_normal(n), sweep, q=0.6) * decay(n, 0.015, 0.12)
    glint = put(0.5, (0.09, fm_bell(hz(100), 0.3, 0.1, ratio=3.01, index=0.5) * 0.08))
    save("poof", *room(l + glint, r + glint, 0.35, 0.3), peak=0.65)


# ---- bars grow: a soft chord that rises and opens, and lands on a note

def rise() -> None:
    seconds = 1.0
    k = t(seconds)
    glide = 2 ** ((5 * np.minimum(k / 0.8, 1.0)) / 12)
    l = np.zeros_like(k)
    r = np.zeros_like(k)
    for m, p in ((60, -0.5), (64, 0.0), (67, 0.5)):
        for cents in (-6, 6):
            f = hz(m) * 2 ** (cents / 1200) * glide
            ph = 2 * np.pi * np.cumsum(f) / RATE
            saw = sum(np.sin(h * ph) / h for h in range(1, 12))
            sl, sr = pan(saw, p + cents / 30)
            l += sl
            r += sr
    shape = np.minimum(k / 0.6, 1.0) ** 2 * np.minimum((seconds - k) / 0.15, 1.0)
    cut = 400 + 3000 * np.minimum(k / 0.85, 1.0) ** 2
    l = svf(l * shape, cut, q=0.8)
    r = svf(r * shape, cut, q=0.8)
    land = fm_bell(hz(91), 0.8, 0.3, ratio=3.01, index=0.7) * 0.25
    l = put(1.6, (0, l), (0.82, land))
    r = put(1.6, (0, r), (0.82, land))
    save("rise", *room(l, r, 0.6, 0.3), peak=0.6)


# ---- one thing becomes another: a plucked pentatonic glissando

def pluck(f: float, seconds: float) -> np.ndarray:
    """Karplus-Strong: a plucked string."""
    n = int(seconds * RATE)
    period = int(RATE / f)
    buf = rng.uniform(-1, 1, period)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % period]
        buf[i % period] = 0.996 * 0.5 * (buf[i % period] + buf[(i + 1) % period])
    return out * decay(n, 0.001, seconds * 0.5)


def shimmer() -> None:
    l = np.zeros(int(1.8 * RATE))
    r = np.zeros_like(l)
    for i in range(10):
        m = step_note(72, i)
        p = put(1.8, (0.045 * i, pluck(hz(m), 0.9) * 0.6))
        pl, pr = pan(p, -0.7 + 1.4 * i / 9)
        l += pl
        r += pr
    save("shimmer", *room(l, r, 0.7, 0.35), peak=0.6)


def make_all() -> None:
    dots()
    papers()
    strike()
    stamp()
    pop()
    clack()
    ok()
    buzz()
    whoosh("whoosh", 0.55, 350, 2600)
    whoosh("swish", 0.32, 900, 4200)
    sparkle()
    chime(False)
    chime(True)
    ding()
    switch()
    poof()
    rise()
    shimmer()


if __name__ == "__main__":
    make_all()

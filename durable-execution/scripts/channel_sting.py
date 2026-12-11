#!/usr/bin/env python3
"""Takes for the Miku Teach Tech channel intro's sound: 3.5 s stings for the
owner to pick from (2026-12-09).

Every take plays the same motif, "Mi-ku · Teach · Tech" (D5 E5 A5 F#5:
short, short, long, held), timed to the intro's picture: stardust gathers
for 0.9 s under a soft rising swell (the chapter transitions' swell, so the
channel and its films share a sound), the wordmark locks in on the first
note at 0.9 s, and the last note holds under the logo until it fades.
The takes differ in arrangement and timbre, not in melody. Nothing is
bell-like or metallic: integer harmonics only, and a smooth noise wash
for space instead of a comb-filter room.

Writes review/channel/sting/<take>.wav, audition.wav (all of them, 1.5 s
apart) and README.txt.
Run: ../../papers/projects/hd-intro/scripts/py.sh scripts/channel_sting.py
"""
import os

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

from sound_design import ROOT, SR, audition, trans_reverse
import sound_synth as ss

N = int(3.5 * SR)
T = np.arange(N) / SR
LOCK = 0.9  # the wordmark locks in here
# the motif: (start s, midi note, length s); "Mi-ku · Teach · Tech"
MOTIF = [(LOCK, 74, 0.18), (LOCK + 0.18, 76, 0.18), (LOCK + 0.36, 81, 0.36), (LOCK + 0.72, 78, 1.9)]
# the chord under "Tech": D major add 9
CHORD = [50, 57, 62, 66, 69, 76]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lowpass(x, f):
    return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)


def place(out, x, at, gain=1.0):
    i = int(at * SR)
    n = min(len(x), len(out) - i)
    out[i : i + n] += gain * x[:n]


def env(n, attack, tau):
    k = np.arange(n) / SR
    return np.minimum(k / attack, 1) * np.exp(-k / tau)


def tail(x, fade=0.4):
    k = int(fade * SR)
    x[-k:] *= np.linspace(1, 0, k) ** 2
    return x


def wash(x, seconds=1.4, dark=4000, mix=0.3, seed=1):
    """Space without metal: a decaying, darkened noise impulse."""
    k = np.arange(int(seconds * SR)) / SR
    ir = lowpass(np.random.default_rng(seed).standard_normal(len(k)), dark) * np.exp(-k / (seconds / 5))
    wet = fftconvolve(x, ir)[: len(x)]
    wet *= np.abs(x).max() / (np.abs(wet).max() + 1e-12)
    return (1 - mix) * x + mix * wet


def swell():
    """The chapter transitions' reverse swell, peaking as the wordmark locks."""
    s = np.zeros(N)
    place(s, trans_reverse(), LOCK - 0.45)
    return s / (np.abs(s).max() + 1e-12)


def unit(x):
    return x / (np.abs(x).max() + 1e-12)


# ---- voices


def epiano(m, length, bright=1.0):
    """A soft electric piano: sine with a little 2nd and 3rd harmonic,
    gentle tremolo. Integer harmonics, so it never rings like a bell."""
    n = int((length + 1.2) * SR)
    k = np.arange(n) / SR
    f = hz(m)
    x = np.sin(2 * np.pi * f * k)
    x += 0.35 * bright * np.sin(2 * np.pi * 2 * f * k) * np.exp(-k / 0.25)
    x += 0.08 * bright * np.sin(2 * np.pi * 3 * f * k) * np.exp(-k / 0.12)
    x *= 1 + 0.08 * np.sin(2 * np.pi * 4.5 * k)
    e = env(n, 0.004, 0.9)
    e[int(length * SR) :] *= np.exp(-np.arange(n - int(length * SR)) / (0.25 * SR))
    return x * e


def saw(f, n, detune_cents=0.0, seed=0):
    phase = np.random.default_rng(seed).uniform()
    ff = f * 2 ** (detune_cents / 1200)
    return 2 * np.mod(phase + ff * np.arange(n) / SR, 1.0) - 1


def pad(notes, start, length, open_from=500, open_to=2400, attack=0.35):
    """Detuned saws through a filter that opens slowly."""
    n = int((length + 1.0) * SR)
    x = np.zeros(n)
    for j, m in enumerate(notes):
        for d in (-7, 0, 7):
            x += saw(hz(m), n, d, seed=j * 31 + d + 10)
    k = np.arange(n) / SR
    cut = open_from + (open_to - open_from) * (1 - np.exp(-k / 0.6))
    x = ss.svf(x, cut, q=0.7, mode="lp")
    e = np.minimum(k / attack, 1) * np.where(k < length, 1.0, np.exp(-(k - length) / 0.35))
    out = np.zeros(N)
    place(out, x * e, start)
    return out


def pluck(m, length, cutoff=2600):
    """A soft synth pluck: a saw whose filter closes fast."""
    n = int((length + 0.8) * SR)
    k = np.arange(n) / SR
    x = saw(hz(m), n) + 0.5 * saw(hz(m), n, 6, seed=1)
    x = ss.svf(x, 500 + cutoff * np.exp(-k / 0.09), q=0.8, mode="lp")
    return x * env(n, 0.003, 0.35 if length < 0.5 else 0.8)


def pulse(m, length, width=0.25):
    """A soft chip voice: a pulse wave, lowpassed so it stays round."""
    n = int((length + 0.3) * SR)
    k = np.arange(n) / SR
    x = np.where(np.mod(hz(m) * k, 1.0) < width, 1.0, -1.0)
    x = lowpass(x, 2200)
    e = np.minimum(k / 0.004, 1) * np.where(k < length, 1.0, np.exp(-(k - length) / 0.08))
    return x * e


def flute(m, length):
    """A breathy sine: the tone plus a little noise at its pitch."""
    n = int((length + 0.6) * SR)
    k = np.arange(n) / SR
    f = hz(m) * (1 + 0.004 * np.sin(2 * np.pi * 5 * k) * np.minimum(k / 0.4, 1))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    breath = ss.svf(np.random.default_rng(m).standard_normal(n), np.full(n, hz(m)), q=4, mode="bp")
    x = x + 0.15 * unit(breath)
    e = np.minimum(k / 0.06, 1) * np.where(k < length, 1.0, np.exp(-(k - length) / 0.25))
    return x * e


def sub(m, start, length):
    n = int((length + 0.5) * SR)
    x = np.sin(2 * np.pi * hz(m) * np.arange(n) / SR) * env(n, 0.01, length * 0.8)
    out = np.zeros(N)
    place(out, x, start)
    return out


def kick():
    n = int(0.35 * SR)
    k = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(45 + 75 * np.exp(-k / 0.03)) / SR) * env(n, 0.002, 0.12)


def clap(seed=0):
    """A soft clap: three quick bursts of band-passed noise."""
    rng = np.random.default_rng(seed)
    n = int(0.25 * SR)
    x = np.zeros(n)
    for j, at in enumerate((0.0, 0.011, 0.022)):
        place_n = int(at * SR)
        burst = rng.standard_normal(n - place_n) * env(n - place_n, 0.001, 0.012 if j < 2 else 0.07)
        x[place_n:] += burst
    return sosfilt(butter(2, [900, 2600], btype="band", fs=SR, output="sos"), x)


def motif(voice, **kw):
    out = np.zeros(N)
    for at, m, length in MOTIF:
        place(out, voice(m, length, **kw), at)
    return out


# ---- the takes


def s1_warm_keys():
    """S1 warm keys: the swell, the motif on a soft electric piano, a warm
    pad and a low D blooming under "Tech". Calm and friendly."""
    x = 0.35 * swell()
    x += 0.55 * unit(motif(epiano))
    x += 0.22 * unit(pad(CHORD[1:], LOCK + 0.72, 1.9, open_to=1800))
    x += 0.30 * unit(sub(38, LOCK + 0.72, 2.0))
    return tail(wash(unit(x), seconds=1.6, mix=0.3))


def s2_lofi():
    """S2 lo-fi: the swell, then the motif on soft synth plucks over a kick,
    a soft clap on "Tech", a round bass and a dusty, slightly wobbly pad.
    Close to the film's chill background music."""
    x = 0.3 * swell()
    lead = motif(pluck)
    wobble = np.interp(np.arange(N) + 18 * np.sin(2 * np.pi * 0.7 * T), np.arange(N), lead)  # a little tape wobble
    x += 0.5 * unit(wobble)
    beat = np.zeros(N)
    place(beat, kick(), LOCK)
    place(beat, kick(), LOCK + 0.72)
    place(beat, 0.5 * unit(clap()), LOCK + 0.72)
    x += 0.4 * unit(beat)
    x += 0.18 * unit(lowpass(pad(CHORD[1:], LOCK, 2.6, open_from=400, open_to=1400), 3000))
    x += 0.3 * unit(sub(38, LOCK, 2.6))
    return tail(wash(unit(x), seconds=1.0, dark=3000, mix=0.22))


def s3_bloom():
    """S3 bloom: cinematic. A wide pad blooms from the swell as its filter
    opens, the motif floats on a breathy flute-like tone above it, and a
    deep low D swells under the logo."""
    x = 0.3 * swell()
    x += 0.35 * unit(pad(CHORD, LOCK - 0.2, 2.6, open_from=300, open_to=3000, attack=0.6))
    x += 0.45 * unit(motif(flute))
    x += 0.3 * unit(sub(26, LOCK, 2.6))
    return tail(wash(unit(x), seconds=2.0, dark=3500, mix=0.38), fade=0.6)


def s4_kawaii():
    """S4 kawaii: playful. A quick rising run (D F# A D) into the motif on a
    soft, round chip voice, a bouncy bass, and a little upward "pop" as the
    logo lands."""
    x = 0.25 * swell()
    run = np.zeros(N)
    for j, m in enumerate((62, 66, 69, 74)):
        place(run, pulse(m, 0.06, width=0.5), LOCK - 0.28 + 0.07 * j, 0.6)
    x += 0.35 * unit(run)
    x += 0.5 * unit(motif(pulse))
    bass = np.zeros(N)
    for at, m in ((LOCK, 38), (LOCK + 0.36, 45), (LOCK + 0.72, 42)):
        place(bass, pulse(m, 0.2, width=0.5) * 0.8, at)
    x += 0.3 * unit(lowpass(bass, 600))
    n = int(0.09 * SR)
    k = np.arange(n) / SR
    pop = np.sin(2 * np.pi * np.cumsum(300 + 900 * (k / 0.09) ** 2) / SR) * np.sin(np.pi * k / 0.09)
    pops = np.zeros(N)
    place(pops, pop, LOCK + 0.72)
    x += 0.25 * unit(pops)
    return tail(wash(unit(x), seconds=0.9, dark=4500, mix=0.2))


def s5_synthpop():
    """S5 synth-pop: energetic. Four-on-the-floor kick at 125 bpm from the
    lock, a pumping chord, a bass, and the motif on a bright-but-filtered
    lead; it ends on one chord stab and lets go."""
    beat_s = 60 / 125
    x = 0.25 * swell()
    beat = np.zeros(N)
    pump = np.ones(N)
    for j in range(5):
        at = LOCK + j * beat_s
        place(beat, kick(), at)
        i = int(at * SR)
        k = np.arange(N - i) / SR
        pump[i:] = np.minimum(pump[i:], 1 - 0.6 * np.exp(-k / 0.08))
        if j % 2 == 1:
            place(beat, 0.5 * unit(clap(j)), at)
    x += 0.4 * unit(beat)
    chords = pad(CHORD[1:], LOCK, 4 * beat_s, open_from=900, open_to=2600, attack=0.02) * pump
    x += 0.22 * unit(chords)
    x += 0.3 * unit(sub(38, LOCK, 4 * beat_s))
    x += 0.5 * unit(motif(pluck, cutoff=4200))
    return tail(wash(unit(x), seconds=1.0, dark=5000, mix=0.18))


# ---- round 2: the owner liked S1 and S5, so these blend them: S1's soft
# electric piano and warmth, S5's groove and lift.


def groove(start, beats, kick_gain=1.0, clap_gain=0.5, depth=0.6, open_to=2600):
    """S5's engine from `start`: four-on-the-floor kick at 125 bpm, a soft
    clap on the off beats, a chord pumping against the kick, and a bass."""
    beat_s = 60 / 125
    beat = np.zeros(N)
    pump = np.ones(N)
    for j in range(beats + 1):
        at = start + j * beat_s
        place(beat, kick_gain * kick(), at)
        i = int(at * SR)
        k = np.arange(N - i) / SR
        pump[i:] = np.minimum(pump[i:], 1 - depth * np.exp(-k / 0.08))
        if j % 2 == 1:
            place(beat, clap_gain * unit(clap(j)), at)
    length = max(LOCK + beats * beat_s - start, 0.5)
    chords = pad(CHORD[1:], start, length, open_from=900, open_to=open_to, attack=0.02) * pump
    return unit(beat), unit(chords), unit(sub(38, start, length))


def m1_keys_pop():
    """M1 keys pop: S5's groove, but the motif on S1's electric piano."""
    beat, chords, bass = groove(LOCK, 4)
    x = 0.25 * swell() + 0.4 * beat + 0.2 * chords + 0.3 * bass
    x += 0.55 * unit(motif(epiano, bright=1.4))
    return tail(wash(unit(x), seconds=1.0, dark=5000, mix=0.2))


def m2_warm_pulse():
    """M2 warm pulse: S1 as it was, with a soft kick on each beat and the
    pad pumping gently under it; halfway between the two."""
    beat, chords, bass = groove(LOCK, 4, kick_gain=0.6, clap_gain=0.0, depth=0.35, open_to=1800)
    x = 0.35 * swell() + 0.25 * beat + 0.18 * chords + 0.3 * bass
    x += 0.55 * unit(motif(epiano))
    return tail(wash(unit(x), seconds=1.4, mix=0.28))


def m3_lift():
    """M3 lift: starts as S1 (keys alone on "Mi-ku · Teach"), and S5's
    groove drops in on "Tech" for the logo."""
    tech = MOTIF[3][0]
    beat, chords, bass = groove(tech, 3)
    x = 0.35 * swell() + 0.4 * beat + 0.2 * chords + 0.3 * bass
    x += 0.55 * unit(motif(epiano, bright=1.2))
    return tail(wash(unit(x), seconds=1.2, dark=4500, mix=0.24))


def m4_pop_warm():
    """M4 warm pop: S5, softened: darker lead, warmer chords, gentler kick,
    and S1's low bloom under the end."""
    beat, chords, bass = groove(LOCK, 4, kick_gain=0.75, clap_gain=0.35, depth=0.5, open_to=1900)
    x = 0.3 * swell() + 0.35 * beat + 0.22 * chords + 0.3 * bass
    x += 0.5 * unit(motif(pluck, cutoff=2400))
    x += 0.18 * unit(pad(CHORD[1:], LOCK + 0.72, 1.9, open_to=1600))
    return tail(wash(unit(x), seconds=1.2, dark=4000, mix=0.25))


ROUND2 = {
    "S1-warm-keys": s1_warm_keys,
    "S5-synth-pop": s5_synthpop,
    "M1-keys-pop": m1_keys_pop,
    "M2-warm-pulse": m2_warm_pulse,
    "M3-lift": m3_lift,
    "M4-warm-pop": m4_pop_warm,
}


TAKES = {
    "S1-warm-keys": s1_warm_keys,
    "S2-lofi": s2_lofi,
    "S3-bloom": s3_bloom,
    "S4-kawaii": s4_kawaii,
    "S5-synth-pop": s5_synthpop,
}

if __name__ == "__main__":
    from sound_design import read, write

    for folder, takes in (("review/channel/sting", TAKES), ("review/channel/sting/round2", ROUND2)):
        folder = os.path.join(ROOT, folder)
        audition(folder, takes)
        # audition() levels like a sound effect; a sting is music, so +7 dB
        # brings it near the film's loudness for listening
        for name in os.listdir(folder):
            if name.endswith(".wav"):
                path = os.path.join(folder, name)
                write(path, read(path) * 10 ** (7 / 20))
    # the first round's takes go with the five intro candidates
    # (channel/src/intro.hd); they keep their listening level
    out = os.path.join(ROOT, "../channel/assets/audio")
    os.makedirs(out, exist_ok=True)
    for label in TAKES:
        write(os.path.join(out, f"{label}.wav"), read(os.path.join(ROOT, "review/channel/sting", f"{label}.wav")))

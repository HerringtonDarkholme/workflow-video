#!/usr/bin/env python3
"""Record the cold open (el-001 to el-003) phrase by phrase, for emotion.

    ../../papers/projects/hd-intro/scripts/py.sh scripts/hook_voice.py synth   # takes
    ../../papers/projects/hd-intro/scripts/py.sh scripts/hook_voice.py build   # pick, shape, align
    hd run censor                                                               # then the bleep

The owner's note of 2026-12-17: the opening voice was too uniform to hook.
A whole unit read as one chunk comes out in one even register, so here each
phrase is its own generation, with the same model, reference and sampling
as the series voice (channel/voice/reference.json): only the seed differs
between takes. Every phrase gets TAKES takes; the pick is the take whose
pitch moves most for a lively phrase, or least for a deadpan one, among
takes of a sane length. Then each phrase is shaped by its row of DELIVERY:
pitch (semitones, by resampling, so small), tempo, gain, and the pause
after it. That gives the hook its contrast: a hushed "if you believe the
hype", a shouted "Rust!", a deadpan aside, a low "serious" against a high
"weeb".

The words are the manuscript's, so each unit keeps its key and its
captions; `say` only changes what the model is asked to read (stress
marks, respellings). The result is written as a nippo recording
(speech/<key>.wav and .json) with word times from Qwen3-ForcedAligner,
like tts.py align. Picks and their scores are in tmp/hook-voice/picks.json.

**Superseded on 2026-12-17 by `retime`.** The owner heard that phrase-level
takes don't hold the voice: each phrase sounds like a different speaker
(Qwen3-TTS Base re-clones per generation, and the resampled pitch moves the
formants). `retime` keeps each unit's single original take, the series
voice, and changes only what doesn't touch timbre: the pauses between
phrases, a little tempo (atempo keeps pitch), and loudness.

    ../../papers/projects/hd-intro/scripts/py.sh scripts/hook_voice.py retime
"""

from difflib import SequenceMatcher
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import wave

import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT.parent / "channel/scripts"))
import tts  # noqa: E402

WORK = ROOT / "tmp/hook-voice"
TAKES = 5
RATE = 24000

# (unit, words as written, what the model reads, mood, semitones, tempo, gain dB, pause after s)
# mood: "lively" picks the take with the widest pitch movement, "flat" the narrowest.
DELIVERY = [
    ("el-001", "You may have heard this one.", "You may have heard this one...", "flat", -1.0, 0.95, -2.0, 0.3),
    ("el-001", "Bun is fast.", "Bun is fast!", "lively", 1.2, 1.06, 1.5, 0.18),
    ("el-001", "And Bun has a TypeScript web framework that apparently beats Go.", "And Bun has a TypeScript web framework, that apparently... beats Go.", "lively", 0.6, 1.05, 0.0, 0.1),
    ("el-001", "Beats Java.", "Beats Java!", "lively", 1.5, 1.08, 2.0, 0.25),
    ("el-001", "And, if you believe the hype,", "And, if you believe the hype,", "flat", -1.8, 0.92, -4.5, 0.06),
    ("el-001", "even beats Rust.", "even beats Rust.", "lively", 0.6, 1.0, 0.0, 0.1),
    ("el-001", "Rust!", "Rust?!", "lively", 3.5, 1.0, 4.5, 0.45),
    ("el-001", "The language everything gets rewritten in when it needs to be fast.", "The language everything gets rewritten in, when it needs to be fast.", "flat", -1.2, 1.1, -2.0, 0.45),
    ("el-002", "So you actually go look it up.", "So you actually go look it up.", "lively", 0.4, 1.06, 0.0, 0.2),
    ("el-002", "The name sounds like an anime heroine.", "The name sounds like... an anime heroine!", "lively", 1.2, 1.05, 1.0, 0.15),
    ("el-002", "The landing page is a painted anime valley.", "The landing page is a painted anime valley.", "lively", 0.6, 1.07, 0.0, 0.12),
    ("el-002", "There's a fox girl.", "There's a fox girl.", "flat", -1.0, 0.95, 0.0, 0.28),
    ("el-002", "The docs read like a visual novel.", "The docs read like a visual novel!", "lively", 1.0, 1.07, 1.0, 0.3),
    ("el-002", "And yes, Elysia is also a character in miHoYo's Honkai Impact.", "And yes. Elysia is also a character in Mee-hoyo's Honkai Impact.", "lively", 0.5, 1.0, 0.5, 0.25),
    ("el-002", "At this point you're double-checking that you didn't open a gacha game by mistake.", "At this point, you're double-checking that you didn't open a gacha game by mistake!", "lively", 1.0, 1.1, 1.0, 0.45),
    ("el-003", "So what are we looking at here?", "So... what are we looking at here?", "lively", 0.0, 1.0, 0.0, 0.3),
    ("el-003", "A serious web framework,", "A serious... web framework,", "flat", -2.2, 0.9, -1.5, 0.25),
    ("el-003", "or a weeb framework?", "or a weeb framework?!", "lively", 3.0, 1.03, 3.0, 0.45),
]
LEAD = 0.12


def run(args: list[str]) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def take_path(say: str, k: int) -> Path:
    h = hashlib.sha256(json.dumps([tts.REF["model"], tts.REF["referenceSha256"], say, k, tts.REF["sampling"]]).encode()).hexdigest()[:16]
    return WORK / "takes" / f"{h}-{k}.wav"


def synth() -> None:
    import mlx.core as mx
    from mlx_audio.audio_io import write
    from mlx_audio.tts.utils import load_model

    (WORK / "takes").mkdir(parents=True, exist_ok=True)
    model = None
    settings = {k: v for k, v in tts.REF["sampling"].items() if k != "seed"}
    for uid, words, say, *_ in DELIVERY:
        said = tts.tts_text(say)
        for k in range(TAKES):
            out = take_path(said, k)
            if out.exists():
                continue
            if model is None:
                model = load_model(tts.REF["model"])
            mx.random.seed(tts.REF["sampling"]["seed"] + 7919 * k)
            results = list(model.generate(
                text=said,
                ref_audio=str(tts.CHANNEL / tts.REF["referenceAudio"]),
                ref_text=tts.REF["referenceText"],
                lang_code=tts.REF["language"],
                verbose=False,
                **settings,
            ))
            write(out, np.asarray(results[0].audio), results[0].sample_rate, format="wav")
            print(f"take {uid} {k} {words[:40]}", flush=True)


def read(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0


def trim(x: np.ndarray) -> np.ndarray:
    """Cut leading and trailing silence (below -45 dBFS in 10 ms frames)."""
    hop = RATE // 100
    frames = [np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)]
    loud = [i for i, r in enumerate(frames) if r > 10 ** (-45 / 20)]
    if not loud:
        return x
    return x[max(0, loud[0] * hop - 240): min(len(x), (loud[-1] + 1) * hop + 960)]


def pitch_track(x: np.ndarray) -> np.ndarray:
    """Voiced pitch in semitones (re 100 Hz), by normalized autocorrelation in 40 ms frames."""
    win, hop = int(0.04 * RATE), int(0.01 * RATE)
    lo, hi = RATE // 450, RATE // 90
    out = []
    for i in range(0, len(x) - win, hop):
        f = x[i:i + win] - np.mean(x[i:i + win])
        e = np.dot(f, f)
        if e < win * 1e-5:
            continue
        ac = np.correlate(f, f, "full")[win - 1:]
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] / e > 0.45:
            out.append(12 * np.log2(RATE / lag / 100))
    return np.array(out)


def score(x: np.ndarray) -> dict:
    p = pitch_track(x)
    if len(p) < 5:
        return {"range": 0.0, "std": 0.0, "voiced": len(p)}
    return {"range": float(np.percentile(p, 95) - np.percentile(p, 5)), "std": float(np.std(p)), "voiced": int(len(p))}


def shape(src: Path, dest: Path, semis: float, tempo: float, gain: float) -> None:
    """Pitch by resampling (asetrate) and tempo by atempo, so `tempo` stays the net speed."""
    ratio = 2 ** (semis / 12)
    af = f"asetrate={int(RATE * ratio)},aresample={RATE},atempo={tempo / ratio:.5f},volume={gain}dB"
    run(["-i", str(src), "-af", af, "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(dest)])


def write_wav(path: Path, x: np.ndarray) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def align_record(model, spoken: str, said: str, wav: Path, seconds: float) -> dict:
    items = [(it.text, float(it.start_time), float(it.end_time)) for it in model.generate(audio=str(wav), text=said, language="English")]
    a_chars, a_item = [], []
    for idx, (t, _, _) in enumerate(items):
        for ch in tts.norm(t):
            a_chars.append(ch)
            a_item.append(idx)
    words = spoken.split()
    w_chars, w_word = [], []
    for wi, w in enumerate(words):
        for ch in tts.norm(w):
            w_chars.append(ch)
            w_word.append(wi)
    sm = SequenceMatcher(None, "".join(w_chars), "".join(a_chars), autojunk=False)
    mapping = {}
    for b in sm.get_matching_blocks():
        for o in range(b.size):
            mapping[b.a + o] = b.b + o
    spans: list = [None] * len(words)
    for ci, wi in enumerate(w_word):
        if ci in mapping:
            _, s, e = items[a_item[mapping[ci]]]
            spans[wi] = [s, e] if spans[wi] is None else [min(spans[wi][0], s), max(spans[wi][1], e)]
    for wi in range(len(words)):
        if spans[wi] is None:
            prev = next((spans[j][1] for j in range(wi - 1, -1, -1) if spans[j]), LEAD)
            nxt = next((spans[j][0] for j in range(wi + 1, len(words)) if spans[j]), seconds - 0.45)
            spans[wi] = [prev, max(prev + 0.05, (prev + nxt) / 2)]
    timed, last = [], 0.0
    for w, (s, e) in zip(words, spans):
        s = max(s, last)
        e = max(e, s + 0.04)
        timed.append({"text": w, "start": round(s, 3), "end": round(e, 3), "confidence": 1.0})
        last = s
    return {"voice": tts.VOICE, "text": spoken, "seconds": round(seconds, 3), "words": timed, "timing": "qwen3-forced-aligner-0.6b", "match": round(sm.ratio(), 3)}


def build() -> None:
    from mlx_audio.stt import load

    units = {u["id"]: u for u in json.loads(tts.UNITS.read_text())}
    picks, shaped = {}, {}
    (WORK / "shaped").mkdir(parents=True, exist_ok=True)
    for n, (uid, words, say, mood, semis, tempo, gain, pause) in enumerate(DELIVERY):
        said = tts.tts_text(say)
        takes = []
        for k in range(TAKES):
            x = trim(read(take_path(said, k)))
            takes.append((k, len(x) / RATE, score(x)))
        # Sane length: within 25% of the median take (drops rambling or clipped takes).
        med = float(np.median([d for _, d, _ in takes]))
        sane = [t for t in takes if abs(t[1] - med) <= 0.25 * med] or takes
        key = (lambda t: t[2]["range"] + 2 * t[2]["std"]) if mood == "lively" else (lambda t: -(t[2]["range"] + 2 * t[2]["std"]))
        k, d, s = max(sane, key=key)
        override = PICKS.get(n)
        if override is not None:
            k, d, s = takes[override]
        trimmed = WORK / "shaped" / f"{n:02d}-raw.wav"
        write_wav(trimmed, trim(read(take_path(said, k))))
        out = WORK / "shaped" / f"{n:02d}.wav"
        shape(trimmed, out, semis, tempo, gain)
        shaped.setdefault(uid, []).append((out, pause))
        picks[f"{n:02d} {uid} {words}"] = {"take": k, "seconds": round(d, 2), **{a: round(b, 2) for a, b in s.items() if a != "voiced"}, "all": [(t[0], round(t[1], 2), round(t[2]["range"], 1)) for t in takes]}
    (WORK / "picks.json").write_text(json.dumps(picks, indent=1))
    model = load(tts.ALIGNER)
    for uid, parts in shaped.items():
        u = units[uid]
        pieces = [np.zeros(int(LEAD * RATE))]
        for path, pause in parts:
            pieces += [read(path), np.zeros(int(pause * RATE))]
        x = np.concatenate(pieces)
        wav = tts.SPEECH / f"{u['key']}.wav"
        write_wav(wav, x)
        said = " ".join(tts.tts_text(d[2]) for d in DELIVERY if d[0] == uid)
        record = align_record(model, u["text"], said, wav, len(x) / RATE)
        (tts.SPEECH / f"{u['key']}.json").write_text(json.dumps(record, indent=1))
        # `hd run censor` bleeps from the clean copy, so refresh it.
        clean = tts.CACHE / f"{uid}-uncensored.wav"
        if clean.exists():
            clean.unlink()
        print(f"built {uid} {len(x) / RATE:.1f}s match {record['match']}", flush=True)


# Per phrase of DELIVERY, for `retime`: (tempo, gain dB, pause after s).
# No pitch: the take's own intonation stays.
RETIME = [
    (0.97, -1.0, 0.35),  # You may have heard this one.
    (1.00, 1.0, 0.20),   # Bun is fast.
    (1.02, 0.0, 0.12),   # ... apparently beats Go.
    (1.04, 1.5, 0.30),   # Beats Java.
    (0.95, -3.5, 0.10),  # And, if you believe the hype,
    (1.00, 0.0, 0.15),   # even beats Rust.
    (1.00, 3.0, 0.30),   # Rust!
    (1.08, -2.0, 0.30),  # The language everything gets rewritten in.
    (1.04, 0.0, 0.25),   # So you actually go look it up.
    (1.02, 0.5, 0.20),   # The name sounds like an anime heroine.
    (1.04, 0.0, 0.35),   # The landing page is a painted anime valley.
    (0.97, 0.0, 0.30),   # There's a fox girl.
    (1.04, 0.5, 0.40),   # The docs read like a visual novel.
    (1.00, 0.5, 0.30),   # And yes, Elysia is also a character in ...
    (1.05, 0.0, 0.45),   # At this point you're double-checking ...
    (1.00, 0.0, 0.35),   # So what are we looking at here?
    (0.95, -1.5, 0.30),  # A serious web framework,
    (1.00, 2.5, 0.45),   # or a weeb framework?
]
BEFORE = WORK / "before"
# The original single take of each unit, by its key before the 2026-12-17
# trims (the units' text, and so their keys, changed with them).
ORIG = {"el-001": "21da02115fba34fb", "el-002": "d131f71e01a46994", "el-003": "2afaa022663adca1"}
# Words left out of a phrase of DELIVERY, (from its start, from its end):
# the owner's trims of 2026-12-17, cut from the take instead of re-recorded
# so the voice stays one take. "...rewritten in [when it needs to be fast]."
# and "[At this point] you're double-checking ...".
DROP = {7: (0, 6), 14: (3, 0)}


def retime() -> None:
    """Cut each unit's original take at phrase boundaries (aligned word
    times) and rejoin it with designed pauses, tempo and gain."""
    from mlx_audio.stt import load

    units = {u["id"]: u for u in json.loads(tts.UNITS.read_text())}
    (WORK / "retimed").mkdir(parents=True, exist_ok=True)
    model = load(tts.ALIGNER)
    for uid in ["el-001", "el-002", "el-003"]:
        u = units[uid]
        src = BEFORE / (f"{uid}-uncensored.wav" if uid == "el-002" else f"{ORIG[uid]}.wav")
        words = json.loads((BEFORE / f"{ORIG[uid]}.json").read_text())["words"]
        x = read(src)
        rows = [(n, d) for n, d in enumerate(DELIVERY) if d[0] == uid]
        first = 0
        pieces = [np.zeros(int(LEAD * RATE))]
        for n, d in rows:
            count = len(d[1].split())
            last = first + count - 1
            head, tail = DROP.get(n, (0, 0))
            lo, hi = first + head, last - tail
            start = 0.0 if lo == 0 else cut(words, lo)
            end = len(x) / RATE if hi == len(words) - 1 else cut(words, hi + 1)
            piece = trim(x[int(start * RATE):int(end * RATE)])
            raw = WORK / "retimed" / f"{n:02d}-raw.wav"
            write_wav(raw, piece)
            tempo, gain, pause = RETIME[n]
            out = WORK / "retimed" / f"{n:02d}.wav"
            run(["-i", str(raw), "-af", f"atempo={tempo},volume={gain}dB,afade=t=in:d=0.006,areverse,afade=t=in:d=0.012,areverse", "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(out)])
            pieces += [read(out), np.zeros(int(pause * RATE))]
            first = last + 1
        assert first == len(words), (uid, first, len(words))
        y = np.concatenate(pieces)
        wav = tts.SPEECH / f"{u['key']}.wav"
        write_wav(wav, y)
        said = tts.tts_text(u["text"])
        record = align_record(model, u["text"], said, wav, len(y) / RATE)
        (tts.SPEECH / f"{u['key']}.json").write_text(json.dumps(record, indent=1))
        clean = tts.CACHE / f"{uid}-uncensored.wav"
        if clean.exists():
            clean.unlink()
        print(f"retimed {uid} {len(x) / RATE:.1f}s -> {len(y) / RATE:.1f}s match {record['match']}", flush=True)


def cut(words: list, i: int) -> float:
    """Where to cut before word `i`: the middle of the gap before it, or
    just before it when there is no gap."""
    prev_end, start = words[i - 1]["end"], words[i]["start"]
    return (prev_end + start) / 2 if start - prev_end > 0.08 else max(prev_end, start - 0.02)


## Hand picks after listening: phrase index → take, replacing the automatic pick.
PICKS: dict[int, int] = {}

if __name__ == "__main__":
    {"synth": synth, "build": build, "retime": retime}[sys.argv[1]]()

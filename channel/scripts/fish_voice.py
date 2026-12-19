#!/usr/bin/env python3
"""Narrate a video with Fish Audio S2 Pro (4-bit MLX), cloning the series Miku
reference, as the video's voiceover/delivery.json directs. Run from a video's
folder; the skill is .agents/skills/fish-voice/SKILL.md.

    P=../../papers/projects/hd-intro/scripts/py.sh
    W="$P -P ../channel/scripts/watchdog.py --"
    python3 -I ../channel/scripts/fish_voice.py check                 # validate delivery.json, no model
    $W $P -P ../channel/scripts/fish_voice.py synth [el-0NN …]         # Fish → tmp/fish-cache/
    $P -P ../channel/scripts/fish_voice.py preview [el-0NN …]          # → tmp/voice-preview/, for listening
    $W $P -P ../channel/scripts/fish_voice.py transcribe [el-0NN …]    # Whisper word check
    $W $P -P ../channel/scripts/fish_voice.py align [el-0NN …]         # forced aligner → speech/

Use py.sh with -P, not -I: py.sh passes the packages through PYTHONPATH,
which -I ignores. `check` needs no packages. Each command loads at most one
model, once, so Fish, Whisper and the aligner are never in memory together.

delivery.json:

    {
     "sampling": {"temperature": 0.9, "top_p": 0.9, "top_k": 30, "seed": 50},
     "instruct": "Miku, the narrator: bright, friendly, casual.",   # optional: the base voice
     "align_skip": ["el-001"],            # optional: speech/ kept unless named
     "tempo": {"el-002": 1.15},           # optional: atempo per unit (pitch kept), 0.8-1.3
     "units": {
      "el-001": [
       {"text": "[excited tone] You may have heard this one.", "instruct": "Playful and teasing."},
       {"text": "Bun is [emphasis] fast.", "instruct": "Playful and teasing."},
       {"text": "[laughing tone] Nice try.", "mood": "Laughing at the attacker."}
      ]
     }
    }

synth: one running conversation per unit, as in Fish's long-form loop. Each
sentence is its own generation step with its own style instruction (the system
prompt is rebuilt per sentence); earlier sentences' text and audio stay in
context. Pieces are joined exactly as generated. Each unit is seeded at its
start, and its take is cached by its inputs: model, reference, sampling, and
each sentence's text and instruct.

A sentence's instruct is its "instruct", or else the file's base "instruct"
followed by the sentence's "mood", if any.

tempo speeds a unit up (or slows it) when it is padded, with ffmpeg's atempo,
which keeps the pitch: the shaping the owner allows besides cuts and gain.
It doesn't change the take, so it needs no new synth.

--delivery FILE (before the command's units) reads another delivery file,
for trials; its previews go to tmp/voice-preview/<file name>/.

--units FILE reads the units from FILE instead of voiceover/units.json: a
video's shorts' new lines (tmp/shorts-new-lines.json, from tasks/shorts.hd),
with their own --delivery file.

The words Fish reads are tts_text() of each sentence (the video's
voiceover/respell.json, then the channel's list); tags pass through. Captions
and the recording's key keep the manuscript's words.

align: the take padded like tts.py's assemble() (0.12 s lead, 0.45 s tail),
as 24 kHz mono 16-bit PCM, timed by Qwen3-ForcedAligner, written as
speech/<key>.wav and .json in tts.py's record format with "voice":
"fish-s2-pro-miku". The first write copies speech/ to speech-qwen-backup/.
"""

from difflib import SequenceMatcher
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tts  # noqa: E402

ROOT = tts.ROOT
MODEL = Path(os.environ.get("FISH_MODEL", Path.home() / "models/fishaudio-s2-pro-mlx-4bit"))
VOICE = "fish-s2-pro-miku"
DELIVERY = ROOT / "voiceover/delivery.json"
if "--delivery" in sys.argv:
    _i = sys.argv.index("--delivery")
    DELIVERY = Path(sys.argv[_i + 1]).resolve()
    del sys.argv[_i:_i + 2]
# --units FILE: record the units in FILE (a video's shorts' new lines, from
# its tasks/shorts.hd) instead of voiceover/units.json.
UNITS = tts.UNITS
if "--units" in sys.argv:
    _i = sys.argv.index("--units")
    UNITS = Path(sys.argv[_i + 1]).resolve()
    del sys.argv[_i:_i + 2]
CACHE = ROOT / "tmp/fish-cache"
PREVIEW = ROOT / "tmp/voice-preview"
if DELIVERY != ROOT / "voiceover/delivery.json":
    PREVIEW = PREVIEW / DELIVERY.stem
WORK = ROOT / "tmp/fish-work"
SPEECH = ROOT / "speech"
BACKUP = ROOT / "speech-qwen-backup"
REF_AUDIO = tts.CHANNEL / tts.REF["referenceAudio"]
RATE = 24000
LEAD, TAIL, GAP = 0.12, 0.45, 0.8
MAX_TOKENS = 1024
WHISPER = "mlx-community/whisper-large-v3-turbo"
TAG = re.compile(r"\[([^\]]+)\]")
EMOTIONS = ["excited tone", "laughing tone", "shocked", "serious tone", "confident tone", "playful tone", "warm tone"]


# ---- delivery.json and the manuscript ----------------------------------------

def load() -> dict:
    if not DELIVERY.exists():
        sys.exit(f"no {DELIVERY.relative_to(ROOT)}: write it first (the fish-voice skill says how)")
    return json.loads(DELIVERY.read_text())


def manuscript() -> list[tuple[str, str, str]]:
    """(id, text, key) of every unit in voiceover/units.json (or --units), in order."""
    return [(uid, text, key) for _, uid, text, key in tts.units(UNITS)]


def said(entry: dict) -> str:
    """What Fish reads: the sentence, tags kept, respelled."""
    return tts.tts_text(entry["text"])


def instruct(entry: dict, data: dict) -> str:
    """A sentence's style instruction: its own, or the base voice plus its mood."""
    if "instruct" in entry:
        return entry["instruct"]
    return " ".join(x for x in (data.get("instruct", ""), entry.get("mood", "")) if x).strip()


def plain(text: str) -> str:
    return re.sub(r"\s+", " ", TAG.sub(" ", text)).strip()


def pick(only: set[str], skip: set[str] = frozenset()) -> list[tuple[str, str, str]]:
    units = manuscript()
    unknown = only - {u[0] for u in units}
    if unknown:
        sys.exit(f"unknown units: {', '.join(sorted(unknown))}")
    return [u for u in units if u[0] in only or (not only and u[0] not in skip)]


# ---- check -------------------------------------------------------------------

def check_words(s: str) -> list[str]:
    return re.sub(r"[^a-z0-9 ]", " ", TAG.sub(" ", s).lower().replace("'", "")).split()


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.?!])\s+(?=[\[A-Z\"'“(])", text.strip()) if s]


def problems(data: dict, units: dict[str, str]) -> list[str]:
    """The owner's rules for delivery.json, as a list of what breaks them."""
    errors = []
    s = data.get("sampling", {})
    for k in ("temperature", "top_p", "top_k", "seed"):
        if k not in s:
            errors.append(f"sampling: missing {k}")
    for uid, x in data.get("tempo", {}).items():
        if uid not in units:
            errors.append(f"tempo: {uid} is not in units.json")
        if not isinstance(x, (int, float)) or not 0.8 <= x <= 1.3:
            errors.append(f"tempo: {uid} is {x}, keep it within 0.8 to 1.3")
    for uid in data.get("align_skip", []):
        if uid not in units:
            errors.append(f"align_skip: {uid} is not in units.json")
    got = data.get("units", {})
    for uid in sorted(units.keys() - got.keys()):
        errors.append(f"{uid}: missing")
    for uid in sorted(got.keys() - units.keys()):
        errors.append(f"{uid}: not in units.json")
    for uid, entries in got.items():
        if uid not in units:
            continue
        if check_words(" ".join(e.get("text", "") for e in entries)) != check_words(units[uid]):
            errors.append(f"{uid}: words differ from the manuscript")
        want = len(sentences(units[uid]))
        if len(entries) != want:
            errors.append(f"{uid}: {len(entries)} entries, the manuscript has {want} sentences")
        for i, e in enumerate(entries, 1):
            text, inst = e.get("text", ""), instruct(e, data)
            if not isinstance(inst, str) or not inst.strip():
                errors.append(f"{uid} #{i}: no instruct")
            if len(sentences(TAG.sub("", text))) != 1:
                errors.append(f"{uid} #{i}: more than one sentence")
            tags = list(TAG.finditer(text))
            if len(tags) > 1:
                errors.append(f"{uid} #{i}: {len(tags)} tags, at most one")
            for m in tags:
                if m.group(1) == "emphasis":
                    if not re.match(r"\s*[A-Za-z0-9\"']", text[m.end():]):
                        errors.append(f"{uid} #{i}: [emphasis] not directly before a word")
                elif m.start() != 0:
                    errors.append(f"{uid} #{i}: emotion tag [{m.group(1)}] not at the sentence start")
    return errors


def check(only: set[str]) -> int:
    data = load()
    errors = problems(data, {uid: text for uid, text, _ in manuscript()})
    for e in errors:
        print(e)
    got = data.get("units", {})
    n = sum(len(v) for v in got.values())
    emotion = sum(1 for v in got.values() for e in v if TAG.match(e.get("text", "")) and not e["text"].startswith("[emphasis]"))
    print(f"{len(got)} units, {n} sentences, {emotion} emotion tags: " + ("OK" if not errors else f"{len(errors)} problem(s)"))
    return 1 if errors else 0


# ---- synth -------------------------------------------------------------------

def ref_sha() -> str:
    return hashlib.sha256(REF_AUDIO.read_bytes()).hexdigest()


def take_keys(data: dict, sha: str) -> dict[str, str]:
    """Each unit's cache key, in manuscript order."""
    keys = {}
    for uid, _, _ in manuscript():
        if uid not in data.get("units", {}):
            continue
        inputs = {
            "model": MODEL.name,
            "ref": sha,
            "refText": tts.REF["referenceText"],
            "sampling": data["sampling"],
            "maxTokens": MAX_TOKENS,
            "unit": uid,
            "sentences": [[said(e), instruct(e, data)] for e in data["units"][uid]],
        }
        keys[uid] = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()[:16]
    return keys


def take_path(uid: str, data: dict, sha: str) -> Path:
    return CACHE / f"{uid}.{take_keys(data, sha)[uid]}.wav"


def synth(only: set[str]) -> int:
    data = load()
    errors = problems(data, {uid: text for uid, text, _ in manuscript()})
    if errors:
        print("\n".join(errors) + "\ndelivery.json has problems: run check")
        return 1
    sha = ref_sha()
    if sha != tts.REF["referenceSha256"]:
        print(f"warning: {REF_AUDIO.name} doesn't match referenceSha256 in reference.json", flush=True)
    keys = take_keys(data, sha)
    todo = [uid for uid, _, _ in pick(only) if not (CACHE / f"{uid}.{keys[uid]}.wav").exists()]
    if not todo:
        print("synth: every take is cached", flush=True)
        return 0
    if not (MODEL / "codec.safetensors").exists():
        sys.exit(f"{MODEL}/codec.safetensors is missing: convert codec.pth first (the skill's Setup)")
    import mlx.core as mx
    import numpy as np
    from mlx_audio.audio_io import write
    from mlx_audio.tts.utils import load_model
    from mlx_audio.utils import load_audio
    from mlx_audio.tts.models.fish_qwen3_omni.prompt import Conversation, Message, TextPart, VQPart

    mx.set_cache_limit(2 << 30)
    model = load_model(str(MODEL))
    sr = model.sample_rate
    ref = load_audio(str(REF_AUDIO), sample_rate=sr)
    ptexts, ptokens = model._prepare_reference_prompt(ref, tts.REF["referenceText"])
    sampling = data["sampling"]
    CACHE.mkdir(parents=True, exist_ok=True)
    print(f"synth: model loaded, {len(todo)} unit(s) to record, mlx {mx.get_active_memory() / 1e9:.1f} GB", flush=True)
    for uid in todo:
        entries = data["units"][uid]
        t0 = time.perf_counter()
        mx.random.seed(sampling["seed"])
        history, pieces = [], []
        for entry in entries:
            text = said(entry)
            system = model._build_conversation(ptexts, ptokens, instruct=instruct(entry, data)).messages
            conv = Conversation(list(system) + history)
            user = Message(role="user", parts=[TextPart(text)], add_im_start=True, add_im_end=True)
            conv.append(user)
            codes = model._generate_codes_for_batch(
                conversation=conv, batch_text=text, max_new_tokens=MAX_TOKENS,
                top_p=sampling["top_p"], top_k=sampling["top_k"], temperature=sampling["temperature"])
            pieces.append(np.asarray(model._decode_codes(codes)).reshape(-1))
            history += [user, Message(role="assistant", parts=[VQPart(codes)], modality="voice",
                                      add_im_start=True, add_im_end=True)]
        audio = np.concatenate(pieces)
        dest = CACHE / f"{uid}.{keys[uid]}.wav"
        part = dest.with_suffix(".part.wav")
        write(part, audio, sr, format="wav")
        part.replace(dest)
        dest.with_suffix(".json").write_text(json.dumps({
            "unit": uid, "sampleRate": sr, "seconds": round(len(audio) / sr, 3),
            "pieces": [round(len(p) / sr, 3) for p in pieces],
            "sentences": [[said(e), instruct(e, data)] for e in entries],
        }, indent=1))
        print(f"synth {uid} {len(audio) / sr:.1f}s, {len(entries)} sentences, {time.perf_counter() - t0:.0f}s, "
              f"mlx peak {mx.get_peak_memory() / 1e9:.1f} GB", flush=True)
        del history, pieces
        mx.clear_cache()
    return 0


# ---- padded units: preview, transcribe, align --------------------------------

def ffmpeg(args: list[str]) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def wav_seconds(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def pad(take: Path, dest: Path, tempo: float = 1.0) -> Path:
    """The take, at `tempo` (atempo keeps the pitch), with a 0.12 s lead and a
    0.45 s tail, as 24 kHz mono 16-bit PCM."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    speed = f"atempo={tempo}," if tempo != 1.0 else ""
    ffmpeg(["-i", str(take), "-af", f"{speed}adelay={int(LEAD * 1000)},aresample={RATE},apad=pad_dur={TAIL}",
            "-ac", "1", "-c:a", "pcm_s16le", str(dest)])
    return dest


def padded(only: set[str], skip: set[str] = frozenset()) -> list[tuple[str, str, str, Path]]:
    """(id, text, key, padded wav in tmp/fish-work/) of each picked unit with a current take."""
    data = load()
    sha = ref_sha()
    out = []
    for uid, text, key in pick(only, skip):
        if uid not in data.get("units", {}):
            print(f"skip {uid}: not in delivery.json", flush=True)
            continue
        take = take_path(uid, data, sha)
        if not take.exists():
            print(f"skip {uid}: not synthesized (or delivery.json changed since)", flush=True)
            continue
        out.append((uid, text, key, pad(take, WORK / f"{uid}.wav", data.get("tempo", {}).get(uid, 1.0))))
    return out


def preview(only: set[str]) -> int:
    """Each unit as tmp/voice-preview/<id>.wav, and, for more than one unit,
    all of them in order in tmp/voice-preview/all.wav with where each starts
    in all.txt. speech/ is untouched."""
    units = padded(only)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    for uid, _, _, wav in units:
        shutil.copy2(wav, PREVIEW / f"{uid}.wav")
        print(f"preview {uid} {wav_seconds(wav):.1f}s {PREVIEW / (uid + '.wav')}", flush=True)
    if len(units) > 1:
        gap = WORK / "gap.wav"
        ffmpeg(["-f", "lavfi", "-i", f"anullsrc=r={RATE}:cl=mono", "-t", str(GAP), "-c:a", "pcm_s16le", str(gap)])
        listing = WORK / "concat.txt"
        listing.write_text("".join(f"file '{PREVIEW / (uid + '.wav')}'\nfile '{gap}'\n" for uid, _, _, _ in units))
        ffmpeg(["-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(PREVIEW / "all.wav")])
        t, marks = 0.0, []
        for uid, _, _, wav in units:
            marks.append(f"{int(t // 60)}:{t % 60:04.1f} {uid}")
            t += wav_seconds(wav) + GAP
        (PREVIEW / "all.txt").write_text("\n".join(marks) + "\n")
        print(f"preview: all {len(units)} units, {t / 60:.1f} min, in {PREVIEW / 'all.wav'} (starts in all.txt)", flush=True)
    return 0


NUMBER_WORDS = set("zero oh one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                   "fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty "
                   "ninety hundred thousand million point".split())


def heard_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower().replace("-", " ").replace("’", "'"))


def missing(expected: list[str], heard: list[str]) -> list[str]:
    """Expected word runs Whisper didn't hear, allowing digits for number words
    ("four twenty two" as "422") and spacing variants ("codebase" as "code base")."""
    out = []
    m = SequenceMatcher(None, expected, heard, autojunk=False)
    for tag, i1, i2, j1, j2 in m.get_opcodes():
        if tag in ("equal", "insert"):
            continue
        exp, got = expected[i1:i2], heard[j1:j2]
        squash = lambda ws: "".join(ws).replace("'", "")
        if got and squash(exp) == squash(got):
            continue
        if got and any(ch.isdigit() for ch in "".join(got)) and all(w in NUMBER_WORDS or w.isdigit() for w in exp):
            continue
        out.append(" ".join(exp) + (f" (heard: {' '.join(got)})" if got else ""))
    return out


def transcribe(only: set[str]) -> int:
    """Whisper hears each take. Reports manuscript words it didn't hear (checked
    against the manuscript and against the respelled words Fish read; a word
    counts as heard if either has it) and tag words spoken aloud. A machine
    check only: it catches dropped, doubled or garbled words, not tone."""
    data = load()
    units = padded(only)
    if not units:
        return 0
    from mlx_audio.stt import load as load_stt
    model = load_stt(WHISPER)
    if getattr(model, "_processor", None) is None:
        from transformers import WhisperProcessor
        model._processor = WhisperProcessor.from_pretrained("openai/whisper-large-v3-turbo")
    report, flagged = [], 0
    for uid, text, _, wav in units:
        entries = data["units"][uid]
        heard = model.generate(str(wav), language="en").text.strip()
        hw = heard_words(heard)
        asked = plain(" ".join(said(e) for e in entries))
        lost = min((missing(heard_words(x), hw) for x in (text, asked)), key=len)
        tag_words = {w for e in entries for t in TAG.findall(e["text"]) for w in heard_words(t)}
        spoken_tags = sorted(w for w in tag_words if hw.count(w) > heard_words(text).count(w))
        similarity = SequenceMatcher(None, heard_words(text), hw, autojunk=False).ratio()
        report.append({"unit": uid, "wordSimilarity": round(similarity, 4), "missing": lost,
                       "tagWordsSpoken": spoken_tags, "heard": heard})
        flagged += bool(lost or spoken_tags)
        notes = (f" missing {lost}" if lost else "") + (f" TAG WORDS SPOKEN {spoken_tags}" if spoken_tags else "")
        print(f"{uid} {similarity:.3f}{notes}", flush=True)
    out = ROOT / "tmp/fish-transcription.json"
    out.write_text(json.dumps({"status": "machine transcription only; not a listening review",
                               "model": WHISPER, "units": report}, ensure_ascii=False, indent=1) + "\n")
    print(f"transcribe: {len(report)} unit(s), {flagged} flagged; {out}")
    return 0


def backup() -> None:
    if BACKUP.exists() or not SPEECH.exists():
        return
    BACKUP.mkdir()
    for f in SPEECH.iterdir():
        if f.suffix in (".wav", ".json"):
            shutil.copy2(f, BACKUP / f.name)
    print(f"backup: speech/ copied to {BACKUP.relative_to(ROOT)}/", flush=True)


def align(only: set[str]) -> int:
    data = load()
    skip = set(data.get("align_skip", []))
    units = padded(only, skip)
    if skip and not only:
        print(f"align: keeping speech/ for {', '.join(sorted(skip))} (align_skip; name them to replace)", flush=True)
    if not units:
        return 0
    from mlx_audio.stt import load as load_stt
    model = load_stt(tts.ALIGNER)
    backup()
    SPEECH.mkdir(exist_ok=True)
    for uid, text, key, wav in units:
        asked = plain(" ".join(said(e) for e in data["units"][uid]))
        seconds = wav_seconds(wav)
        items = [(it.text, float(it.start_time), float(it.end_time))
                 for it in model.generate(audio=str(wav), text=asked, language="English")]
        timed, ratio = tts.timed_words(items, text, seconds, LEAD, TAIL)
        shutil.copy2(wav, SPEECH / f"{key}.wav")
        (SPEECH / f"{key}.json").write_text(json.dumps({
            "voice": VOICE, "text": text, "seconds": round(seconds, 3), "words": timed,
            "timing": "qwen3-forced-aligner-0.6b", "match": round(ratio, 3)}, indent=1))
        print(f"align {uid} {seconds:.1f}s match {ratio:.3f}", flush=True)
    if (ROOT / "scripts/censor.py").exists():
        print("align: this video bleeps words. Delete its saved clean copies "
              "(tmp/voice-cache/<id>-uncensored.wav) of the units just aligned, "
              "then run scripts/censor.py, or it bleeps the old take.", flush=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("check", "synth", "preview", "transcribe", "align"):
        sys.exit(__doc__)
    cmds = {"check": check, "synth": synth, "preview": preview, "transcribe": transcribe, "align": align}
    sys.exit(cmds[sys.argv[1]](set(sys.argv[2:])))

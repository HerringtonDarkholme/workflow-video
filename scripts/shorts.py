#!/usr/bin/env python3
"""The vertical shorts' narration. Each short explains itself: it says
what a workflow is, then works through an example.

    ../papers/projects/hd-intro/scripts/py.sh scripts/shorts.py         # cut, synth, align, write
    ../papers/projects/hd-intro/scripts/py.sh scripts/shorts.py times   # each short's length

A reused segment is a run of whole sentences from one long-video unit. Its
recording is cut out of that unit's recording at the pauses around those
sentences (word times from speech/<key>.json), so it is the same take,
word for word. A new line goes through the series voice (scripts/tts.py:
Qwen3-TTS Base, the approved reference, one clip at a time) and the same
forced aligner. Either way the result is a nippo recording in speech/,
keyed by its text, and src/shorts/script.hd lists each short's segments.
Each short's manuscript is written to voiceover/durable-execution/shorts/.
"""

from pathlib import Path
import json
import re
import subprocess
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import narration  # noqa: E402

SPEECH = ROOT / "speech"
OUT_HD = ROOT / "src/shorts/script.hd"
DOCS = ROOT / "voiceover/durable-execution/shorts"
RATE = 24000
LEAD, TAIL = 0.12, 0.45

# The new lines, by id. Everything else is the long video's own wording.
NEW = {
    "outro": "That's one piece of durable execution. The full video is on my channel.",
    # the hooks: the first thing each short says, over its title card
    "hk-workflow": "This function sleeps for seven days, and survives every deploy.",
    "hk-process": "When your server dies, what actually dies with it? It doesn't have to be your work.",
    "hk-tools": "Workflows have been gaining traction lately. But why would you need one, when you already have a job queue, a database, and event sourcing?",
    "hk-how": "Your server dies in the middle of a function. How does the code pick up where it left off?",
    # short_workflow's example: the signup as one function
    "wf-signup": "Here it is. Create the user, send an email, wait for them to click it, set up their workspace, then sleep a week and check in.",
    # short_workflow: what a workflow is, with the signup as the example
    "wf-what": "How? It's a workflow, run by durable execution: business logic, written as steps, that outlives its request.",
    "wf-why": "No server waits five days, and every deploy kills it. A workflow engine saves the progress, so the function carries on from the next line.",
    # short_tools: the order, and why the tools we have don't keep it
    "tl-what": "Because a workflow engine runs your code with durable execution. A workflow is business logic, written as steps, that keeps going after the request that started it has ended. Take an order: charge the card, wait for the warehouse, then ship.",
    "tl-tools": "Let's try the other tools on it. A job queue won't lose the order. But if a worker dies, the next one starts from the top, and charges the card twice. A database keeps the order row safe, but it won't wake up when the warehouse is ready. Event sourcing keeps a log of what happened, but the log doesn't know what comes next. Each tool keeps one piece.",
    "tl-solve": "A workflow engine puts the pieces together. It records that the charge finished, so recovery skips it. It wakes up when the warehouse is ready. And it knows shipping comes next. You write one function, and the engine takes care of the rest.",
    # short_how: the three ways an engine picks a workflow up again
    "hw-what": "That's the job of durable execution, the engine behind workflows. A workflow is business logic, written as steps, that keeps going through crashes and deploys. Take an order: charge the card, wait for the warehouse, then ship. There are three ways to do it.",
    "hw-state": "One: write down the next step. The engine keeps a record: order forty-two, waiting for the warehouse. When the warehouse is ready, it reads that phase, runs the next task, and saves the new phase. AWS Step Functions works this way.",
    "hw-replay": "Two: replay. Save what happened, and run the code again. After a crash, the function starts from the top. The charge step is in the journal, so it hands back the result. Ship has no record, so this time it really runs. Temporal works this way.",
    "hw-snap": "Three: take a snapshot. Capture the running program itself, its memory and its place, and restore it later. Trigger.dev checkpoints a task's process while it waits. Real engines mix all three.",
    # short_process: context first, then the split
    "pr-what": "That's what workflows and durable execution are for. A workflow is business logic, written as steps, that keeps going after the request that started it has ended. Say a signup that waits days for the user to click an email link.",
    "pr-dies": "But a server doesn't live for days. A deploy, a crash, or a scale-down ends it, and the waiting signup goes with it. To fix that, separate two things we usually treat as one.",
    "pr-apart": "A process is a program running on one machine, with its memory and its threads. An execution is one logical run, like signing up this particular user. In ordinary code, the two are welded together, so when the process dies, the execution dies with it. Durable execution pulls them apart.",
    "pr-payoff": "Then the signup can start on one machine, wait with nothing running at all, just a saved record, and finish on a different one.",
}

# Each short: (project name, title, segments). Each one explains itself to
# someone who hasn't seen the long video: a hook over its title card, then
# what a workflow is, then an example. short_workflow stays under 30 s once
# scripts/shorts.sh plays it at 1.2× (for platforms with that limit); the
# others may run 30–60 s. A segment is (unit or NEW id, first
# sentence, last sentence) with sentences counted from 0 and None for the
# end, and optionally a count of words to drop from the front; or a whole
# NEW id.
SHORTS = [
    ("short_workflow", "This function sleeps for 7 days", [
        "hk-workflow",
        "wf-what",
        "wf-signup",
        "wf-why",
        ("outro", 1, 1, 1),
    ]),
    ("short_how", "3 ways code survives a crash", [
        "hk-how",
        "hw-what",
        "hw-state",
        "hw-replay",
        "hw-snap",
        ("outro", 1, 1, 1),
    ]),
    ("short_process", "When your server dies, what dies?", [
        "hk-process",
        "pr-what",
        "pr-dies",
        "pr-apart",
        "pr-payoff",
        ("outro", 1, 1, 1),
    ]),
    ("short_tools", "Why not just use a job queue?", [
        "hk-tools",
        "tl-what",
        "tl-tools",
        "tl-solve",
        ("outro", 1, 1, 1),
    ]),
]


def units():
    """Every recorded text by id: the long video's units, and the new lines,
    so a segment can be a run of sentences from either."""
    out = {u: s for _, us in narration.parse() for u, s in us}
    out.update(NEW)
    return out


def sentences(text):
    """Sentence word ranges: [(first word, last word)], split after . ? !"""
    words = text.split()
    out, start = [], 0
    for i, w in enumerate(words):
        if re.search(r"[.?!][\"”)]?$", w):
            out.append((start, i))
            start = i + 1
    if start < len(words):
        out.append((start, len(words) - 1))
    return out


def segment(seg):
    """(id, text, source) where source is (unit, first word, last word) or None."""
    if isinstance(seg, str):
        return seg, NEW[seg], None
    uid, a, b, *skip = seg
    text = units()[uid]
    ranges = sentences(text)
    b = len(ranges) - 1 if b is None else b
    # an optional fourth number drops that many words from the front
    w0, w1 = ranges[a][0] + (skip[0] if skip else 0), ranges[b][1]
    words = text.split()
    said = " ".join(words[w0:w1 + 1])
    return uid, said[0].upper() + said[1:], (uid, w0, w1)


def ffmpeg(args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def cut(source, text):
    """Cut `text`'s words out of the unit's recording, at the middle of the
    pauses around them, with the usual 0.12 s lead and 0.45 s tail."""
    uid, w0, w1 = source
    spoken = units()[uid]
    rec = json.loads((SPEECH / f"{narration.key(spoken)}.json").read_text())
    words = rec["words"]
    assert len(words) == len(spoken.split()), uid
    start = 0.0 if w0 == 0 else (words[w0 - 1]["end"] + words[w0]["start"]) / 2
    if w1 + 1 < len(words):
        end = (words[w1]["end"] + words[w1 + 1]["start"]) / 2
    else:
        end = rec["seconds"]
    lead = LEAD if w0 > 0 else 0.0
    tail = TAIL if w1 + 1 < len(words) else 0.0
    k = narration.key(text)
    src = SPEECH / f"{narration.key(spoken)}.wav"
    dest = SPEECH / f"{k}.wav"
    fade = 0.02
    ffmpeg([
        "-i", str(src),
        "-af", f"atrim={start:.3f}:{end:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={fade},afade=t=out:st={end - start - fade:.3f}:d={fade},adelay={int(lead * 1000)},apad=pad_dur={tail}",
        "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(dest),
    ])
    with wave.open(str(dest)) as w:
        seconds = w.getnframes() / w.getframerate()
    shift = lead - start
    timed = [
        {"text": t, "start": round(words[i]["start"] + shift, 3), "end": round(words[i]["end"] + shift, 3), "confidence": 1.0}
        for i, t in zip(range(w0, w1 + 1), text.split())
    ]
    record = {"voice": narration.VOICE, "text": text, "seconds": round(seconds, 3), "words": timed, "timing": f"cut from {uid}", "match": rec.get("match", 1.0)}
    (SPEECH / f"{k}.json").write_text(json.dumps(record, indent=1))
    print(f"cut {uid} words {w0}-{w1}: {seconds:.2f}s", flush=True)


def synth_new():
    """The new lines, through scripts/tts.py's own synth and align."""
    import tts
    missing = [i for i, t in NEW.items() if not (SPEECH / f"{narration.key(t)}.json").exists()]
    if not missing:
        return
    tts.units = lambda: [("shorts", i, NEW[i]) for i in missing]
    tts.synth(set())
    tts.align(set())


def hd_string(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write():
    lines = [
        "## Generated by scripts/shorts.py. Do not edit by hand.",
        "",
        "use dep.nippo.{SpeechSegment}",
        "",
        "## Each short's narration, in order; a segment's id is its cue.",
        "pub fn script(name: string) -> List[SpeechSegment]:",
    ]
    for i, (name, _, segs) in enumerate(SHORTS):
        lines.append(f"    {'if' if i == 0 else 'else if'} name == \"{name}\":")
        lines.append("        [")
        for seg in segs:
            sid, text, _ = segment(seg)
            lines.append(f"            SpeechSegment {{ id: \"{sid}\", text: {hd_string(text)} }},")
        lines.append("        ]")
    lines.append("    else:")
    lines.append("        []")
    lines.append("")
    OUT_HD.parent.mkdir(parents=True, exist_ok=True)
    OUT_HD.write_text("\n".join(lines))
    DOCS.mkdir(parents=True, exist_ok=True)
    for name, title, segs in SHORTS:
        doc = [f"# {title}", "", f"Short `{name}`, cut from the long video. Generated by scripts/shorts.py.", ""]
        for seg in segs:
            sid, text, src = segment(seg)
            origin = "new line" if src is None else f"from {src[0]}"
            doc += [f"### {sid} ({origin})", "", text, ""]
        (DOCS / f"{name}.md").write_text("\n".join(doc))


def length(name):
    segs = next(s for n, _, s in SHORTS if n == name)
    total = 0.0
    for seg in segs:
        _, text, _ = segment(seg)
        total += json.loads((SPEECH / f"{narration.key(text)}.json").read_text())["seconds"] + 0.38
    return total


def main():
    if sys.argv[1:] == ["times"]:
        for name, title, _ in SHORTS:
            print(f"{name:15} {length(name):5.1f}s  {title}")
        return
    for _, _, segs in SHORTS:
        for seg in segs:
            _, text, src = segment(seg)
            if src is None:
                continue
            uid, w0, w1 = src
            if w0 == 0 and w1 + 1 == len(units()[uid].split()):
                continue
            cut(src, text)
    synth_new()
    write()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Mix the "Chill Wave" bed under the narration-and-effects master
(tmp/durable_execution.voice.mp4) into durable_execution.mp4, the one master.

The bed is six loops with 4 s crossfades. It plays low under the cold open
(owner, 2026-12-09), fades out as the channel intro's sting starts, and
resumes from the same point in the track as the intro gives way to
chapter 1, running to the end. Its level follows the narration (owner, 2026-12-09: "when there is
voiceover, turn bgm vol down, when there is chapter transition, turn it
up"): LOW under the voice, HIGH in the gap around each chapter card,
ramped in and out so the voice never starts over a loud bed. The gaps come
from the same timing the film uses (speech/*.json, lead 2.2 s, tail 0.9 s,
chapters overlapping by 0.8 s).
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import narration  # noqa: E402

LOW, HIGH = -25.0, -13.0  # bed level in dB, under the voice / at a chapter card
RISE, FALL = 0.8, 0.8  # ramp lengths in s
GUARD = 0.1  # the bed is low this long before the voice and after it
COLD_FADE = 1.2  # the cold-open bed fades out over this, ending as the intro starts


def transitions():
    """(voice ends, voice starts again) around every chapter card after the cold open."""
    tl = narration.timeline()
    return [(prev[4], cur[3][0][1]) for prev, cur in zip(tl, tl[1:])]


def level_expr():
    """The bed's gain as an ffmpeg expression of film time t."""
    bumps = []
    for k, (a, b) in enumerate(transitions()):
        up = f"clip((t-{a + GUARD:.3f})/{RISE},0,1)" if k > 0 else "1"  # the bed enters high at the first card
        down = f"clip(({b - GUARD:.3f}-t)/{FALL},0,1)"
        bumps.append(f"min({up},{down})*between(t,{a:.3f},{b:.3f})")
    return f"pow(10,({LOW}+{HIGH - LOW}*({'+'.join(bumps)}))/20)"


def main():
    os.chdir(ROOT)
    # under the cold open, low, out by the time the intro's sting starts
    cold = narration.intro_span()[0]
    # then, as the intro gives way to chapter 1, the bed picks up where it
    # stopped and runs to the film's end
    first = narration.intro_span()[1] - narration.XFADE
    run = narration.length() - first
    graph = (
        "[1:a]aresample=48000,asplit=6[a1][a2][a3][a4][a5][a6];"
        "[a1][a2]acrossfade=d=4[b1];[b1][a3]acrossfade=d=4[b2];[b2][a4]acrossfade=d=4[b3];"
        "[b3][a5]acrossfade=d=4[b4];[b4][a6]acrossfade=d=4[b5];[b5]asplit=2[bc][bm];"
        f"[bc]atrim=0:{cold:.2f},asetpts=N/SR/TB,afade=t=in:d=1,afade=t=out:st={cold - COLD_FADE:.2f}:d={COLD_FADE},"
        f"volume={LOW}dB[c];"
        f"[bm]atrim={cold:.2f}:{cold + run:.2f},asetpts=N/SR/TB,afade=t=in:d=1.5,afade=t=out:st={run - 8:.2f}:d=8,"
        f"adelay={int(first * 1000)}:all=1,volume='{level_expr()}':eval=frame[m];"
        "[0:a][c][m]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.84:level=false[out]"
    )
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "tmp/durable_execution.voice.mp4", "-i", "assets/audio/chill-wave.mp3",
                    "-filter_complex", graph, "-map", "0:v", "-map", "[out]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "durable_execution.mp4"], check=True)


if __name__ == "__main__":
    main()

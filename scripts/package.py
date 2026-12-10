#!/usr/bin/env python3
"""Write the upload files from the recordings, using the same timing as
src/durable/film.hd (see scripts/timeline.py):

  release/durable_execution.srt   subtitles, from the aligned words
  release/chapters.txt            YouTube chapter list, one line per chapter
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narration

NAMES = ["Cold open", "Workflows, and why", "What dies with a process",
         "An execution that outlives", "When it's worth it",
         "A · write down the next step", "B · run it again",
         "C · freeze the execution", "The machinery underneath",
         "The effect gap", "Durable time", "Two more choices",
         "The three questions"]
MAX = 84        # characters per subtitle, two lines of 42
GAP = 0.6       # a pause this long starts a new subtitle

def stamp(t, sep=","):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02}{sep}{ms:03}"

def wrap(text):
    if len(text) <= 42: return text
    words = text.split(); best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        cost = max(len(a), len(b))
        if best is None or cost < best[0]: best = (cost, a, b)
    return best[1] + "\n" + best[2]

cues, chapters = [], []
for i, _, start, units, _ in narration.timeline():
    chapters.append((start, NAMES[i]))
    for u, c, rec in units:
        page = []
        for w in rec["words"]:
            start, end, word = c + w["start"], c + w["end"], w["text"]
            if page and (len(" ".join(x[2] for x in page) + " " + word) > MAX or start - page[-1][1] > GAP
                         or page[-1][2][-1] in ".?!" and len(" ".join(x[2] for x in page)) > 30):
                cues.append(page); page = []
            page.append((start, end, word))
        if page: cues.append(page)

with open(os.path.join(narration.ROOT, "release", "durable_execution.srt"), "w") as f:
    for n, page in enumerate(cues, 1):
        end = page[-1][1] + 0.25
        if n < len(cues): end = min(end, cues[n][0][0] - 0.02)
        f.write(f"{n}\n{stamp(page[0][0])} --> {stamp(end)}\n{wrap(' '.join(x[2] for x in page))}\n\n")
with open(os.path.join(narration.ROOT, "release", "chapters.txt"), "w") as f:
    for start, name in chapters:
        m, s = divmod(int(start), 60)
        f.write(f"{m}:{s:02} {name}\n")
print(f"{len(cues)} subtitles, {len(chapters)} chapters, {narration.length():.2f} s")

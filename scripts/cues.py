#!/usr/bin/env python3
"""List animation cues in src/durable/s_*.hd that the unit's narration never
says, so they fall back to a fixed fraction of the unit."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narration
norm = lambda s: re.sub(r"[^0-9a-z]", "", s.lower())
text = {u: s for _, us in narration.parse() for u, s in us}
def found(cue, words):
    parts = [norm(p) for p in cue.split(" ")]
    return any(all(words[i + j].startswith(parts[j]) for j in range(len(parts))) for i in range(len(words) - len(parts) + 1))
for f in ["s_open", "s_mid", "s_end"]:
    src = open(os.path.join(narration.ROOT, "src/durable", f + ".hd")).read()
    for m in re.finditer(r"^fn s(\d{3})\(.*?(?=^fn |\Z)", src, re.S | re.M):
        u = "de-" + m.group(1)
        body = m.group(0)
        cues = re.findall(r'b\.(?:on|said|t)\("([^"]+)"', body)
        cues += re.findall(r'cue: "([^"]+)"', body)
        cues += re.findall(r'\("[^"]*", "([^"]+)"\)', body)                    # chips, checklist
        cues += re.findall(r'\("[^"]*", "[^"]*", "(?:done|wait|next|fail)", "([^"]+)"\)', body)  # flow
        cues += re.findall(r'\("[^"]*", "([^"]+)", [0-9.]+, [0-9.]+\)', body)  # piles
        words = [norm(w) for w in text[u].split()]
        bad = sorted({c for c in cues if c and not found(c, words)})
        if bad: print(u, bad)

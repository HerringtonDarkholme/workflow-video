#!/usr/bin/env python3
"""Shortlist recorded sounds for each motif in scripts/sound_design.py.

Searches Freesound for CC0 sounds (no attribution needed, safe for any
upload), keeps the most downloaded results between 0.3 and 2 s, and saves
their public HQ previews (MP3) to tmp/se-candidates/freesound/, plus
tmp/se-candidates/freesound.tsv: motif, id, title, author, seconds,
downloads, page URL. Nothing here is executed; the files are only decoded.

Run: python3 scripts/se_candidates.py
"""
import html, os, re, subprocess, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "tmp/se-candidates/freesound")
UA = {"User-Agent": "Mozilla/5.0"}
KEEP = 3

QUERIES = {
    "record": ["data confirm chime", "crystal notification", "ui success glass"],
    "recall": ["reverse chime", "reverse bell swell"],
    "remote": ["distant notification chime", "payment success"],
    "die": ["glitch power down", "digital shutdown", "disintegrate glitch"],
    "resume": ["power up interface", "positive transition chime"],
    "wait": ["power down drone soft", "sleep mode sound"],
    "wake": ["magic shimmer rise", "power up chime"],
    "gap": ["suspense sting", "tension riser short"],
    "twice": ["error double hit", "double beep error"],
    "freeze": ["camera shutter", "ice freeze magic"],
    "rewind": ["tape rewind short", "rewind effect"],
    "key": ["lock click", "key unlock"],
    "reject": ["error buzz", "access denied"],
    "scatter": ["particles scatter", "glitch scatter"],
    "idea": ["cinematic hit soft", "deep impact boom"],
    "chapter": ["whoosh transition hit", "swoosh impact"],
}


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()


def search(q):
    url = "https://freesound.org/search/?" + urllib.parse.urlencode({"q": q, "f": 'license:"Creative Commons 0" duration:[0.3 TO 2]', "s": "Downloads (most first)"})
    page = fetch(url).decode("utf-8", "replace")
    out = []
    for block in page.split('class="bw-player"')[1:]:
        a = dict(re.findall(r'data-([a-z0-9-]+)="([^"]*)"', block[:3000]))
        if "sound-id" not in a or "mp3" not in a or "Creative Commons 0" not in block[:12000]:
            continue
        out.append({
            "id": a["sound-id"], "user": a["username"], "title": html.unescape(a.get("title", "")),
            "seconds": float(a.get("duration", 0)), "downloads": int(a.get("num-downloads", 0)),
            "mp3": a["mp3"].replace("-lq.mp3", "-hq.mp3"),
        })
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for motif, qs in QUERIES.items():
        seen, picked = set(), []
        for q in qs:
            for r in search(q):
                if r["id"] in seen or not (0.3 <= r["seconds"] <= 2.0):
                    continue
                seen.add(r["id"])
                picked.append(r)
        picked.sort(key=lambda r: -r["downloads"])
        for r in picked[:KEEP]:
            path = os.path.join(OUT, f"{motif}-{r['id']}.mp3")
            if not os.path.exists(path):
                try:
                    data = fetch(r["mp3"])
                except Exception:
                    data = fetch(r["mp3"].replace("-hq.mp3", "-lq.mp3"))  # some sounds have no HQ preview
                open(path, "wb").write(data)
            page = f"https://freesound.org/people/{r['user']}/sounds/{r['id']}/"
            rows.append(f"{motif}\t{r['id']}\t{r['title']}\t{r['user']}\t{r['seconds']:.2f}\t{r['downloads']}\t{page}")
            print(f"{motif:8s} {r['id']:>7s} {r['seconds']:4.1f}s {r['downloads']:6d}  {r['title'][:60]}")
    open(os.path.join(ROOT, "tmp/se-candidates/freesound.tsv"), "w").write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""One comparison file per motif: the synthesized version, then recorded
candidates no longer than 2 s, each brought to the same loudness, 0.8 s
apart. Writes review/se/compare/<motif>.wav and review/se/compare/index.txt
(which letter is which file, with its source), and one track of them all,
review/se/compare/all.wav, 2.5 s of silence between motifs, indexed with
minutes and seconds in review/se/compare/all.txt.

Run after scripts/sound_design.py and `hd run se_candidates`:
  ../../papers/projects/hd-intro/scripts/py.sh scripts/se_compare.py
"""
import glob, os, re, subprocess, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
TARGET = -27.0
OUT = os.path.join(ROOT, "review/se/compare")
MAX = 2.0  # recorded candidates longer than this are left out
MOTIFS = ["record", "recall", "remote", "die", "resume", "wait", "wake", "gap", "twice", "freeze", "rewind", "key", "reject", "scatter", "idea", "chapter"]


def seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-t", "4", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    n = min(int(0.08 * SR), len(x))
    x[-n:] *= np.linspace(1, 0, n)
    return x


def loudness(x):
    tmp = os.path.join(OUT, ".m.wav")
    write(tmp, x / (np.abs(x).max() + 1e-9) * 0.5)
    err = subprocess.run(["ffmpeg", "-nostats", "-i", tmp, "-af", "apad=pad_dur=1,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    os.remove(tmp)
    m = [float(v) for v in re.findall(r"M:\s*(-?[\d.]+)", err)]
    return max(m), 0.5 / (np.abs(x).max() + 1e-9)


def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    for line in open(os.path.join(ROOT, "tmp/se-candidates/freesound.tsv")):
        f = line.rstrip("\n").split("\t")
        meta[f"{f[0]}-{f[1]}"] = f"Freesound {f[1]} “{f[2]}” by {f[3]}, CC0 — {f[6]}"
    index, whole, whole_index, clock = [], [], [], 0.0
    for motif in MOTIFS:
        files = [("synthesized (scripts/sound_design.py)", os.path.join(ROOT, f"assets/audio/se/{motif}.wav"))]
        for p in sorted(glob.glob(os.path.join(ROOT, f"tmp/se-candidates/kenney/{motif}-*.ogg"))):
            files.append((f"Kenney {os.path.basename(p)[len(motif) + 1:]}, CC0", p))
        for p in sorted(glob.glob(os.path.join(ROOT, f"tmp/se-candidates/freesound/{motif}-*.mp3"))):
            files.append((meta.get(os.path.basename(p)[:-4], os.path.basename(p)), p))
        parts, t = [], 0.0
        index.append(f"## {motif}")
        whole_index.append(f"\n{int(clock // 60)}:{clock % 60:04.1f}  {motif.upper()}")
        files = [f for f in files if seconds(f[1]) <= MAX + 0.01]
        for k, (label, p) in enumerate(files):
            x = decode(p)
            m, g = loudness(x)
            x = x * g * 10 ** ((TARGET - m) / 20)
            if np.abs(x).max() > 0.95:
                x *= 0.95 / np.abs(x).max()
            index.append(f"{chr(65 + k)}  {t:5.1f} s  {label}")
            at = clock + t
            whole_index.append(f"  {int(at // 60)}:{at % 60:04.1f}  {chr(65 + k)}  {label.split(' — ')[0]}")
            parts += [x, np.zeros(int(0.8 * SR))]
            t += len(x) / SR + 0.8
        group = np.concatenate(parts)
        write(os.path.join(OUT, f"{motif}.wav"), group)
        whole += [group, np.zeros(int(1.7 * SR))]  # 0.8 s already ends the group: 2.5 s between motifs
        clock += len(group) / SR + 1.7
        index.append("")
    open(os.path.join(OUT, "index.txt"), "w").write("\n".join(index))
    write(os.path.join(OUT, "all.wav"), np.concatenate(whole))
    open(os.path.join(OUT, "all.txt"), "w").write("\n".join(whole_index).strip() + "\n")
    print("\n".join(whole_index))


if __name__ == "__main__":
    main()

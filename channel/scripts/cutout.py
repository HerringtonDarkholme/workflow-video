#!/usr/bin/env python3
"""Cut a presenter image out of its flat yellow background.

Input: assets/character/source/<name>.yellow.png (generated on #FFFF00, per
docs/character-prompts.md). Output:
assets/character/<name>.png, 1024×1536 RGBA, laid out like the existing
cutouts:
  - full body ("host-*"): 1475 px tall, feet at y = 1495;
  - chibi ("chibi-*"): 1186 px tall, feet at y = 1356; seated ones are
    shorter (SEATED), so the head matches.
The figure is centred horizontally.

Keying, on yellowness Y = min(R, G) − B (the backdrop is ~250, skin ≤ 40):
  - transparency rises from Y = 60 to Y = 200, so blended edges fade out;
  - pale, bright yellow (a glow behind the figure) is removed outright;
  - the yellow spill left in edge pixels is subtracted from R and G;
  - an enclosed yellowish region whose red is well above its green is gold
    (the name badge) and stays; any other is backdrop.
Run from a video's folder: ../../papers/projects/hd-intro/scripts/py.sh ../channel/scripts/cutout.py NAME...
"""
import os
import subprocess
import sys

import numpy as np
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FEET = 1024, 1536, 1495
# seated chibis: the height that gives the same head size as a standing one
SEATED = {"chibi-sleepy": 888}


def load(path):
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout
    w, h = map(int, probe.strip().split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float64)


def key(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    y = np.minimum(r, g) - b
    alpha = 1 - np.clip((y - 60) / 140, 0, 1)
    glow = (np.minimum(r, g) > 225) & (y > 50)
    alpha[glow] = 0
    # an enclosed yellowish region is gold (the name badge: red well above
    # green) or backdrop (a gap behind an arm or braid, or glow: red ≈ green)
    labels, n = ndimage.label(alpha < 0.98)
    edge = set(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]).tolist())
    warm = ndimage.mean(r - g, labels, index=np.arange(1, n + 1))
    backdrop = np.array([0] + [k in edge or w < 18 for k, w in zip(range(1, n + 1), warm)])
    inside = ~backdrop[labels].astype(bool)
    alpha[inside] = 1
    spill = np.clip(y - 40, 0, None)[..., None] * np.array([1.0, 1.0, 0.0])
    spill[inside] = 0
    out = np.clip(rgb - spill, 0, 255)
    return np.dstack([out, alpha * 255])


def cut(name):
    src = os.path.join(ROOT, "assets/character/source", f"{name}.yellow.png")
    rgba = key(load(src))
    ys, xs = np.where(rgba[..., 3] > 128)
    rgba = rgba[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    chibi = name.startswith("chibi-")
    tall, feet = (SEATED.get(name, 1186), 1356) if chibi else (1475, FEET)
    h, w = rgba.shape[:2]
    if w * tall / h > W - 24:  # wide poses shrink to fit the frame
        tall = int((W - 24) * h / w)
    nw = round(w * tall / h / 2) * 2
    x, y = (W - nw) // 2, feet - tall
    out = os.path.join(ROOT, "assets/character", f"{name}.png")
    # premultiply so scaling doesn't drag dark or yellow colour into the edges
    pre = rgba.copy()
    pre[..., :3] *= pre[..., 3:] / 255
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-i", "-",
         "-vf", f"scale={nw}:{tall}:flags=lanczos,unpremultiply=inplace=1,pad={W}:{H}:{x}:{y}:color=0x00000000",
         out],
        input=pre.round().clip(0, 255).astype(np.uint8).tobytes(), check=True)
    print(f"{name}: {nw}x{tall} at ({x}, {y}) -> {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        cut(n)

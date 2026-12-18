#!/usr/bin/env python3
"""Cut the generated parts out of their flat blue background.

Input: assets/parts/raw/<name>.png, generated on #0000FF by scripts/gen_part.sh.
Output: assets/parts/<name>.png, RGBA, trimmed to the object plus PAD pixels,
and assets/parts/manifest.json with each part's size.

Keying, on blueness K = B - max(R, G) (the backdrop is about 255; lilac-white
marble is under 40; gold, cream and pink are under 0):
  - alpha falls from 1 at K = LO to 0 at K = HI, so blended edges fade out;
  - each edge pixel is unmixed from the key, C = (C' - (1 - a) * blue) / a,
    which removes the blue spill instead of darkening it.
Run from the video's folder:
  ../../papers/projects/hd-intro/scripts/py.sh scripts/cutout_parts.py [NAME...]
With no names it cuts every raw part.
"""
import json
import os
import subprocess
import sys

import numpy as np

LO, HI, PAD = 70.0, 190.0, 8
RAW, OUT = "assets/parts/raw", "assets/parts"
KEY = np.array([0.0, 0.0, 255.0])


def load(path):
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                           capture_output=True, text=True, check=True).stdout
    w, h = map(int, probe.strip().split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float64)


def save(path, rgba):
    h, w, _ = rgba.shape
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-i", "-", path],
                   input=rgba.astype(np.uint8).tobytes(), check=True)


def cut(img):
    blue = img[..., 2] - np.maximum(img[..., 0], img[..., 1])
    alpha = np.clip((HI - blue) / (HI - LO), 0.0, 1.0)
    a = np.maximum(alpha, 1e-3)[..., None]
    color = np.clip((img - (1.0 - alpha[..., None]) * KEY) / a, 0.0, 255.0)
    color[alpha <= 0.0] = 0.0
    ys, xs = np.nonzero(alpha > 0.02)
    if len(xs) == 0:
        raise ValueError("nothing left after keying")
    h, w = alpha.shape
    y0, y1 = max(ys.min() - PAD, 0), min(ys.max() + PAD + 1, h)
    x0, x1 = max(xs.min() - PAD, 0), min(xs.max() + PAD + 1, w)
    rgba = np.dstack([color, alpha * 255.0])[y0:y1, x0:x1]
    edge = (alpha[0].max(), alpha[-1].max(), alpha[:, 0].max(), alpha[:, -1].max())
    return rgba, max(edge) > 0.5


def main():
    names = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(RAW) if f.endswith(".png"))
    manifest_path = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}
    for name in names:
        rgba, touches = cut(load(os.path.join(RAW, name + ".png")))
        save(os.path.join(OUT, name + ".png"), rgba)
        h, w, _ = rgba.shape
        manifest[name] = {"width": w, "height": h}
        print(f"{name}: {w}x{h}" + ("  WARNING: the object touches the image edge" if touches else ""))
    json.dump(dict(sorted(manifest.items())), open(manifest_path, "w"), indent=2)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Cut generated art out of a flat green (#00FF00) background: the same
keying as scripts/cutout_parts.py, on greenness K = G - max(R, B), for art
whose blues (Miku's eyes) a blue key would eat. Teal hair and tie stay under
LO. Input assets/art/raw/<name>.png, output assets/art/<name>.png.

    ../../papers/projects/hd-intro/scripts/py.sh scripts/cutout_green.py NAME...
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import cutout_parts as cp

KEY = np.array([0.0, 255.0, 0.0])


def cut(img):
    green = img[..., 1] - np.maximum(img[..., 0], img[..., 2])
    alpha = np.clip((cp.HI - green) / (cp.HI - cp.LO), 0.0, 1.0)
    a = np.maximum(alpha, 1e-3)[..., None]
    color = np.clip((img - (1.0 - alpha[..., None]) * KEY) / a, 0.0, 255.0)
    color[alpha <= 0.0] = 0.0
    ys, xs = np.nonzero(alpha > 0.02)
    h, w = alpha.shape
    y0, y1 = max(ys.min() - cp.PAD, 0), min(ys.max() + cp.PAD + 1, h)
    x0, x1 = max(xs.min() - cp.PAD, 0), min(xs.max() + cp.PAD + 1, w)
    return np.dstack([color, alpha * 255.0])[y0:y1, x0:x1]


for name in sys.argv[1:]:
    rgba = cut(cp.load(f"assets/art/raw/{name}.png"))
    cp.save(f"assets/art/{name}.png", rgba)
    print(f"{name}: {rgba.shape[1]}x{rgba.shape[0]}")

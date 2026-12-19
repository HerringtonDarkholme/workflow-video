#!/usr/bin/env python3
"""Cut the Elysia wordmark into its letters and ornaments, so the film can
build it out of the E (c4, el-004: "Put that E back to work, and you get
Elysia").

Every coloured fill of assets/logos/elysia-wordmark.png (1600 x 891) is a
seed: the letters E l y s i a, and the ornaments (the katakana, the heart,
the sparkle, the plus and cross, the JS badge, the ^ ^ eyes). Each other
visible pixel (the white outline, the lilac shadow) goes to the nearest
seed, so the pieces tile the wordmark: drawn in place, they are the
wordmark. Each piece is grown 2 px into its neighbours so no hairline shows
where two meet.

Cut out, the E has a straight edge where the l begins. While it waits
alone it is drawn as e_solo: its fill with the logo's outline (47 px of
white) and shadow (lilac, 30 px down, 5 px left) drawn all the way round.

Output: assets/logos/wordmark/<name>.png, trimmed, and the table of each
piece's box in the wordmark's pixels, printed for src/sketch/logos.hd.
Run from the video's folder:
  ../../papers/projects/hd-intro/scripts/py.sh scripts/wordmark_parts.py
"""
import os
import subprocess

import numpy as np
from scipy import ndimage

SRC, OUT, W, H = "assets/logos/elysia-wordmark.png", "assets/logos/wordmark", 1600, 891

# Each piece's fill regions, by the box of its region (x0, y0): the regions
# come from scipy's labelling of saturated opaque pixels, in reading order.
PIECES = [
    ("e", [(47, 253)]),
    ("l", [(355, 285)]),
    ("y", [(514, 359)]),
    ("s", [(787, 452)]),
    ("i", [(1039, 479)]),
    ("a", [(1225, 496)]),
    ("kana_e", [(100, 46)]),
    ("kana_ri", [(371, 41), (330, 47)]),
    ("kana_shi", [(545, 116), (531, 163), (542, 183)]),
    ("kana_a", [(753, 191)]),
    ("heart", [(901, 312)]),
    ("sparkle", [(997, 136)]),
    ("plus", [(1233, 65)]),
    ("cross", [(1324, 195)]),
    ("js", [(1446, 220)]),
    ("eyes", [(1217, 384), (1430, 396)]),
]


def load():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 4)


def save(path, rgba):
    h, w, _ = rgba.shape
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-i", "-", path],
                   input=np.ascontiguousarray(rgba).tobytes(), check=True)


def main():
    im = load()
    rgb = im[..., :3].astype(int)
    alpha = im[..., 3]
    sat = rgb.max(-1) - rgb.min(-1)
    regions, _ = ndimage.label((alpha > 200) & (sat > 30))
    at = {(sl[1].start, sl[0].start): i for i, sl in enumerate(ndimage.find_objects(regions), 1)}
    # the seed map: piece number + 1 on each piece's fills, 0 elsewhere
    seeds = np.zeros((H, W), np.int32)
    for k, (name, boxes) in enumerate(PIECES):
        for box in boxes:
            if box not in at:
                raise SystemExit(f"{name}: no fill region starts at {box}")
            seeds[regions == at[box]] = k + 1
    # every pixel to its nearest seed
    _, (iy, ix) = ndimage.distance_transform_edt(seeds == 0, return_indices=True)
    owner = seeds[iy, ix]
    visible = alpha > 0
    os.makedirs(OUT, exist_ok=True)
    print("name x y w h")
    covered = np.zeros((H, W), bool)
    for k, (name, _) in enumerate(PIECES):
        mine = ndimage.binary_dilation((owner == k + 1) & visible, iterations=2) & visible
        covered |= mine
        ys, xs = np.nonzero(mine)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        piece = im[y0:y1, x0:x1].copy()
        piece[~mine[y0:y1, x0:x1]] = 0
        save(f"{OUT}/{name}.png", piece)
        print(name, x0, y0, x1 - x0, y1 - y0)
    if not covered[visible].all():
        raise SystemExit("some visible pixels are in no piece")
    solo(im, seeds == 1)


# The logo's outline and shadow, measured on the E's left and bottom edges.
OUTLINE, SHADOW_DX, SHADOW_DY = 47.0, -5, 30
SHADOW = np.array([235, 192, 255])


def solo(im, fill):
    """The E alone, outlined and shadowed all round."""
    pad = 80
    # room round the wordmark for the outline the E sits too near its edge for
    fill = np.pad(fill, pad)
    im = np.pad(im, ((pad, pad), (pad, pad), (0, 0)))
    ys, xs = np.nonzero(fill)
    y0, y1, x0, x1 = ys.min() - pad, ys.max() + 1 + pad, xs.min() - pad, xs.max() + 1 + pad
    f = fill[y0:y1, x0:x1]
    d = ndimage.distance_transform_edt(~f)
    white = np.clip(OUTLINE + 0.5 - d, 0.0, 1.0)
    shadow = np.roll(np.roll(white, SHADOW_DY, axis=0), SHADOW_DX, axis=1)
    # shadow, then white over it, then the E's own fill pixels over both
    rgb = SHADOW[None, None, :] * shadow[..., None]
    a = shadow.copy()
    rgb = rgb * (1 - white[..., None]) + 255.0 * white[..., None]
    a = a * (1 - white) + white
    src = im[y0:y1, x0:x1].astype(float)
    # the logo's own pixels on the fill and 3 px round it (white there), so
    # the fill keeps its anti-aliased edge
    near = ndimage.binary_dilation(f, iterations=3)
    k = (near.astype(float) * src[..., 3] / 255.0)[..., None]
    rgb = rgb * (1 - k) + src[..., :3] * k * a[..., None]
    # premultiplied above; PNG keeps straight colour
    rgb = rgb / np.maximum(a, 1e-6)[..., None]
    out = np.dstack([rgb, a * 255.0]).round().clip(0, 255).astype(np.uint8)
    save(f"{OUT}/e_solo.png", out)
    # its box in the wordmark's pixels, so it may start left of or above it
    print("e_solo", x0 - pad, y0 - pad, x1 - x0, y1 - y0)


main()

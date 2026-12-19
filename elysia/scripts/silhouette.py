"""The Elysia fox logo as a guess-who silhouette, for the "beats Rust?" thumbnail.

Run from the video's folder:
  ../../papers/projects/hd-intro/scripts/py.sh -P scripts/silhouette.py

assets/logos/src/elysia.svg (the fox in a circle) is rasterized with ImageMagick at
1400 px, and its shape becomes one navy fill with a white edge (RING px),
antialiased from the distance to the shape. Two cuts:

- assets/logos/elysia-silhouette.png: the whole logo, as the docs show it. A disc
  with two ears over its rim and a notch where the tail sweeps out: hard to guess,
  which is the point (the owner's pick, 2026-12-18).
- assets/logos/elysia-silhouette-fox.png: without the dark disc (the one #333333
  path), the curled fox alone. Easier to guess.
"""
import os
import subprocess
import tempfile

import numpy as np
from scipy import ndimage

SRC = "assets/logos/src/elysia.svg"
SIZE = 1400
PAD = 60
RING = 22.0
NAVY = (0x1E, 0x18, 0x38)


def load(path):
    w, h = (int(v) for v in subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
        capture_output=True, check=True, text=True).stdout.strip().split(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4)


def save(path, rgba):
    h, w, _ = rgba.shape
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}",
                    "-i", "-", path], input=np.ascontiguousarray(rgba).tobytes(), check=True)


def main():
    cut("assets/logos/elysia-silhouette.png", keep_disc=True)
    cut("assets/logos/elysia-silhouette-fox.png", keep_disc=False)


def cut(out, keep_disc):
    with tempfile.TemporaryDirectory() as tmp:
        svg = os.path.join(tmp, "fox.svg")
        text = open(SRC).read()
        disc = [line for line in text.splitlines() if 'fill="#333333"' in line]
        assert len(disc) == 1, "expected one dark disc path in " + SRC
        open(svg, "w").write(text if keep_disc else text.replace(disc[0], ""))
        png = os.path.join(tmp, "fox.png")
        subprocess.run(["magick", "-background", "none", "-density", "300", svg, "-resize", f"{SIZE}x{SIZE}",
                        "PNG32:" + png], check=True)
        a = load(png)[..., 3].astype(np.float64) / 255.0
    a = np.pad(a, PAD)
    inside = a > 0.5
    # signed distance to the shape's edge: inside the fill, out to the ring's edge
    out_d = ndimage.distance_transform_edt(~inside)
    fill = a
    ring = np.clip(RING + 0.5 - out_d, 0.0, 1.0)
    alpha = np.maximum(fill, ring)
    rgb = np.empty(a.shape + (3,))
    for c in range(3):
        # navy inside, white in the ring, blended across the antialiased edge
        rgb[..., c] = NAVY[c] * fill + 255.0 * (1.0 - fill)
    rgba = np.dstack([rgb, alpha * 255.0]).round().clip(0, 255).astype(np.uint8)
    save(out, rgba)
    print(f"{out}: {rgba.shape[1]}x{rgba.shape[0]}")


if __name__ == "__main__":
    main()

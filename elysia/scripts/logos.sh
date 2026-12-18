#!/usr/bin/env bash
# Rasterize the official logos in assets/logos/src (see assets/logos/SOURCES.md)
# into the PNGs the video draws. The PNGs are derived, so git ignores them.
# Needs resvg and ImageMagick. Run from the video's folder: scripts/logos.sh
set -euo pipefail

SRC=assets/logos/src
OUT=assets/logos
mkdir -p "$OUT"

for f in "$SRC"/*.svg; do
  name=$(basename "${f%.svg}")
  if [ "$name" = elysia-wordmark ]; then
    # The wordmark keeps its shape: 1600 × 891.
    resvg -w 1600 "$f" "$OUT/$name.png"
    continue
  fi
  # Every other mark is centred on a transparent 256 × 256 square, so the
  # video can draw any of them at one width.
  resvg -w 512 "$f" "$OUT/tmp-$name.png"
  magick "$OUT/tmp-$name.png" -background none -resize 232x232 -gravity center -extent 256x256 "$OUT/$name.png"
  rm "$OUT/tmp-$name.png"
done

# The dark marks made for light pages, inverted for the dark ring, as the
# Elysia site does in its dark theme.
for name in deno-light expo-light vercel-light; do
  magick "$OUT/$name.png" -channel RGB -negate +channel "$OUT/${name%-light}-dark.png"
done

ls "$OUT"/*.png | wc -l

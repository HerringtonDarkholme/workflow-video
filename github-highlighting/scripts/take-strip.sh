#!/bin/bash
# Stills of the one-take at the given times (ms), tiled 6 across with labels.
# usage: scripts/take-strip.sh OUT.png T1 T2 ...
set -e
out=$1; shift
dir=tmp/take-strip; rm -rf "$dir"; mkdir -p "$dir"
for t in "$@"; do
  hd run --release -- still "${PROJECT:-oneshot}" --at "$t" --out "$dir/$t.png" >/dev/null 2>&1
  magick "$dir/$t.png" -resize 300x -gravity south -background '#1f2633' -splice 0x28 -font ../channel/fonts/Figtree.ttf -fill white -pointsize 20 -annotate +0+4 "$(echo "scale=1; $t/1000" | bc) s" "$dir/l-$t.png"
done
files=(); for t in "$@"; do files+=("$dir/l-$t.png"); done
magick montage -font ../channel/fonts/Figtree.ttf "${files[@]}" -tile 6x -geometry +6+6 -background '#1f2633' "$out"

#!/usr/bin/env bash
# Review strips for the silent sketches: one frame per beat of each scene,
# captioned with its "what changes" row from docs/visual-design.md.
# Run from the video's folder: scripts/sketch-strips.sh [scene-number ...]
set -euo pipefail

SCENE_MS=8000
OUT=review/sketches
TMP=tmp/strips
FONT=../channel/fonts/Figtree.ttf
mkdir -p "$OUT" "$TMP"

# One line per beat: index|slug|title|ms|next_ms|text
awk '
  /^### [0-9][0-9] / { n = $2; slug = $3; title = substr($0, index($0, $4)); beat = 0; next }
  n != "" && /^\| [0-9]+ \|/ {
    split($0, cell, "|"); ms = cell[2] + 0; text = cell[3]
    sub(/^ +/, "", text); sub(/ +$/, "", text); gsub(/\\\|/, "|", text)
    rows[n, beat++] = ms "|" text; count[n] = beat; slugs[n] = slug; titles[n] = title
    if (!(n in seen)) { order[++k] = n; seen[n] = 1 }
  }
  END {
    for (i = 1; i <= k; i++) {
      n = order[i]
      for (b = 0; b < count[n]; b++) {
        split(rows[n, b], r, "|"); nxt = (b + 1 < count[n]) ? rows[n, b + 1] : "8000|"
        split(nxt, q, "|")
        print n "|" slugs[n] "|" titles[n] "|" r[1] "|" q[1] "|" substr(rows[n, b], index(rows[n, b], "|") + 1)
      }
    }
  }
' docs/visual-design.md > "$TMP/beats.txt"

want=" $* "
current=""
frames=()
flush() {
  [ -z "$current" ] && return
  local n slug title
  IFS='|' read -r n slug title <<< "$current"
  magick "${frames[@]}" +append "$TMP/row.png"
  magick -size "$(magick identify -format %w "$TMP/row.png")"x70 xc:'#141A2E' -font "$FONT" -fill '#F2C46D' -pointsize 34 \
    -gravity west -annotate +24+0 "$n  $title" "$TMP/head.png"
  magick "$TMP/head.png" "$TMP/row.png" -append "$OUT/$n-$slug.png"
  echo "$OUT/$n-$slug.png"
}

while IFS='|' read -r n slug title ms next text; do
  if [ "$*" != "" ] && [[ "$want" != *" $n "* ]]; then continue; fi
  key="$n|$slug|$title"
  if [ "$key" != "$current" ]; then flush; current="$key"; frames=(); fi
  at=$(( 10#$n * SCENE_MS + next - 150 ))
  frame="$TMP/$n-$ms.png"
  hd run --release -- still sketches --at "$at" --out "$frame" >/dev/null
  magick "$frame" -resize 640x360 \
    \( -size 640x110 -background '#141A2E' -fill '#E6E9F2' -font "$FONT" -pointsize 17 caption:"$ms ms  ·  $text" \) \
    -append -bordercolor '#0D0F17' -border 4 "$frame"
  frames+=("$frame")
done < "$TMP/beats.txt"
flush

if [ "$*" = "" ]; then
  magick "$OUT"/[0-9][0-9]-*.png -resize 1296x -background '#0D0F17' -append "$OUT/index.png"
  echo "$OUT/index.png"
fi

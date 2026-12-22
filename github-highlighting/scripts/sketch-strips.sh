#!/usr/bin/env bash
# Review strips for the silent sketches: one frame per beat of each scene,
# taken just before the next beat, captioned with its row from
# docs/visual-design.md. Run from the video's folder:
#   scripts/sketch-strips.sh [scene-number ...]
set -euo pipefail

OUT=review/sketches
TMP=tmp/strips
FONT=../channel/fonts/Figtree.ttf
mkdir -p "$OUT" "$TMP"
# Scene lengths in ms, as src/sketch/scenes.hd's lengths().
LENGTHS=(8500 4500 6000 4000 5000 5000 5000 7500 5500 6000)

# One line per beat: scene|title|ms|caption
awk -F'|' '
  /^### [0-9][0-9] / { n = $0; sub(/^### /, "", n); title = n; n = substr(n, 1, 2); next }
  /^## / && !/^### / { n = "" }
  n != "" && /^\| [0-9]+\.[0-9]+ \|/ {
    ms = ($2 + 0) * 1000; text = ""
    for (i = 3; i < NF; i++) { c = $i; gsub(/^ +| +$/, "", c); if (c != "" && c != "—") text = text (text == "" ? "" : "  ·  ") c }
    print n "|" title "|" ms "|" text
  }
' docs/visual-design.md > "$TMP/beats.txt"

start_of() { local s=0 i; for ((i = 0; i < 10#$1 - 1; i++)); do s=$((s + LENGTHS[i])); done; echo $s; }

want=" $* "
rows=(); while IFS= read -r line; do rows+=("$line"); done < "$TMP/beats.txt"
for ((k = 0; k < ${#rows[@]}; k++)); do
  IFS='|' read -r n title ms text <<< "${rows[k]}"
  if [ "$*" != "" ] && [[ "$want" != *" $n "* ]]; then continue; fi
  next=""
  if ((k + 1 < ${#rows[@]})); then IFS='|' read -r n2 _ ms2 _ <<< "${rows[k + 1]}"; [ "$n2" = "$n" ] && next=$ms2; fi
  [ -z "$next" ] && next=${LENGTHS[$((10#$n - 1))]}
  at=$(( $(start_of "$n") + next - 150 ))
  frame="$TMP/$n-$ms.png"
  hd run --release -- still sketches --at "$at" --out "$frame" >/dev/null
  magick "$frame" -resize 360x640 \
    \( -size 360x150 -background '#141A2E' -fill '#E6E9F2' -font "$FONT" -pointsize 15 caption:"$((ms)) ms  ·  $text" \) \
    -append -bordercolor '#0D0F17' -border 4 "$frame"
  echo "$n|$title|$frame" >> "$TMP/frames.txt.new"
done
mv "$TMP/frames.txt.new" "$TMP/frames.txt"

for n in $(cut -d'|' -f1 "$TMP/frames.txt" | uniq); do
  title=$(grep "^$n|" "$TMP/frames.txt" | head -1 | cut -d'|' -f2)
  files=$(grep "^$n|" "$TMP/frames.txt" | cut -d'|' -f3)
  # shellcheck disable=SC2086
  magick $files +append "$TMP/row.png"
  w=$(magick identify -format %w "$TMP/row.png")
  magick -size "${w}x60" xc:'#141A2E' -font "$FONT" -fill '#F2C46D' -pointsize 30 -gravity west -annotate +20+0 "$title" "$TMP/head.png"
  slug=$(echo "$title" | cut -d' ' -f2 | tr 'A-Z' 'a-z')
  magick "$TMP/head.png" "$TMP/row.png" -append "$OUT/$n-$slug.png"
  echo "$OUT/$n-$slug.png"
done

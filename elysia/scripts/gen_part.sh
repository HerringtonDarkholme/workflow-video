#!/bin/bash
# gen_part.sh NAME: generate one part from scripts/parts.tsv through Codex's image tool.
# Writes assets/parts/raw/NAME.png (on flat #0000FF) and the log to tmp/parts/NAME.log.
# Run from the video's folder. Cut out with `hd run cutout_parts -- NAME`.
set -e
name="$1"
row=$(awk -F'|' -v n="$name" '$1==n' scripts/parts.tsv)
[ -n "$row" ] || { echo "no part $name in scripts/parts.tsv"; exit 1; }
IFS='|' read -r _ size scene desc <<< "$row"
mkdir -p tmp/parts assets/parts/raw
D=$PWD/review/design
codex exec --skip-git-repo-check --sandbox workspace-write -C "$PWD/assets/parts/raw" \
  -i "$D/docs/D1-docs-flat.png" -i "$D/scenes-d1/$scene.png" -- "Use your image generation tool to create one image at $size, then save it as the file $name.png in the current directory. Do not write any other files.

One single object for an animated explainer, to be cut out and animated in code. It is a part, never a scene.
OBJECT: $desc
STYLE: match the attached images exactly. The first is the approved master frame and the second is the scene this object comes from: refined, calm, premium flat illustration on a white documentation page, soft fills, fine thin outlines, gentle soft shading, never toy-like, never glossy, never cute. Draw the object as it looks in the second image, but alone and without any text.
FRAMING: the object alone, centred, filling about 75% of the image, nothing touching the edges, seen straight on as in the scene. BACKGROUND: one flat, pure, saturated blue (#0000FF) everywhere around the object, with no gradient, no shadow, no floor, no glow and no texture on the background. No text, no letters, no numbers, no logos." < /dev/null > "tmp/parts/$name.log" 2>&1
ls -la "assets/parts/raw/$name.png"

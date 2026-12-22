#!/bin/bash
# gen_greeting.sh: generate Miku waving hello for the closing greeting through
# Codex's image tool, in the style of the owner's sample (assets/art/raw/
# miku-sample.png), on flat #00FF00. Writes assets/art/raw/miku-greet.png.
# Cut out with `hd run cutout_green -- NAME`. Run from the video's folder.
set -e
mkdir -p tmp/parts
A=$PWD/assets/art
codex exec --skip-git-repo-check --sandbox workspace-write -C "$A/raw" \
  -i "$A/raw/miku-sample.png" -i "$A/mascot-stand.png" -- "Use your image generation tool to create one image at 1024x1536, then save it as the file miku-greet.png in the current directory. Do not write any other files.

CHARACTER: the girl in the first attached image, exactly as she is drawn there: the same soft, delicate anime illustration style and painting, the same face, red glasses, black headset with pink ear cups and mic, long teal hair in two braids with dark ribbons, grey sleeveless shirt with teal tie and frills, black detached sleeves with teal trim, black pleated skirt with teal trim, black thigh-high stockings.
POSE: full body, standing, from head to shoes, turned slightly toward the viewer's right as if greeting a friend standing to her right. She waves hello with her raised hand open, palm out, the other hand relaxed by her side. A warm, happy, open-mouthed smile.
The second attached image is that friend (a fox girl, drawn about the same height); it is for scale and mood only: do not draw her.
FRAMING: the girl alone, centred, filling about 85% of the image height, nothing touching the edges. BACKGROUND: one flat, pure, saturated green (#00FF00) everywhere around her, with no gradient, no shadow, no floor, no glow, no texture. No text, no letters, no logos." < /dev/null > tmp/parts/miku-greet.log 2>&1
ls -la "$A/raw/miku-greet.png"

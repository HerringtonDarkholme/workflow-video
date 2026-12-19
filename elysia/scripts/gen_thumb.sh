#!/bin/bash
# gen_thumb.sh: generate the "JS beats Rust?" YouTube thumbnail
# through Codex's image tool: a guess-who reveal, the logo's silhouette on a light
# burst, and "JavaScript / BEATS / RUST?" on a dark half (the owner's brief,
# 2026-12-19). Run from the video's folder. Gather the inputs first:
#   mkdir -p tmp/thumb
#   magick assets/logos/elysia-silhouette.png -background "#FCFBFD" -flatten -resize 1024x tmp/thumb/silhouette.png
#   magick -background none -density 300 assets/logos/src/elysia.svg -resize 1024x1024 PNG32:tmp/thumb/elysia-logo.png
#   cp assets/logos/wordmark/e_solo.png tmp/thumb/elysia-e.png
# Writes tmp/thumb/thumb-gpt.png (1536x1024). Crop it to 16:9 (release/upload.md).
# The core sits in the middle 4:3, so the crop and YouTube's 4:3 surfaces keep it.
set -e
T=$PWD/tmp/thumb
codex exec --skip-git-repo-check --sandbox workspace-write -C "$T" \
  -i "$T/silhouette.png" -i "$T/elysia-logo.png" -i "$T/elysia-e.png" -- "Use your image generation tool to create one image at 1536x1024, then save it as the file thumb-gpt.png in the current directory. Do not write any other files.

A YouTube thumbnail for a tech video titled \"A JS Weeb Framework Beats Rust?\". The joke is a guess-who quiz reveal: a mystery framework shown only as a big silhouette bursting out of a flash of light, beside the question \"JavaScript beats Rust?\". Polished and bold, like a high-end anime quiz-show title card. Original design: no franchise logos, characters or lettering from any existing show or game.

COMPOSITION: the image is split diagonally into two halves with a jagged, energetic edge running from top-centre to bottom-centre.
- LEFT HALF, light: a brilliant white flash behind the silhouette, with sharp radiating light streaks and speed lines bursting outward, tinted in Elysia's soft aurora colours (sky blue #60a5fa, orchid pink #e879f9, mint #5eead4) fading to white at the centre.
- RIGHT HALF, dark: deep navy (#1E1838), with diagonal speed streaks and a faint glow in burnt orange and ember red running toward the edge, as if the burst crashes into it.

SILHOUETTE (left half, large: about 70% of the image height): the first attached image, exactly that outline: a round disc with two pointed fox ears over its top rim and a curled tail notch at the bottom right. Solid deep navy, almost black (#14102A), with a thin crisp white rim light along its edge. No eyes, face or inner detail; don't reveal what is inside. The second attached image is the logo it hides, for reference only: don't draw it.

LABEL (above the silhouette, centred over it, on the light half): \"THIS WEEB FRAMEWORK\", in a clean semi-bold sans-serif, all caps, letter-spaced, slate (#4A4466), clearly readable. In \"WEEB\", the second E alone is not set in that font: it is the letter from the third attached image, Elysia's logo E, drawn exactly like that image: its chunky, rounded, hand-lettered shape, sky blue (#98CEFF), with a white edge and a soft lilac (#EBC0FF) shadow, a little larger than the other letters and tilted slightly. It is the only coloured letter in the label.

HEADLINE (right half, on the dark navy, very large, left-aligned, three lines, exactly these words):
\"JavaScript\" in JavaScript's yellow (#F7DF1E), with that exact capitalisation (capital J, capital S);
\"BEATS\" in white;
\"RUST?\" in bright rust orange (#F0602A).
A heavy, modern geometric sans (like Figtree Black or Inter Black), tight letter spacing, flat solid colours, each line with a thin dark outline and a subtle drop shadow for punch. \"BEATS\" and \"RUST?\" are the biggest; \"JavaScript\" may be a little smaller so it fits the same width.
No other text, letters, numbers or logos anywhere. Spell every word exactly.

SAFE AREA, strict, in pixels of the 1536x1024 image: every piece of text and the whole silhouette sit between x = 240 and x = 1290, and between y = 150 and y = 874. The headline's right end (the end of \"JavaScript\" and the \"?\" of \"RUST?\") must be at x = 1290 or less, and the label's first letter at x = 240 or more. The image will be cropped to 16:9 and shown at 4:3, so anything outside that box is lost. Outside it there is only background: the burst on the left, the dark streaks on the right. Keep the silhouette and headline large within the box: the silhouette about 60% of the image height, the headline about the same height as the silhouette.

STYLE: crisp, high contrast, dynamic, premium; clean vector edges; it must read clearly at phone size. Not childish: no cartoon mascots, confetti, glitter, stickers or bubble letters." < /dev/null > "$T/thumb-gpt.log" 2>&1
ls -la "$T/thumb-gpt.png"

#!/bin/sh
# Build the sound vocabulary (scripts/sound_design.py), render the film,
# bring its sound to −14 LUFS (nippo doesn't export Loudness, so ffmpeg's
# two-pass loudnorm does it) into tmp/durable_execution.voice.mp4, lay the
# music under it into durable_execution.mp4 (the one master), then make the
# upload files.
set -e
cd "$(dirname "$0")/.."
../papers/projects/hd-intro/scripts/py.sh scripts/sound_design.py
# the channel intro's plate, which the film plays as footage
hd run --release -- render channel_intro --variant 6 --out assets/channel/intro-plate.mp4
hd run --release -- render durable_execution --out tmp/durable_execution.raw.mp4
m=$(ffmpeg -nostats -i tmp/durable_execution.raw.mp4 -vn -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
v(){ echo "$m" | sed -n "s/.*\"$1\" : \"\\(.*\\)\".*/\\1/p"; }
ffmpeg -v error -y -i tmp/durable_execution.raw.mp4 -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" \
  -c:a aac -b:a 192k -movflags +faststart tmp/durable_execution.voice.mp4
python3 scripts/music_mix.py
python3 scripts/package.py
hd run --release -- still durable_thumb --at 0 --out thumbnail.png

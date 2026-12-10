#!/bin/sh
# Render the vertical shorts one small piece at a time, and finish their
# sound like scripts/master.sh does for the film.
#
#     scripts/shorts.sh short_workflow  # one short
#     scripts/shorts.sh                 # all four, one after another
#
# A whole short in one render wedged the GPU on 2026-12-09, so each short
# renders as 5 s silent picture chunks (variants 2 on, src/shorts/reel.hd),
# one at a time. A chunk that stops using the CPU for 10 s is killed, and
# the script stops there and names it. The sound renders on
# its own (variant 1, a 16×16 blank picture). Then the chunks are joined,
# the sound goes under them, picture and voice play at SPEED (1.2×, which
# keeps each short under 30 s), the voice is set to -14 LUFS (two-pass
# loudnorm), and the Chill Wave bed goes 25 dB under it at normal speed.
#
# Narration first: ../papers/projects/hd-intro/scripts/py.sh scripts/shorts.py
set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/chunks release/shorts

gpu() { ioreg -r -d 1 -w 0 -c IOAccelerator | sed -n 's/.*"Device Utilization %"=\([0-9]*\).*/\1/p' | head -1; }

# ioreg's utilization reads 100 % even while renders run fine (seen
# 2026-12-09), so it is only reported, never waited on.
idle_gpu() { :; }

SPEED=1.2

render() { WATCHDOG_IDLE=10 scripts/watchdog.sh hd run --release -- render "$@" >/dev/null; }

names=${*:-short_workflow short_process short_tools short_how}
i=0
for n in $names; do
  count=$(hd run --release -- render "$n" --variant 9999 --out /dev/null 2>&1 | sed -n 's/.* has \([0-9]*\) videos.*/\1/p')
  chunks=$((count - 2))
  echo "$n: $chunks chunks"
  idle_gpu
  render "$n" --variant 1 --out "tmp/$n.sound.mp4" || { echo "$n: the sound render stalled" >&2; exit 4; }
  : > "tmp/chunks/$n.txt"
  k=2
  while [ $k -lt "$count" ]; do
    idle_gpu
    out="tmp/chunks/$n-$(printf %02d $k).mp4"
    if ! render "$n" --variant $k --out "$out"; then
      echo "$n: chunk $((k - 1)) of $chunks ($(( (k - 2) * 5 ))–$(( (k - 1) * 5 )) s) stalled; stopped" >&2
      exit 5
    fi
    echo "  chunk $((k - 1))/$chunks ok, GPU $(gpu)%"
    echo "file '$(pwd)/$out'" >> "tmp/chunks/$n.txt"
    k=$((k + 1))
  done
  ffmpeg -y -v error -f concat -safe 0 -i "tmp/chunks/$n.txt" -i "tmp/$n.sound.mp4" -map 0:v -map 1:a -c copy "tmp/$n.raw.mp4"
  ffmpeg -y -v error -i "tmp/$n.raw.mp4" -filter_complex "[0:v]setpts=PTS/$SPEED,fps=30[v];[0:a]atempo=$SPEED[a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
    -c:a pcm_s16le -f mov "tmp/$n.fast.mov"
  m=$(ffmpeg -nostats -i "tmp/$n.fast.mov" -vn -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  v() { echo "$m" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
  ffmpeg -y -v error -i "tmp/$n.fast.mov" -c:v copy \
    -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" \
    -c:a aac -b:a 192k "tmp/$n.voice.mp4"
  len=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "tmp/$n.voice.mp4")
  # each short starts the bed somewhere else in the track
  from=$((i * 35 % 200))
  ffmpeg -y -v error -i "tmp/$n.voice.mp4" -ss "$from" -i assets/audio/chill-wave.mp3 \
    -filter_complex "[1:a]atrim=0:$len,asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st=$(echo "$len - 1.2" | bc):d=1.2,volume=-25dB[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=false[out]" \
    -map 0:v -map "[out]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "release/shorts/$n.mp4"
  echo "$n done: $(ffmpeg -nostats -i "release/shorts/$n.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I:|Peak:)' | tr -s ' ' | tr '\n' ' ')"
  i=$((i + 1))
done

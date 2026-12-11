#!/bin/sh
# Log GPU utilization, GPU memory, GPU recoveries and the render running,
# once a second (from ioreg's IOAccelerator statistics; no sudo needed).
#
#     ../channel/scripts/gpumon.sh > tmp/gpu.log &    # from a video's folder
while :; do
  r=$(ioreg -r -d 1 -w 0 -c IOAccelerator)
  v() { echo "$r" | sed -n "s/.*\"$1\"=\([0-9]*\).*/\1/p" | head -1; }
  job=$(ps -Ao command | sed -n 's/^hd run --release -- \(render\|still\) \([a-z_]*\) --\([a-z]*\) \([0-9]*\).*/\2#\4/p' | head -1)
  echo "$(date +%T) dev=$(v 'Device Utilization %')% rend=$(v 'Renderer Utilization %')% mem=$(( $(v 'In use system memory') / 1048576 ))MB recov=$(v recoveryCount) ${job:-idle}"
  sleep 1
done

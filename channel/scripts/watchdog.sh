#!/bin/sh
# Run a command and kill it (and everything it started) if the whole
# process tree sits under 1 % CPU for WATCHDOG_IDLE seconds in a row
# (default 20): a GPU hang shows as a renderer and an ffmpeg that both stop
# using the CPU. Exits 124 when it kills.
"$@" &
pid=$!
limit=${WATCHDOG_IDLE:-20}

# The pids of `pid` and all its descendants.
tree() {
  ps -A -o pid=,ppid= | awk -v root="$1" '
    { parent[$1] = $2 }
    END {
      keep[root] = 1; changed = 1
      while (changed) { changed = 0; for (p in parent) if (!(p in keep) && (parent[p] in keep)) { keep[p] = 1; changed = 1 } }
      for (p in keep) print p
    }'
}

idle=0
while kill -0 $pid 2>/dev/null; do
  sleep 2
  pids=$(tree $pid | tr '\n' ',' | sed 's/,$//')
  cpu=$(ps -o pcpu= -p "$pids" 2>/dev/null | awk '{s += $1} END {print s + 0}')
  if [ "$(echo "$cpu > 1" | bc)" = 1 ]; then idle=0; else idle=$((idle + 2)); fi
  if [ $idle -ge "$limit" ]; then
    echo "watchdog: no CPU for $limit s, killing $(echo "$pids" | tr ',' ' ')" >&2
    for p in $(echo "$pids" | tr ',' ' '); do kill -9 "$p" 2>/dev/null; done
    exit 124
  fi
done
wait $pid

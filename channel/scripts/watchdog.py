"""Run a command in its own process group; SIGKILL it on critical memory pressure, low reclaimable memory, or timeout."""
import argparse, os, re, signal, subprocess, time
def reclaimable_gb():
    out = subprocess.run(["vm_stat"], capture_output=True, text=True).stdout
    pages = sum(int(re.search(rf"{k}:\s+(\d+)", out).group(1)) for k in ("Pages free", "Pages inactive", "Pages speculative"))
    return pages * 16384 / 1e9
def pressure():
    return int(subprocess.run(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"], capture_output=True, text=True).stdout)
ap = argparse.ArgumentParser(); ap.add_argument("--min-gb", type=float, default=4); ap.add_argument("--timeout", type=float, default=600); ap.add_argument("--ignore-pressure", action="store_true")
ap.add_argument("cmd", nargs=argparse.REMAINDER); a = ap.parse_args(); cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd
t0 = time.time(); lo, hi = reclaimable_gb(), pressure(); print(f"[watchdog] start: reclaimable {lo:.1f} GB, pressure {hi}", flush=True)
p = subprocess.Popen(cmd, start_new_session=True); why = None
while p.poll() is None:
    r, pr = reclaimable_gb(), pressure(); lo, hi = min(lo, r), max(hi, pr)
    why = "pressure critical" if pr >= 4 and not a.ignore_pressure else f"reclaimable {r:.1f} GB" if r < a.min_gb else "timeout" if time.time() - t0 > a.timeout else None
    if why: os.killpg(p.pid, signal.SIGKILL); p.wait(); break
    time.sleep(0.5)
print(f"[watchdog] end: exit {p.returncode}, killed: {why or 'no'}, {time.time()-t0:.1f}s, min reclaimable {lo:.1f} GB, max pressure {hi}", flush=True)
raise SystemExit(p.returncode)

#!/usr/bin/env python3
"""Bed mesh where every point is approached moving +X (same as homing), so
X-carriage tilt hysteresis doesn't stripe the mesh. Writes [bed_mesh default]
into printer.cfg's SAVE_CONFIG block, then FIRMWARE_RESTART.
Run on the Pi:  python3 onedir_mesh.py"""
import json, os, re, time, urllib.request, urllib.parse
B = "http://127.0.0.1:7125"
CFG = os.path.expanduser("~/printer_data/config/printer.cfg")
XOFF = -45.0                      # bltouch x_offset
MIN, MAX, N = (15.0, 30.0), (190.0, 205.0), 5
SAMPLES, RUNUP = 2, 25.0

def gcode(s):
    t0 = time.time()
    urllib.request.urlopen(urllib.request.Request(
        B + "/printer/gcode/script?script=" + urllib.parse.quote(s), method="POST"), timeout=600).read()
    store = json.load(urllib.request.urlopen(B + "/server/gcode_store?count=30"))["result"]["gcode_store"]
    return [m["message"] for m in store if m["time"] >= t0 - 0.5]

def probe_at(px, py):
    nx = px - XOFF
    zs = []
    for _ in range(SAMPLES):
        gcode(f"G90\nG1 Z5 F180\nG1 X{max(nx-RUNUP, 0):.3f} Y{py:.3f} F3000\nG1 X{nx:.3f} F3000")
        out = gcode("PROBE")
        z = [float(m) for l in out for m in re.findall(r"estimate contact at z=(-?[0-9.]+)", l)]
        zs.append(z[-1])
    return sum(zs) / len(zs), max(zs) - min(zs)

gcode("G28")
xs = [MIN[0] + i * (MAX[0] - MIN[0]) / (N - 1) for i in range(N)]
ys = [MIN[1] + i * (MAX[1] - MIN[1]) / (N - 1) for i in range(N)]
rows = []
for py in ys:
    row = []
    for px in xs:
        z, spread = probe_at(px, py)
        row.append(z)
        print(f"{px:7.2f} {py:7.2f}  z={z:+.4f}  spread={spread:.4f}", flush=True)
    rows.append(row)
gcode("G1 Z10 F180")

for r in reversed(rows):
    print(" ".join(f"{v:+.3f}" for v in r))
flat = [v for r in rows for v in r]
print("range", round(max(flat) - min(flat), 3))

txt = open(CFG).read()
pts = "#*# points =\n" + "".join("#*# \t  " + ", ".join(f"{v:.6f}" for v in r) + "\n" for r in rows)
new, n = re.subn(r"(#\*# \[bed_mesh default\]\n#\*# version = 1\n)#\*# points =\n(?:#\*# \t.*\n)+", lambda m: m.group(1) + pts, txt)
assert n == 1, "mesh block not found"
open(CFG + ".premesh", "w").write(txt)
open(CFG, "w").write(new)
urllib.request.urlopen(urllib.request.Request(B + "/printer/firmware_restart", method="POST")).read()
print("saved to printer.cfg (backup printer.cfg.premesh), firmware restarted")

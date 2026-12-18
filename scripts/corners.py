#!/usr/bin/env python3
"""Probe the 4 bed-knob corners (+ centre), each approached moving +X.
Usage on the Pi: python3 corners.py [home]"""
import json, re, sys, time, urllib.request, urllib.parse
B = "http://127.0.0.1:7125"; XOFF = -45.0; RUNUP = 25.0; SAMPLES = 2
PTS = [("front-left", 30, 30), ("front-right", 190, 30), ("back-right", 190, 205), ("back-left", 30, 205), ("centre", 117.5, 117.5)]
def gcode(s):
    t0 = time.time()
    urllib.request.urlopen(urllib.request.Request(B + "/printer/gcode/script?script=" + urllib.parse.quote(s), method="POST"), timeout=600).read()
    st = json.load(urllib.request.urlopen(B + "/server/gcode_store?count=30"))["result"]["gcode_store"]
    return [m["message"] for m in st if m["time"] >= t0 - 0.5]
if "home" in sys.argv: gcode("SET_GCODE_OFFSET Z=0\nBED_MESH_CLEAR\nG28")
else: gcode("BED_MESH_CLEAR")
res = {}
for name, px, py in PTS:
    nx = px - XOFF; zs = []
    for _ in range(SAMPLES):
        gcode(f"G90\nG1 Z5 F180\nG1 X{max(nx-RUNUP,0):.2f} Y{py:.2f} F3000\nG1 X{nx:.2f} F3000")
        out = gcode("PROBE")
        zs += [float(z) for l in out for z in re.findall(r"estimate contact at z=(-?[0-9.]+)", l)][-1:]
    res[name] = sum(zs) / len(zs)
gcode("G1 Z10 F180")
c = res["centre"]
for n in ("back-left", "back-right", "front-left", "front-right"):
    print(f"{n:12s} {res[n]-c:+.3f}")

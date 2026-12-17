#!/usr/bin/env bash
# Fix up a Cura .gcode for this Ender 3 (Marlin): drop the stray "M92 E135;"
# from the old Cura start code, print at 215 °C, and slow the first layer to
# 15 mm/s (F1200 -> F900). Writes a new file; the input is left untouched.
#
#   scripts/patch_gcode.sh IN.gcode OUT.GCO
set -euo pipefail
in=$1 out=$2
[ -e "$out" ] && { echo "refusing to overwrite $out" >&2; exit 1; }
awk '
/^M92 E135;$/                 {next}
/^M104 S2[0-9][0-9]$/ && !h1  {print "M104 S215"; h1=1; next}
/^M109 S2[0-9][0-9]$/ && !h2  {print "M109 S215"; h2=1; next}
/^;LAYER:0$/                  {l0=1}
/^;LAYER:1$/                  {l0=0}
l0 && /^G1 F1200 /            {sub(/^G1 F1200 /, "G1 F900 ")}
{print}' "$in" > "$out"
grep -q '^M420 S1' "$out" || echo "WARNING: no M420 S1 (bed mesh) after G28 in $out" >&2
echo "wrote $out"

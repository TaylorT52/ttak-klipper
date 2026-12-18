# Cura .gcode -> this Ender 3 under Klipper. Usage:
#   awk -f scripts/patch_klipper.awk [-v first=220] IN.gcode > OUT.gcode
# - nozzle: first layer at `first` C (default 215), then 215 C from layer 1
# - first layer: F1200 lines -> F900 (15 mm/s); slower small-feature lines untouched
# - retraction +1 mm, and 0.4 mm Z hop on every retracted travel
function eval_(s){ return (match(s,/ E-?[0-9.]+/) ? substr(s,RSTART+2,RLENGTH-2)+0 : "") }
BEGIN{ if (first == "") first = 215 }
/^PRINT_START /{sub(/EXTRUDER=[0-9.]+/,"EXTRUDER=" first)}
/^M104 S2[0-9][0-9]$/ && !h{$0="M104 S215";h=1}
/^;LAYER:0$/{l0=1} /^;LAYER:1$/{l0=0}
l0 && /^G1 F1200 /{sub(/^G1 F1200 /,"G1 F900 ")}
/^G92 E0/{lastE=0}
/^G1 F[0-9]+ E-?[0-9.]+$/ {
  e=eval_($0)
  if (e < lastE) { sub(/ E-?[0-9.]+$/, sprintf(" E%.5f", e-1)); print; print "G91"; print "G1 Z0.4 F600"; print "G90"; hop=1; next }
  if (hop) { print "G91"; print "G1 Z-0.4 F600"; print "G90" }
  hop=0; lastE=e; print; next
}
/^G[01] / && / Z[0-9.]/ { hop=0 }
/^G1 / && / E-?[0-9.]+/ { lastE=eval_($0) }
{print}

# Cura .gcode -> this Ender 3 under Klipper. Usage:
#   awk -f scripts/patch_klipper.awk [-v first=220] [-v hopmin=5] IN.gcode > OUT.gcode
# - nozzle: first layer at `first` C (default 215), then 215 C from layer 1
# - first layer: F1200 lines -> F900 (15 mm/s); slower small-feature lines untouched
# - retraction +1 mm, and 0.4 mm Z hop on every retracted travel
# - hopmin: also Z hop on unretracted (combed) travels longer than hopmin mm,
#   so the nozzle can't catch a curled edge and knock the part off (off by default;
#   each hop costs ~0.35 s because Z is capped at 3 mm/s)
function eval_(s){ return (match(s,/ E-?[0-9.]+/) ? substr(s,RSTART+2,RLENGTH-2)+0 : "") }
function num(s, k){ return (match(s, " " k "-?[0-9.]+") ? substr(s,RSTART+2,RLENGTH-2)+0 : "") }
function up(){ print "G91"; print "G1 Z0.4 F600"; print "G90"; hop=1 }
function down(){ print "G91"; print "G1 Z-0.4 F600"; print "G90"; hop=0 }
BEGIN{ if (first == "") first = 215; hopmin += 0 }
/^PRINT_START /{sub(/EXTRUDER=[0-9.]+/,"EXTRUDER=" first)}
/^M104 S2[0-9][0-9]$/ && !h{$0="M104 S215";h=1}
/^;LAYER:0$/{l0=1} /^;LAYER:1$/{l0=0}
l0 && /^G1 F1200 /{sub(/^G1 F1200 /,"G1 F900 ")}
/^G92 E0/{lastE=0}
/^G1 F[0-9]+ E-?[0-9.]+$/ {
  e=eval_($0)
  if (e < lastE) { sub(/ E-?[0-9.]+$/, sprintf(" E%.5f", e-1)); print; if (!hop) up(); next }
  if (hop) down()
  lastE=e; print; next
}
/^G[01] / && / Z[0-9.]/ { hop=0 }
/^G[01] / {
  nx=num($0,"X"); ny=num($0,"Y")
  if (/^G0 / && hopmin > 0 && !hop && !/ Z[0-9.]/ && (nx != "" || ny != "")) {
    tx=(nx==""?x:nx); ty=(ny==""?y:ny)
    if (sqrt((tx-x)^2+(ty-y)^2) > hopmin) up()
  }
  if (/^G1 / && / E-?[0-9.]+/ && hop && (nx != "" || ny != "")) down()
  if (nx != "") x=nx; if (ny != "") y=ny
}
/^G1 / && / E-?[0-9.]+/ { lastE=eval_($0) }
{print}

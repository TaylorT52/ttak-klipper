# ttak-klipper

Config and notes for my Ender 3: moving from Marlin to Klipper, with a Pi camera.

## Hardware

| Part | Detail |
|---|---|
| Printer | Original Creality Ender 3 (stock LCD with knob) |
| Mainboard | Creality V4.2.2, **STM32F103RC**, stepper drivers HR4988 (A4988-compatible, marked "C") |
| Probe | BLTouch on the dedicated 5-pin port: probe signal **PB1**, servo **PB0** |
| Z endstop | **Unplugged.** The BLTouch homes Z. |
| Hotend | Replacement hotend, PLA at 215 °C |
| Host | Raspberry Pi 4B, `ttam-pi-printer.local`, MainsailOS (Klipper + Moonraker + Mainsail + Crowsnest) |
| Camera | Raspberry Pi Camera v2.1 on a top-rail mount (all-M3 Thingiverse remix) |

## Current Marlin calibration (to carry over to Klipper)

| Setting | Value |
|---|---|
| Probe offset (nozzle → probe) | X −45, Y 0 |
| Z offset | about −2.50 (tuned live with babystep; check `M851`) |
| E-steps | **135** (calibrated; it was the `M92 E135` in the old Cura start code). Klipper `rotation_distance: 23.704`. Stock 93 under-extrudes about 30%. |
| Mesh | 5×5 bilinear, probe area X15–190, Y30–205 (Y10 fails at the front edge) |
| Bed | Trammed 2026-12-17: **clockwise from above raises a corner** (~0.35 mm/turn). Mesh spread ~1.2 mm, mostly a dip in the middle. |

## Layout

- `marlin-backup/` holds the Marlin 2.1.3 build in use now: `Configuration.h` / `_adv.h`, diffs against stock, and the flashed `.bin` (SHA-256 `acea826f…3371`). To go back, copy the bin to the SD card under a **new** filename and power-cycle.
- `scripts/`:
  - `gcode.py` sends G-code over USB.
  - `stream.py` prints over USB. USB drops when the bed heater kicks on, so print from SD instead.
  - `patch_gcode.sh` applies the per-file Cura fixes.
- `klipper/`, `crowsnest/`, `moonraker/` will hold the configs from the Pi as they're set up.

## Gotchas

- Under Klipper, Cura's start G-code is just `PRINT_START BED=... EXTRUDER=...` and the end G-code is `PRINT_END`. The extruder calibration (135 steps/mm) lives in `printer.cfg`, not in Cura.
- If first layers won't stick even with the nozzle close, suspect under-extrusion before the Z offset. Raise Flow to 150% in Mainsail as a quick test.
- With USB plugged in, the board stays powered from the Pi or laptop. Unplug USB before flashing firmware from SD.
- Firmware flashes only from an SD file whose name hasn't been used before.
- Give printer SD files short, unique names (for example `FLAT1.GCO`). Similar long names got mixed up, so the printer opened the wrong file.
- Never commit Wi-Fi passwords or Moonraker API keys.

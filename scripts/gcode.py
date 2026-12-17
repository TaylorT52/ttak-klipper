#!/usr/bin/env python3
"""Send G-code lines to the printer and print replies. Usage: gcode.py 'M115' 'M503' ...
Each command waits for 'ok' (up to --timeout seconds, longer for homing/probing)."""
import sys, time, argparse, serial

p = argparse.ArgumentParser()
p.add_argument('cmds', nargs='+')
p.add_argument('--port', default='/dev/cu.usbserial-2140')
p.add_argument('--timeout', type=float, default=15)
a = p.parse_args()

s = serial.Serial(a.port, 115200, timeout=0.2)
s.dtr = False
time.sleep(1.5)
s.reset_input_buffer()
for cmd in a.cmds:
    print(f'>>> {cmd}', flush=True)
    s.write((cmd + '\n').encode())
    deadline = time.time() + a.timeout
    while time.time() < deadline:
        line = s.readline().decode(errors='replace').strip()
        if not line:
            continue
        if line.startswith('echo:busy'):
            deadline = time.time() + a.timeout
            continue
        print(line, flush=True)
        if line == 'ok' or line.startswith('ok '):
            break
    else:
        print('!!! no ok within timeout', flush=True)
s.close()

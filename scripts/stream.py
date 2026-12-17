#!/usr/bin/env python3
"""Stream a G-code file to Marlin over USB with line numbers + checksums.
Usage: stream.py FILE [--port P]. Progress goes to stdout; touch STOP file to abort."""
import sys, time, argparse, os, serial

p = argparse.ArgumentParser()
p.add_argument('file')
p.add_argument('--port', default='/dev/cu.usbserial-2140')
a = p.parse_args()
STOP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'STOP')
if os.path.exists(STOP):
    os.remove(STOP)

lines = []
for raw in open(a.file, errors='replace'):
    cmd = raw.split(';', 1)[0].strip()
    if cmd:
        lines.append(cmd)
total = len(lines)

def framed(n, cmd):
    s = f'N{n} {cmd}'
    cs = 0
    for ch in s.encode():
        cs ^= ch
    return f'{s}*{cs}\n'.encode()

s = serial.Serial(a.port, 115200, timeout=1)
s.dtr = False
time.sleep(1.5)
s.reset_input_buffer()

def send(n, cmd):
    s.write(framed(n, cmd))

def wait_ok(n):
    """Return None on ok, or the line number Marlin asked to resend."""
    resend = None
    last = time.time()
    while True:
        line = s.readline().decode(errors='replace').strip()
        if not line:
            if time.time() - last > 600:
                print('!!! no reply for 10 min, giving up', flush=True)
                sys.exit(2)
            continue
        last = time.time()
        if line.startswith('echo:busy'):
            continue
        low = line.lower()
        if low.startswith('resend:') or low.startswith('rs'):
            try:
                resend = int(line.split(':')[-1].strip().split()[0])
            except ValueError:
                pass
            continue
        if line.startswith('Error'):
            print(line, flush=True)
            if 'Printer halted' in line or 'kill' in low:
                sys.exit(3)
            continue
        if line == 'ok' or line.startswith('ok '):
            return resend
        if line.startswith((' T:', 'T:')) or 'T:' in line[:4]:
            print(time.strftime('%H:%M:%S'), line, flush=True)

send(0, 'M110 N0')
wait_ok(0)
start = time.time()
i = 0
last_report = 0
while i < total:
    if os.path.exists(STOP):
        print('!!! STOP file found, aborting', flush=True)
        for n, c in enumerate(['M104 S0', 'M140 S0', 'M107', 'G91', 'G1 Z10 F600', 'G90', 'M84'], start=i + 1):
            send(n, c); wait_ok(n)
        sys.exit(1)
    n = i + 1
    send(n, lines[i])
    r = wait_ok(n)
    if r is not None and r <= n:
        print(f'resend from N{r}', flush=True)
        i = r - 1
        continue
    i += 1
    if time.time() - last_report > 60 or i == total:
        last_report = time.time()
        el = time.time() - start
        print(f'{time.strftime("%H:%M:%S")} {i}/{total} ({100*i/total:.1f}%) elapsed {el/60:.0f} min', flush=True)
print('DONE', flush=True)
s.close()

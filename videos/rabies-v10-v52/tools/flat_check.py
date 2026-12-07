#!/usr/bin/env python3
"""flat_check §11.2: grid 8x8, simpangan baku luminans per sel.
GAGAL bila >15% sel di bawah ambang 0.02 (sel intentional_flat dikecualikan via arg)."""
import sys
from PIL import Image
import math

def flat_check(path, intentional=()):
    im = Image.open(path).convert('L')
    w, h = im.size
    px = im.load()
    flat = []
    for gy in range(8):
        for gx in range(8):
            if (gx, gy) in intentional:
                continue
            vals = []
            x0, x1 = gx * w // 8, (gx + 1) * w // 8
            y0, y1 = gy * h // 8, (gy + 1) * h // 8
            step = max(1, (x1 - x0) // 40)
            for y in range(y0, y1, step):
                for x in range(x0, x1, step):
                    vals.append(px[x, y] / 255)
            mean = sum(vals) / len(vals)
            sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / len(vals))
            if sd < 0.02:
                flat.append((gx, gy, round(sd, 4)))
    total = 64 - len(intentional)
    pct = len(flat) / total * 100
    ok = pct <= 15
    print(f"FLAT_CHECK {path} {w}x{h} sel_datar={len(flat)}/{total} ({pct:.1f}%) "
          f"{'LULUS' if ok else 'GAGAL'} {flat}")
    return ok

if __name__ == '__main__':
    ok = all(flat_check(p) for p in sys.argv[1:])
    sys.exit(0 if ok else 1)

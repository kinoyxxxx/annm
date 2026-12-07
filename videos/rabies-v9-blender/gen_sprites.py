#!/usr/bin/env python3
"""Generate sprite aktor per frame: gen_sprites.py <shot> <f0> <f1>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots as SH
import sprites

HERE = os.path.dirname(os.path.abspath(__file__))


def gen(shot, f0, f1):
    out = os.path.join(HERE, "sprites")
    os.makedirs(out, exist_ok=True)
    start, count = SH.STARTS[shot - 1], SH.FRAMES[shot - 1]
    for i, a in enumerate(SH.SHOTS[shot]["actors"]):
        for f in range(f0, f1 + 1):
            t = (f - start) / max(1, count - 1)
            pose, phase, expr = a["pose"](t)
            img = sprites.draw(a["kind"], pose, phase, expr)
            img.save(os.path.join(out, f"S{shot:02d}_a{i}_{f:04d}.png"))
    print(f"sprites S{shot:02d} {f0}-{f1} ok")


if __name__ == "__main__":
    gen(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))

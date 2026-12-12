"""Run a disc in DuckStation with timed button presses and window screenshots.
    python -X utf8 -I tools/ds_run.py DISC.cue OUTDIR --press 1200:start,1500:circle --shots FROM:UNTIL:EVERY
Frames are the game's own VSync counter ($8003A214, counts from the game's start), so timing does not depend on
how fast DuckStation runs. --wall: use wall-clock time instead (before the game has started).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import struct
import ds_gdb

VCOUNT = 0x8003A214

PAD_FRAMES = 8


def main():
    a = sys.argv[1:]
    disc, out = a[0], a[1]
    presses = []
    if "--press" in a:
        for p in a[a.index("--press") + 1].split(","):
            f, b = p.split(":")
            presses.append((int(f), b))
    s0, s1, st = (int(x) for x in a[a.index("--shots") + 1].split(":"))
    os.makedirs(out, exist_ok=True)
    events = sorted([(f, "press", b) for f, b in presses] + [(f, "shot", None) for f in range(s0, s1, st)])
    with ds_gdb.Session(disc=disc) as g:
        now = 0
        wall = "--wall" in a
        if not wall:
            g.cont(float(a[a.index("--boot") + 1]) if "--boot" in a else 40.0)    # BIOS + game start-up
            print("counter after boot wait:", struct.unpack("<I", g.read(VCOUNT, 4))[0], flush=True)
        for f, kind, b in events:
            if wall:
                if f > now:
                    g.cont((f - now) / 60)
                    now = f
            else:
                while True:
                    v = struct.unpack("<I", g.read(VCOUNT, 4))[0]
                    if v >= f:
                        break
                    g.cont(max(0.05, min(2.0, (f - v) / 60 * 0.8)))
            if kind == "press":
                g.pad(b)
                now += PAD_FRAMES
                print("F%d %s" % (f, b), flush=True)
            else:
                g.shot(os.path.join(out, "d%05d.png" % f))
    print("done", out)


if __name__ == "__main__":
    main()

"""Check the in-game subtitle drawing in DuckStation: boot DISC, wait for the title screen (music playing, so the
XA flag is set), make our code believe the voice clip GROUP/CHANNEL just started, take window screenshots.
    python -X utf8 -I tools/ds_voicetest.py DISC.cue OUTDIR [GROUP CHANNEL]
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds_gdb
import paths
import voicesubs


def main():
    disc, out = sys.argv[1], sys.argv[2]
    grp, ch = (sys.argv[3], int(sys.argv[4])) if len(sys.argv) > 4 else ("OPENING", 0)
    exe = bytearray(open(os.path.join(paths.DISCDIR, "SLPS_005.22"), "rb").read())
    voicesubs.build(exe)
    sym = voicesubs.build.sym
    lst = dict(voicesubs.build.keys)[(grp, ch)]
    os.makedirs(out, exist_ok=True)
    with ds_gdb.Session(disc=disc) as g:
        g.cont(40.0)
        while True:                                 # attract-mode fight (XA music playing)
            v = struct.unpack("<I", g.read(voicesubs.VCOUNT, 4))[0]
            if v >= 2500 and g.read(voicesubs.XAFLAG, 4) != bytes(4):
                break
            g.cont(1.0)
        g.write(sym["CUR"], struct.pack("<II", lst, v))
        print("CUR", hex(sym["CUR"]), "list", hex(lst), "VSync", v, "XA flag", g.read(voicesubs.XAFLAG, 4).hex())
        for i in range(8):
            g.cont(1.5)
            g.shot(os.path.join(out, "v%02d.png" % i))
    print("done", out)


if __name__ == "__main__":
    main()

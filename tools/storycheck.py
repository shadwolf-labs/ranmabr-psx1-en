"""Check a story auto-play run (tools/redux/drive.lua `auto`): group the voice screenshots (aNNNNNNv.png, taken
while a voice/XA clip plays outside fights) into stretches and tell which have subtitle text on screen.
    python -X utf8 tools/storycheck.py RUNDIR [--sheets]
--sheets also writes RUNDIR/sheet_NN.png contact sheets of the voice shots (4 x 6, frame numbers on them).
"""
import glob
import os
import re
import sys

from PIL import Image, ImageDraw


def has_text(im):
    """white letters on a black box in the subtitle band (bottom of the screen)"""
    w, h = im.size
    px = im.convert("RGB").load()
    y0, y1 = int(h * 0.72), int(h * 0.96)
    white = black = 0
    for y in range(y0, y1, 1):
        for x in range(int(w * 0.04), int(w * 0.96), 2):
            r, g, b = px[x, y]
            if r > 200 and g > 200 and b > 200:
                white += 1
            elif r < 16 and g < 16 and b < 16:
                black += 1
    return white >= 30 and black >= 200


def main():
    run = sys.argv[1]
    shots = sorted(glob.glob(os.path.join(run, "a*v.png")))
    fr = [(int(re.search(r"a(\d+)v", s).group(1)), s) for s in shots]
    groups, cur = [], []
    for f, s in fr:
        if cur and f - cur[-1][0] > 45:
            groups.append(cur)
            cur = []
        cur.append((f, s))
    if cur:
        groups.append(cur)
    bad = 0
    for g in groups:
        flags = [has_text(Image.open(s)) for _, s in g]
        n = sum(flags)
        mark = "OK " if n else "NO TEXT"
        if not n:
            bad += 1
        print("%s frames %6d-%6d  %3d shots, %3d with text" % (mark, g[0][0], g[-1][0], len(g), n))
    print("%d voice stretches, %d without any subtitle" % (len(groups), bad))
    if "--sheets" in sys.argv:
        for i in range(0, len(fr), 24):
            sh = Image.new("RGB", (4 * 320, 6 * 150), (40, 40, 40))
            d = ImageDraw.Draw(sh)
            for j, (f, s) in enumerate(fr[i:i + 24]):
                im = Image.open(s).convert("RGB").resize((320, 150))
                sh.paste(im, ((j % 4) * 320, (j // 4) * 150))
                d.text(((j % 4) * 320 + 4, (j // 4) * 150 + 2), str(f), fill=(255, 255, 0))
            sh.save(os.path.join(run, "sheet_%02d.png" % (i // 24)))


if __name__ == "__main__":
    main()

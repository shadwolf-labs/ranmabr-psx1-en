"""Title screen: the copyright picture (TIM, 256x64 4-bit, in RANMA.BNS at 0x2BCE6A8, shown at video memory
640,256) gets English copyright lines and the translation credit.
On screen (512 wide): picture rows 0-15 at x 60 / 316, y 194 (line 1, two 256-pixel halves); rows 16-31 the
same, rows 32-47 at x 76 / 332, y 210 (line 2); rows 48-63 its second half. Colour 3 = light yellow, 14 = shadow.
    python -X utf8 tools/titlepic.py preview OUT.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

TIM = 0x2BCE6A8
PIX = TIM + 0x40                # after header (8) + CLUT block (0x2C) + image block header (12)
LINE1 = "© Rumiko Takahashi / Shogakukan, Kitty, Fuji TV"
LINE2 = "© 1996 Shogakukan Productions / Toho"
CREDIT = "Translation by shadwolf-labs"
FONT = (os.path.join(paths.ROOT, "tools", "fonts", "CabinCondensed-Bold.ttf"), 14)
X1, X2 = 60, 76                 # screen x of the two lines
SAFE_R = 466                    # rightmost screen x we use (TV-safe)
TEXT, SHADOW = 3, 14


def render():
    """-> 512x32 list of colour numbers: line 1 (rows 0-15) and line 2 (rows 16-31), in screen x from X1/X2."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(*FONT)
    W = 512
    out = []
    for text, credit in ((LINE1, None), (LINE2, CREDIT)):
        m = Image.new("L", (W, 16), 0)
        d = ImageDraw.Draw(m)
        d.text((2, 0), text, font=f, fill=255)
        if credit:
            x0 = X1 if text is LINE1 else X2
            w = d.textlength(credit, font=f)
            d.text((SAFE_R - x0 - w, 0), credit, font=f, fill=255)
        px = m.load()
        rows = [[0] * W for _ in range(16)]
        for y in range(16):
            for x in range(W):
                if px[x, y] >= 110:
                    rows[y][x] = TEXT
        for y in range(15):
            for x in range(W - 1):
                if px[x, y] >= 110 and rows[y + 1][x + 1] == 0:
                    rows[y + 1][x + 1] = SHADOW
        width = max((x for y in range(16) for x in range(W) if rows[y][x]), default=0)
        x0 = X1 if text is LINE1 else X2
        assert x0 + width <= SAFE_R + 2, (text, x0 + width)
        out.append(rows)
    return out


def picture():
    """-> 256x64 colour numbers in picture order."""
    l1, l2 = render()
    pic = []
    for rows in (l1, l2):
        pass
    pic = [r[:256] for r in l1] + [r[256:] for r in l1] + [r[:256] for r in l2] + [r[256:] for r in l2]
    return pic


def build(bns):
    """bns: RANMA.BNS (bytearray), edited in place."""
    assert bns[TIM:TIM + 8] == bytes.fromhex("1000000008000000")
    assert bns[TIM + 0x34:TIM + 0x40] == bytes.fromhex("0c200000800200014000" + "4000")
    pic = picture()
    for y in range(64):
        for x in range(0, 256, 2):
            bns[PIX + y * 128 + x // 2] = pic[y][x] | pic[y][x + 1] << 4
    return "title: English copyright + credit"


def preview(out):
    from PIL import Image
    pal = {0: (40, 90, 160), TEXT: (248, 248, 152), SHADOW: (0, 0, 8)}
    l1, l2 = render()
    im = Image.new("RGB", (512, 48), (40, 90, 160))
    for rows, x0, y0 in ((l1, X1, 8), (l2, X2, 24)):
        for y in range(16):
            for x in range(512 - x0):
                if rows[y][x]:
                    im.putpixel((x0 + x, y0 + y), pal[rows[y][x]])
    im.resize((1024, 96), Image.NEAREST).save(out)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2])

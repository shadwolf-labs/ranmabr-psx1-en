"""Title logo: the らんま piece (TIM in RANMA.BNS at 0x2BC0D98, 8-bit, 244x94 pixels, video memory 704,29, its own
palette row 0,483; drawn at screen 76,49 between "BATTLE", the 1/2 and "RENAISSANCE") becomes "RANMA" in big
bouncy letters, coloured like the original (red-to-orange fill, yellow outline, orange rim, white edge).
The left bracket (picture columns 0-35) is kept from the original.
    python -X utf8 tools/logopic.py preview OUT.png      (on the title screenshot captures/tt5/t2400.png)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

TIM = 0x2BC0D98
W, H = 244, 94
KEEP = 36                       # original columns kept (bracket)
SCREEN = (76, 49)
FONT = "C:/Windows/Fonts/ariblk.ttf"
TEXT = "RANMA"
SS = 4                          # supersampling
# letter: (angle degrees, y shift in pixels)
BOUNCE = [(6, 2), (-5, -4), (4, 1), (-4, -3), (5, 2)]
BOX = (38, 238, 13, 80)          # x0, x1, y0, y1 of the letters (fill only)


def _round(m, r):
    """grow a mask by r pixels with a round brush (distance in supersampled pixels)."""
    from PIL import Image, ImageChops
    import math
    out = m.copy()
    for dy in range(-r, r + 1, max(1, r // 6)):
        for dx in range(-r, r + 1, max(1, r // 6)):
            if dx * dx + dy * dy <= r * r:
                out = ImageChops.lighter(out, ImageChops.offset(m, dx, dy))
    return out


def _tim(bns):
    o = TIM
    assert struct.unpack_from("<2I", bns, o) == (0x10, 9)
    n, cx, cy, cw, ch = struct.unpack_from("<IHHHH", bns, o + 8)
    assert (cx, cy, cw, ch) == (0, 483, 256, 1)
    p = o + 8 + n
    n2, x, y, w, h = struct.unpack_from("<IHHHH", bns, p)
    assert (x, y, w, h) == (704, 29, 122, 94)
    return o + 8 + 12, p + 12        # clut, pixels


def _col(c):
    return ((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3)


def original(bns):
    from PIL import Image
    co, po = _tim(bns)
    clut = struct.unpack_from("<256H", bns, co)
    im = Image.new("RGBA", (W, H))
    im.putdata([(*_col(clut[b]), 0 if clut[b] == 0 else 255) for b in bns[po:po + W * H]])
    return im


def render(bns):
    """-> RGBA 244x94 (alpha 0 or 255)."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
    S = SS
    f = ImageFont.truetype(FONT, 100 * S)
    # letters, each rotated and bounced, side by side with a slight overlap
    glyphs = []
    for ch, (ang, dy) in zip(TEXT, BOUNCE):
        l, t, r, b = f.getbbox(ch)
        g = Image.new("L", (r - l + 40 * S, b - t + 40 * S), 0)
        ImageDraw.Draw(g).text((20 * S - l, 20 * S - t), ch, font=f, fill=255)
        g = g.rotate(ang, resample=Image.BICUBIC, expand=True)
        g = g.crop(g.getbbox())
        glyphs.append((g, dy))
    gap = -6 * S
    tw = sum(g.width for g, _ in glyphs) + gap * (len(glyphs) - 1)
    th = max(g.height for g, _ in glyphs)
    x0, x1, y0, y1 = BOX
    k = th / ((y1 - y0) * S - 8 * S)            # row units per supersampled pixel (8 px kept for bounce)
    pad = int(4 * S * k)
    row = Image.new("L", (tw, th + 2 * pad), 0)
    x = 0
    for g, dy in glyphs:
        y = pad + (th - g.height) // 2 + int(dy * S * k)
        row.paste(ImageChops.lighter(row.crop((x, y, x + g.width, y + g.height)), g), (x, y))
        x += g.width + gap
    row = row.resize(((x1 - x0) * S, (y1 - y0) * S), Image.LANCZOS)
    mask = Image.new("L", (W * S, H * S), 0)
    mask.paste(row, (x0 * S, y0 * S))

    def grow(m, px):
        if not px:
            return m
        r = px * S                                  # round growth: blur then a low threshold
        return m.filter(ImageFilter.GaussianBlur(r * 0.6)).point(lambda v: 255 if v >= 12 else 0).filter(
            ImageFilter.GaussianBlur(r * 0.3)) if False else _round(m, r)

    def solid(m, thr=128):
        return m.point(lambda v: 255 if v >= thr else 0)

    fill = solid(mask)
    yellow = solid(grow(mask, 2))
    rim = solid(grow(mask, 5))
    # 3D: the rim also extends down-left, like the original's orange depth
    depth = rim
    for k in range(1, 4):
        depth = ImageChops.lighter(depth, ImageChops.offset(rim, -k * S // 2, k * S))
    edge = solid(grow(depth.filter(ImageFilter.GaussianBlur(S)), 1), 60)

    out = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))

    def put(m, rgb):
        out.paste(Image.new("RGBA", out.size, rgb + (255,)), (0, 0), m)

    put(edge, (248, 248, 248))
    put(depth, (232, 120, 40))
    # darker orange line inside the rim
    put(solid(grow(mask, 4)), (208, 88, 24))
    put(solid(grow(mask, 3)), (248, 152, 56))
    put(yellow, (248, 240, 24))
    # red -> orange vertical gradient, light highlight at the top
    grad = Image.new("RGBA", out.size)
    gp = []
    for y in range(H * S):
        t = (y / S - BOX[2]) / (BOX[3] - BOX[2])
        t = min(max(t, 0), 1)
        r, g, b = 232 + 16 * t, 40 + 72 * t, 56 - 32 * t
        gp.append((int(r), int(g), int(b), 255))
    for y, c in enumerate(gp):
        grad.paste(c, (0, y, W * S, y + 1))
    out.paste(grad, (0, 0), fill)
    small = out.resize((W, H), Image.LANCZOS)
    px = small.load()
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    # keep the original bracket under the new letters
    base = original(bns)
    base = base.crop((0, 0, KEEP, H))
    res = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    res.paste(base, (0, 0))
    res.alpha_composite(small)
    return res


def build(bns):
    from PIL import Image
    im = render(bns)
    rgb = Image.new("RGB", im.size, (0, 0, 0))
    rgb.paste(im, (0, 0), im)
    q = rgb.quantize(255, method=Image.MEDIANCUT, dither=Image.NONE)
    pal = q.getpalette()[:255 * 3]
    co, po = _tim(bns)
    clut = [0]
    for i in range(255):
        r, g, b = pal[i * 3:i * 3 + 3]
        c = (r >> 3) | (g >> 3) << 5 | (b >> 3) << 10
        clut.append(c if c else 0x8000)     # opaque black must not be 0 (= see-through)
    clut += [0] * (256 - len(clut))
    struct.pack_into("<256H", bns, co, *clut)
    qd = q.load()
    a = im.load()
    for y in range(H):
        for x in range(W):
            bns[po + y * W + x] = qd[x, y] + 1 if a[x, y][3] else 0
    return "title logo: RANMA"


def preview(out):
    from PIL import Image
    bns = bytearray(open(os.path.join(paths.DISCDIR, "RANMA.BNS"), "rb").read())
    build(bns)
    s = Image.open(os.path.join(paths.ROOT, "captures", "tt5", "t2400.png")).convert("RGBA")
    # cover the old piece with the sky around it (the sky is not stored here): just draw over
    s.alpha_composite(original(bns), SCREEN)
    s.resize((s.width * 2, s.height * 2), Image.NEAREST).save(out)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2])

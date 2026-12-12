"""Island-map signboards (secret moves, answering-machine stop, Hachibu Rock): 25 TIMs in RANMA.BNS, each a 4-bit
512x240 overlay (video memory 768,0; palette 0,496; colour 1 = the letter colour) laid over the plain wooden board.
We redraw each overlay: English lines (Georgia Bold, two extra shades of the letter colour for smooth edges) and
the original arrow / button pictures cut out of the Japanese overlays.
    python -X utf8 tools/signs.py preview OUTDIR      (one PNG per sign on a board-brown background + a sheet)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

PAT = bytes.fromhex("0cf00000" "00030000" "8000f000")     # image block: 0xF00C bytes at 768,0, 128x240
FONT = "C:/Windows/Fonts/georgiab.ttf"
W, H = 512, 240
L, R = 66, 446                  # usable x range on the board
BOARD = (60, 30, 10)

FA, FS = "Final Secret Art", "Hidden Secret Art"
LOW = "When your HP is 1/4 or less"
BACK = "When the opponent's back is turned"
DOWN = "While the opponent is down"
TOGETHER = "(press together)"
YAMA = "Saotome School: Yamasen-ken Mastery"
UMI = "Saotome School: Umisen-ken Mastery"

# per sign: lines; a line = (size, [text or icon name ...]); icons: R L D U O(circle) T(triangle) X S(square) P(+)
SIGNS = [
    [(26, ["Answering Machine Stop"])],
    [(26, ["Hachibu Rock Found!!"])],
    [(22, ["Akane: " + FA]), (18, ["Tendo School: Wrathful Dragon Fist"]), (18, [LOW]), (18, "R D L T")],
    [(22, ["Akane: " + FS]), (18, "D L X"), (14, [BACK])],
    [(22, ["Genma: " + FA]), (18, ["Cradle from Hell"]), (18, [LOW]), (18, "R D L T")],
    [(22, ["Genma: " + FS]), (18, ["Demon Hound's Howl"]), (18, "L L L L L L X"), (14, [DOWN])],
    [(22, ["Happosai: " + FA]), (18, ["Weakness Moxibustion"]), (18, [LOW]), (18, "R D L T")],
    [(22, ["Happosai: " + FS]), (18, ["Those Breasts Are What I Live For!"]), (18, "D L D L O")],
    [(20, ["Ryu Kumon: " + FA + " No. 1"]), (16, [YAMA]), (16, [LOW]), (16, ["Brocade Binding Flight", "D R L O"])],
    [(20, ["Ryu Kumon: " + FA + " No. 2"]), (16, [YAMA]), (16, ["Gate-Greeting Iron Fan"]),
     (16, ["During Brocade Binding Flight:"]), (16, "R R T")],
    [(20, ["Ryu Kumon: " + FA + " No. 3"]), (16, [YAMA]), (16, ["Pocket Pearl Strike"]),
     (16, ["During Gate-Greeting Iron Fan:"]), (16, "R R O")],
    [(22, ["Ryu Kumon: " + FS]), (18, ["The Strong One's Smugness"]), (18, "D L O"), (14, [DOWN])],
    [(22, ["Kuno: " + FA]), (18, ["Great Whirling Demon-Melon Slash"]), (18, [LOW]), (18, "R D L T")],
    [(22, ["Kuno: " + FS]), (18, ["Splendid! Let Us Go Steady!"]), (18, "D L X"), (14, [BACK])],
    [(20, ["Ranma: " + FA + " No. 1"]), (16, [UMI]), (16, [LOW]), (16, ["Pillar-Drop Stance", "D R L O"])],
    [(20, ["Ranma: " + FA + " No. 2"]), (16, [UMI]), (16, ["White Snake Tongue Palm"]),
     (16, ["During Pillar-Drop Stance:", "T"])],
    [(20, ["Ranma: " + FA + " No. 3"]), (16, [UMI]), (16, ["Leaping Carp"]),
     (16, ["During White Snake Tongue Palm:", "X"])],
    [(20, ["Ranma: " + FA + " No. 4"]), (16, [UMI]), (16, ["Mountain-and-Sea Overturn"]),
     (16, ["During Leaping Carp:", "O"])],
    [(22, ["Ranma: " + FS]), (18, ["Eagle Claw Bust Grab"]), (18, "D L R O"), (14, [BACK])],
    [(22, ["Ryoga: " + FA]), (18, ["Lion Crushing Fang"]), (18, [LOW]), (18, "R D L S P T"), (14, [TOGETHER])],
    [(22, ["Ryoga: " + FA]), (18, ["Lion Crushing Fang"]), (18, [LOW]), (18, "R D L O P T"), (14, [TOGETHER])],
    [(22, ["Ryoga: " + FS]), (18, "D L O"), (14, [DOWN])],
    [(22, ["Shampoo: " + FA]), (18, ["Phoenix Wing Diamond Mallet"]), (18, [LOW]), (18, "D L T P S"),
     (14, [TOGETHER])],
    [(22, ["Shampoo: " + FS]), (18, ["Shampoo Pressure-Point Fist"]), (18, "L R X P O"), (14, [TOGETHER]),
     (14, [BACK])],
    [(22, ["Ultimate Secret Art"]), (16, ["HP 1/4 or less and Spirit at MAX:"]), (16, ["down-back once, then"]),
     (18, "T P X"), (14, [TOGETHER])],
]

# the Japanese of each sign (for the script workbook), same order as SIGNS: script/signs_ja.txt, one per line
# (game text: kept out of the public repository; empty here if the file is missing)
_JA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "script", "signs_ja.txt")
JAPANESE = open(_JA, encoding="utf8").read().splitlines() if os.path.exists(_JA) else [""] * 25


def english(lines):
    out = []
    for size, items in lines:
        if isinstance(items, str):
            items = [items]
        out.append(" ".join(items))
    return " / ".join(out)


def find(bns):
    hits, i = [], -1
    while True:
        i = bns.find(PAT, i + 1)
        if i < 0:
            return hits
        hits.append(i - 0x34)


def pixels(bns, tim):
    p = tim + 0x34 + 12
    out = []
    for y in range(H):
        row = []
        for b in bns[p + y * 256:p + y * 256 + 256]:
            row += [b & 15, b >> 4]
        out.append(row)
    return out


def icons(bns, tims):
    """cut the arrow / button pictures out of the Japanese overlays: name -> list of rows (0/1)"""
    def cut(n, y0, y1):
        px = pixels(bns, tims[n])
        cols = [x for x in range(W) if any(px[y][x] for y in range(y0, y1))]
        groups, cur = [], [cols[0]]
        for x in cols[1:]:
            if x - cur[-1] > 1:
                groups.append(cur)
                cur = []
            cur.append(x)
        groups.append(cur)
        res = []
        for g in groups:
            rows = [px[y][g[0]:g[-1] + 1] for y in range(y0, y1)]
            while rows and not any(rows[0]):
                rows.pop(0)
            while rows and not any(rows[-1]):
                rows.pop()
            res.append([[1 if v else 0 for v in r] for r in rows])
        return res
    a = cut(19, 147, 166)           # → ↓ ← ■ + ▲
    b = cut(3, 94, 111)             # ↓ ← ×
    c = cut(20, 147, 166)           # → ↓ ← ● + ▲
    got = {"R": a[0], "D": a[1], "L": a[2], "S": a[3], "P": a[4], "T": a[5], "X": b[2], "O": c[3]}
    return got


def render(bns, tims, ic, lines):
    """-> 240 rows of colour numbers (0 = see-through, 1 = letter colour, 2/3 = edge shades)"""
    from PIL import Image, ImageDraw, ImageFont
    out = [[0] * W for _ in range(H)]
    built = []
    for size, items in lines:
        if isinstance(items, str):
            items = [items]
        f = ImageFont.truetype(FONT, size)
        parts = []
        for it in items:
            if it and all(t in ic for t in it.split()):
                for t in it.split():
                    parts.append(("icon", ic[t]))
            else:
                parts.append(("text", it, f))
        built.append((size, parts))
    gap_icon, gap_word = 6, 8
    heights = []
    for size, parts in built:
        hs = [len(p[1]) for p in parts if p[0] == "icon"] + [size + 4 if any(p[0] == "text" for p in parts) else 0]
        heights.append(max(hs))
    total = sum(heights) + 6 * (len(built) - 1)
    y = max(36, (H - total) // 2 - 4)
    for (size, parts), h in zip(built, heights):
        widths = []
        for p in parts:
            if p[0] == "icon":
                widths.append(len(p[1][0]))
            else:
                widths.append(int(p[2].getlength(p[1])) + 2)
        w = sum(widths) + sum(gap_icon if parts[i][0] == "icon" and parts[i + 1][0] == "icon" else gap_word
                               for i in range(len(parts) - 1))
        assert w <= R - L, (parts, w)
        x = (W - w) // 2
        for p, pw in zip(parts, widths):
            if p[0] == "icon":
                rows = p[1]
                y0 = y + (h - len(rows)) // 2
                for dy, r in enumerate(rows):
                    for dx, v in enumerate(r):
                        if v:
                            out[y0 + dy][x + dx] = 1
            else:
                S = 4
                m = Image.new("L", ((pw + 4) * S, (h + 4) * S), 0)
                ImageDraw.Draw(m).text((S, S), p[1], font=ImageFont.truetype(FONT, size * S), fill=255)
                m = m.resize((pw + 4, h + 4), Image.LANCZOS)
                mp = m.load()
                for dy in range(h + 4):
                    for dx in range(pw + 4):
                        v = mp[dx, dy]
                        c = 1 if v >= 170 else 2 if v >= 100 else 3 if v >= 45 else 0
                        yy, xx = y + dy - 1, x + dx - 1
                        if c and 0 <= yy < H and 0 <= xx < W and not out[yy][xx]:
                            out[yy][xx] = c
            x += pw + gap_word
        y += h + 6
    assert y <= 200, y
    return out


def palette(bns, tim):
    c = struct.unpack_from("<16H", bns, tim + 0x14)
    base = c[1]
    r, g, b = base & 31, base >> 5 & 31, base >> 10 & 31
    br, bg, bb = BOARD[0] >> 3, BOARD[1] >> 3, BOARD[2] >> 3

    def mix(t):
        return (round(r * t + br * (1 - t)) | round(g * t + bg * (1 - t)) << 5 | round(b * t + bb * (1 - t)) << 10)
    return [0, base, mix(0.7), mix(0.45)] + [0] * 12


def build(bns):
    tims = find(bns)
    assert len(tims) == 25, len(tims)
    for t in tims:
        assert struct.unpack_from("<5I", bns, t) == (0x10, 8, 0x2C, 496 << 16, 0x10010), hex(t)
    ic = icons(bytes(bns), tims)
    for t, lines in zip(tims, SIGNS):
        px = render(bns, tims, ic, lines)
        struct.pack_into("<16H", bns, t + 0x14, *palette(bns, t))
        p = t + 0x34 + 12
        for y in range(H):
            for x in range(0, W, 2):
                bns[p + y * 256 + x // 2] = px[y][x] | px[y][x + 1] << 4
    return "signboards: %d" % len(tims)


def preview(outdir):
    from PIL import Image
    os.makedirs(outdir, exist_ok=True)
    bns = bytearray(open(os.path.join(paths.DISCDIR, "RANMA.BNS"), "rb").read())
    build(bns)
    tims = find(bns)
    sheet = Image.new("RGB", (3 * 400, 9 * 170), (0, 0, 0))
    for n, t in enumerate(tims):
        pal = struct.unpack_from("<16H", bns, t + 0x14)
        col = [((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3) for c in pal]
        im = Image.new("RGB", (W, H), BOARD)
        p = im.load()
        for y, row in enumerate(pixels(bns, t)):
            for x, v in enumerate(row):
                if v:
                    p[x, y] = col[v]
        im.save(os.path.join(outdir, "sign%02d.png" % n))
        sheet.paste(im.crop((56, 30, 456, 200)), ((n % 3) * 400, (n // 3) * 170))
    sheet.save(os.path.join(outdir, "sheet.png"))


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2])

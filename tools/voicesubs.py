r"""Subtitles for the story dialogue (voice clips in RANMA.XAS; script/voices.tsv). Adapted from Tatsunoko Fight.

How the game plays a voice (NOTES.md): $800353C0(a0 = LBA of the group file, a1 = channel, a2 = clip end
sector), called from three places (jal at $8009CE40, $800AFBA4, $800BE630). A word at $8006152C (gp+$2C4) is 1
while an XA clip plays (0 after a stop). Every frame ends with DrawOTag ($8001D900); libgpu keeps the current
DRAWENV at $8003FEA4 (clip x, y, w, h). VSync counter: $8003A214.

Our code:
  the three `jal $800353C0` -> jal VON: looks up (LBA, channel) in KEYS -> subtitle list (or none), notes the
            VSync count, then jumps to the original.
  DrawOTag's first two instructions -> j DOT: runs the original DrawOTag, then VDRAW: if the clip's flag is still
            set and a line is due, builds a small primitive list (draw area of the current DRAWENV, black box,
            one textured quad per letter, letters stretched to the screen width: x * w / 320) and draws it with
            the original DrawOTag after the game's own list. The font (4-bit, 2 grey levels + edge) is uploaded
            with LoadImage each frame a subtitle shows, to a corner of video memory unused everywhere checked
            ((960,480) 64x32 and (1008,400) 16x64 units, palette at (1008,479)).
Everything lives in zero areas of the program file that stay zero in RAM in every mode checked (NOTES.md).
  python -X utf8 tools/voicesubs.py preview OUT.png       (all subtitle boxes, as drawn on a 320-wide screen)
"""
import csv
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from mipsasm import assemble

CALLS = [0x8009CE40, 0x800AFBA4, 0x800BE630]
PLAYXA = 0x800353C0
DRAWOTAG = 0x8001D900
DOT_OLD = (0x3C028004, 0x9042FE96)          # lui v0,0x8004 ; lbu v0,-0x16a(v0)
DRAWOTAGENV = 0x8001C28C                    # (not DrawOTagEnv: the game's own primitive-by-primitive OT draw)
DOTE_OLD = (0x27BDFFE0, 0xAFB00010)         # addiu sp,sp,-32 ; sw s0,16(sp)
LOADIMAGE = 0x8001D5C4
VCOUNT = 0x8003A214
XAFLAG = 0x8006152C
DRAWENV = 0x8003FEA4
CODE = (0x80068200, 0x8006FE00)             # code, state, font, tables, primitive buffers
MORE = [(0x80072200, 0x80074100), (0x80066200, 0x80067D00), (0x80070100, 0x80072100), (0x80074D00, 0x80075C00),
        (0x80075D00, 0x80076BC0)]   # subtitle records (0x80076BC0-0x80076C00: memcard.py save title)
PRIMSZ = 0x1000
LH, CELL = 16, 15                           # line spacing on screen; glyph cell height in the font page
PAD = 2
BOTTOM = 14                                 # box bottom edge this many lines above the screen bottom
MAXW = 300                                  # widest line (pixels on a 320-wide screen)
HZ = 60
HOLD = 0.4                                  # seconds a line stays after its end (if the next does not start)
LAT = 0.0                                   # seconds from the voice request to its first sound
FONT = ("CabinCondensed-Bold.ttf", 16)
LEVELS = (0, 104, 180, 255)
TPAGE = 15 | 1 << 4                         # x 960, y 256, 4-bit
CLUT_XY = (1008, 479)
CLUT = CLUT_XY[1] << 6 | CLUT_XY[0] >> 4
# glyph slots in the font page (u0, v, u_end): two 256-pixel rows at y 480/495 (v 224/239) - wait, v+15 must
# stay <= 255 - and four 64-pixel rows in the column x 1008..1023 (u 192..255) at y 400.. (v 144..)
SLOTS = [(0, 224, 255), (0, 239, 255), (192, 144, 255), (192, 159, 255), (192, 174, 255), (192, 189, 255)]
UP_A = (960, 480, 64, 32)                   # font upload rectangles (16-bit units)
UP_B = (1008, 400, 16, 64)
def script_file(name):
    """script/NAME (full script with the Japanese, not public) or else script/english/NAME (public, English only)."""
    full = os.path.join(paths.ROOT, "script", name)
    return full if os.path.exists(full) else os.path.join(paths.ROOT, "script", "english", name)


TSV = script_file("voices.tsv")
GROUPS_NAME = "\\__XAS\\%s.XAS;1"
# movies: the player is set up by jal $80090560 at $80090080 (a2 = the movie's 40-byte entry in the table at
# $800A021C, in the order of the file list at $800A0864); each decoded 16x240 24-bit strip goes to video memory
# by jal LoadImage at $80090634 (callback $800905DC). We paint the subtitle into the strip before it is sent.
# All our blocks lie in the area the start-up code ($800138DC) zeroes ($80061488-$800794E4; it is already all
# zero in the program file). Make that loop stop at $80066200, below our first block.
CLEAR_END = (0x800138E4, (0x3C038008, 0x246394E4), (0x3C038006, 0x24636200))
MTSV = script_file("movies.tsv")
MOVIES = ["BUMPER", "TITLE", "HACHIBU", "ED_RAN", "ED_AKA", "ED_RYO", "ED_GEN", "ED_SHA", "ED_KUM", "ED_KUN",
          "ED_HAP", "STORYOP", "DEMO", "STAFF"]
MOVENT = 0x800A021C
MPLAY_CALL, MPLAY = 0x80090080, 0x80090560
MSLICE_CALL = 0x80090634
MBASE = 240 - 14                            # box bottom edge in the movie picture
MLAT = 0.0                                  # seconds from the player set-up to the movie's first frame


def fo(a):
    return a - 0x80010000 + 0x800


def file_table(exe):
    """{developer file name: (lba, size)} from the program's table at $8005FC9C (rows lba,size,size,tbl,name)."""
    out = {}
    a = 0x8005FC9C
    while True:
        lba, size, _, _, name = struct.unpack_from("<5I", exe, fo(a))
        if not 0x80010000 <= name < 0x80020000:
            break
        s = exe[fo(name):exe.index(b"\0", fo(name))].decode("ascii")
        out[s] = (lba, size)
        a += 20
    return out


# ---------------------------------------------------------------- font
def glyphs(chars):
    """{char: (width, CELL rows of 2-bit levels as lists)}"""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(paths.ROOT, "tools", "fonts", FONT[0]), FONT[1])
    top = f.getbbox("H")[1]
    out = {}
    for ch in sorted(chars):
        w = max(1, round(f.getlength(ch)))
        im = Image.new("L", (w + 2, CELL), 0)
        ImageDraw.Draw(im).text((0, 1 - top), ch, fill=255, font=f)
        px = im.load()
        rows = [[min(3, (px[x, y] + 42) // 85) for x in range(w + 1)] for y in range(CELL)]
        if ch == " ":
            rows = [[0] * (w + 1) for _ in range(CELL)]
        out[ch] = (w, rows)
    return out


def font_page(g):
    """Place the glyphs. Returns ({char: (u, v, w)}, bytes for UP_A, bytes for UP_B)."""
    place = {}
    slot, pen = 0, SLOTS[0][0]
    for ch in sorted(g, key=lambda c: -g[c][0]):
        w = g[ch][0] + 1
        while pen + w > SLOTS[slot][2]:
            slot += 1
            assert slot < len(SLOTS), "font does not fit"
            pen = SLOTS[slot][0]
        place[ch] = (pen, SLOTS[slot][1], g[ch][0])
        pen += w
    pa = [[0] * 256 for _ in range(32)]      # v 224..255
    pb = [[0] * 64 for _ in range(64)]       # u 192..255, v 144..207
    for ch, (u, v, w) in place.items():
        rows = g[ch][1]
        for y in range(CELL):
            for x in range(len(rows[y])):
                if rows[y][x]:
                    if v >= 224:
                        pa[v - 224 + y][u + x] = rows[y][x]
                    else:
                        pb[v - 144 + y][u - 192 + x] = rows[y][x]

    def pack(p):
        out = bytearray()
        for row in p:
            for x in range(0, len(row), 2):
                out.append(row[x] | row[x + 1] << 4)
        return bytes(out)
    return place, pack(pa), pack(pb)


def clut():
    c = [0]
    for v in LEVELS[1:]:
        v >>= 3
        c.append(v | v << 5 | v << 10)
    return struct.pack("<16H", *(c + [0] * 12))


# ---------------------------------------------------------------- text
def wrap(text, g):
    """-> list of lines (each <= MAXW pixels), at most 3. A newline forces a break (staff-roll cards)."""
    if "\n" in text:
        lines = [ln.strip() for ln in text.split("\n")]
        assert len(lines) <= 3 and all(sum(g[c][0] for c in ln) <= MAXW for ln in lines), text
        return lines
    words, lines, cur = text.split(), [], ""
    width = lambda s: sum(g[c][0] for c in s)
    for w in words:
        t = (cur + " " + w).strip()
        if width(t) <= MAXW:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    if len(lines) == 2:                       # balance two lines
        best = None
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            if max(width(a), width(b)) <= MAXW:
                k = abs(width(a) - width(b))
                if best is None or k < best[0]:
                    best = (k, [a, b])
        if best:
            lines = best[1]
    assert len(lines) <= 3, text
    return lines


def load_rows():
    rows = list(csv.DictReader(open(TSV, encoding="utf8"), delimiter="\t"))
    clips = {}
    for r in rows:
        if not r["ENGLISH"].strip():
            continue
        clips.setdefault((r["GROUP"], int(r["CHANNEL"])), []).append(r)
    return clips


STSV = script_file("staff.tsv")


def staff_segments():
    """Staff-roll cards: [(start, end, text with newlines)]; ' | ' in a card = line break."""
    if not os.path.exists(STSV):
        return []
    out = []
    for r in csv.DictReader(open(STSV, encoding="utf8"), delimiter="\t"):
        if r["ENGLISH"].strip():
            text = "\n".join(p.strip() for p in r["ENGLISH"].split("|"))
            out.append((float(r["START"]), float(r["END"]), text))
    return sorted(out)


def load_movie_rows():
    out = {}
    for r in csv.DictReader(open(MTSV, encoding="utf8"), delimiter="\t"):
        if r["ENGLISH"].strip():
            out.setdefault(r["MOVIE"], []).append(r)
    return out


def segments(rows):
    """[(start s, end s, text)] for one clip: ' | ' parts share their row's time by length."""
    out = []
    rows = sorted(rows, key=lambda r: float(r["START"]))
    for i, r in enumerate(rows):
        s, e = float(r["START"]), float(r["END"])
        nxt = float(rows[i + 1]["START"]) if i + 1 < len(rows) else e + 10
        e = max(e, s + 1.0)
        e = min(e + HOLD, max(nxt, s + 0.5))
        parts = [p.strip() for p in r["ENGLISH"].split("|") if p.strip()]
        tot = sum(len(p) for p in parts)
        t = s
        for p in parts:
            d = (e - s) * len(p) / tot
            out.append((t, t + d, p))
            t += d
    return out


# ---------------------------------------------------------------- code
ASM = r"""
VON:                        # a0 = LBA, a1 = channel, a2 = end sector (keep all three)
    la t0, KEYS
    lw t1, 0(t0)
    addiu t0, t0, 4
    move t2, zero
VON_L:
    beq t1, zero, VON_D
    nop
    lw t3, 0(t0)
    lw t4, 4(t0)
    nop
    bne t3, a0, VON_N
    nop
    bne t4, a1, VON_N
    nop
    lw t2, 8(t0)
    b VON_D
    nop
VON_N:
    addiu t1, t1, -1
    b VON_L
    addiu t0, t0, 12
VON_D:
    la t5, CUR
    sw t2, 0(t5)
    lui t6, %hi(VCOUNT)
    lw t6, %lo(VCOUNT)(t6)
    nop
    sw t6, 4(t5)
    j PLAYXA
    nop

DOT:                        # DrawOTag(a0)
    addiu sp, sp, -24
    sw ra, 16(sp)
    jal ODOT
    nop
    sw v0, 20(sp)
    jal VDRAW
    nop
    lw v0, 20(sp)
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 24
ODOT:
    lui v0, 0x8004
    j DOT_CONT
    lbu v0, -0x16a(v0)

DOTE:                       # $8001C28C(ot): draws an ordering table one primitive at a time (EXTRA VOICE menu)
    addiu sp, sp, -24
    sw ra, 16(sp)
    jal ODOTE
    nop
    sw v0, 20(sp)
    jal VDRAW
    nop
    lw v0, 20(sp)
    lw ra, 16(sp)
    nop
    jr ra
    addiu sp, sp, 24
ODOTE:
    addiu sp, sp, -32
    j DOTE_CONT
    sw s0, 16(sp)

VDRAW:
    addiu sp, sp, -64
    sw ra, 16(sp)
    sw s0, 20(sp)
    sw s1, 24(sp)
    sw s2, 28(sp)
    sw s3, 32(sp)
    sw s4, 36(sp)
    sw s5, 40(sp)
    sw s6, 44(sp)
    sw s7, 48(sp)
    sw fp, 52(sp)
    la s0, CUR
    lw t1, 0(s0)            # subtitle list of the clip
    nop
    beq t1, zero, VD_RET
    lui t0, %hi(XAFLAG)
    lw t0, %lo(XAFLAG)(t0)
    nop
    bne t0, zero, VD_ON
    lui t2, %hi(VCOUNT)
    lw t2, %lo(VCOUNT)(t2)
    lw t3, 4(s0)
    nop
    subu t2, t2, t3
    sltiu t2, t2, 90        # just asked for: the voice may take a moment to start (menu clips)
    bne t2, zero, VD_RET
    nop
    b VD_RET
    sw zero, 0(s0)          # the voice stopped: forget the clip
VD_ON:
    lui t2, %hi(VCOUNT)
    lw t2, %lo(VCOUNT)(t2)
    lw t3, 4(s0)
    nop
    subu t2, t2, t3         # VSyncs since the clip was asked for
    lw t4, 0(t1)
    addiu t1, t1, 4
    move s1, zero
VD_L:
    beq t4, zero, VD_HAVE
    nop
    lhu t5, 0(t1)
    lhu t6, 2(t1)
    slt t7, t2, t5
    bne t7, zero, VD_N
    slt t7, t2, t6
    beq t7, zero, VD_N
    nop
    lw s1, 4(t1)
    b VD_HAVE
    nop
VD_N:
    addiu t4, t4, -1
    b VD_L
    addiu t1, t1, 8
VD_HAVE:
    beq s1, zero, VD_RET
    nop
    lui t0, %hi(VCOUNT)
    lw t0, %lo(VCOUNT)(t0)
    lw t1, 12(s0)
    nop
    beq t0, t1, VD_RET      # already drawn this frame (screens that use both DrawOTag and DrawOTagEnv)
    nop
    sw t0, 12(s0)
    la t0, DRAWENV
    lh s2, 0(t0)            # clip x, y, w, h
    lh s3, 2(t0)
    lh s4, 4(t0)
    lh s5, 6(t0)
    sll t1, s4, 8
    addiu t2, zero, 320
    div t1, t2
    mflo s6                 # scale, 8.8 fixed point
    lw t0, 8(s0)            # primitive buffer: the other one
    la t1, PRIMA
    bne t0, t1, VD_B
    nop
    la t1, PRIMB
VD_B:
    sw t1, 8(s0)
    move s7, t1             # p = write position
    addiu t0, t1, PRIMLIM
    sw t0, 56(sp)           # last place a letter may start
    # header primitive: texture window, draw area, offset, mask
    addiu t2, s7, 24
    lui t3, 0x00FF
    ori t3, t3, 0xFFFF
    and t2, t2, t3
    lui t3, 0x0500
    or t2, t2, t3
    sw t2, 0(s7)
    lui t3, 0xE200
    sw t3, 4(s7)
    sll t4, s3, 10
    or t4, t4, s2
    lui t3, 0xE300
    or t4, t4, t3
    sw t4, 8(s7)
    addu t5, s3, s5
    addiu t5, t5, -1
    sll t5, t5, 10
    addu t6, s2, s4
    addiu t6, t6, -1
    or t5, t5, t6
    lui t3, 0xE400
    or t5, t5, t3
    sw t5, 12(s7)
    andi t4, s3, 0x7FF
    sll t4, t4, 11
    andi t6, s2, 0x7FF
    or t4, t4, t6
    lui t3, 0xE500
    or t4, t4, t3
    sw t4, 16(s7)
    lui t3, 0xE600
    sw t3, 20(s7)
    addiu s7, s7, 24
    # box: width = W * scale, height = lines * LH + 2 PAD, centred, bottom BOTTOM above the screen bottom
    lhu t0, 0(s1)           # W
    lbu t1, 2(s1)           # lines
    mult t0, s6
    mflo t2
    sra t2, t2, 8           # box width on screen
    sll t3, t1, 4           # lines * 16
    addiu t3, t3, PAD2
    subu fp, s4, t2
    sra fp, fp, 1           # box x
    subu s2, s5, t3
    addiu s2, s2, NBOTTOM   # box y (s2 reused)
    addiu t4, s7, 16
    lui t5, 0x00FF
    ori t5, t5, 0xFFFF
    and t4, t4, t5
    lui t5, 0x0300
    or t4, t4, t5
    sw t4, 0(s7)
    lui t5, 0x6000
    sw t5, 4(s7)
    sll t5, s2, 16
    or t5, t5, fp
    sw t5, 8(s7)
    sll t5, t3, 16
    or t5, t5, t2
    sw t5, 12(s7)
    move s3, s7             # last primitive so far
    addiu s7, s7, 16
    # letters
    addiu s4, s1, 4         # line records: u16 x, u16 count, bytes (padded to even)
    move s5, t1             # lines left
    addiu s0, s2, PAD       # y of this line (s0 reused: CUR no longer needed)
VD_LINE:
    beq s5, zero, VD_END
    nop
    lhu t8, 0(s4)           # pen (320-pixel units)
    lhu t9, 2(s4)           # count
    addiu s4, s4, 4
VD_CH:
    beq t9, zero, VD_LN
    nop
    lbu t0, 0(s4)
    addiu s4, s4, 1
    addiu t9, t9, -1
    la t1, GLY
    sll t0, t0, 2
    addu t1, t1, t0
    lbu t2, 0(t1)           # u
    lbu t3, 1(t1)           # v
    lbu t4, 2(t1)           # w
    lbu t5, 3(t1)           # 1 = blank
    mult t8, s6
    mflo t6
    sra t6, t6, 8
    addu t6, t6, fp         # x0
    addu t8, t8, t4         # pen += w
    mult t8, s6
    mflo t7
    sra t7, t7, 8
    addu t7, t7, fp         # x1
    bne t5, zero, VD_CH
    nop
    lw t0, 56(sp)
    nop
    sltu t0, s7, t0
    beq t0, zero, VD_CH     # buffer full: skip
    nop
    addiu t0, s7, 40
    lui t1, 0x00FF
    ori t1, t1, 0xFFFF
    and t0, t0, t1
    lui t1, 0x0900
    or t0, t0, t1
    sw t0, 0(s7)
    lui t0, 0x2D80
    ori t0, t0, 0x8080
    sw t0, 4(s7)
    sll t0, s0, 16
    or t1, t0, t6
    sw t1, 8(s7)            # xy0
    sll t1, t3, 8
    or t1, t1, t2
    lui a0, CLUTV
    or a0, a0, t1
    sw a0, 12(s7)           # clut | uv0
    or a0, t0, t7
    sw a0, 16(s7)           # xy1
    sll a3, t3, 8
    addu a1, t2, t4
    or a1, a1, a3
    lui a2, TPAGEV
    or a2, a2, a1
    sw a2, 20(s7)           # tpage | uv1
    addiu a2, s0, CELL
    sll a2, a2, 16
    or a3, a2, t6
    sw a3, 24(s7)           # xy2
    addiu a3, t3, CELL
    sll a3, a3, 8
    or t0, a3, t2
    sw t0, 28(s7)           # uv2
    or t0, a2, t7
    sw t0, 32(s7)           # xy3
    addu t0, t2, t4
    or t0, t0, a3
    sw t0, 36(s7)           # uv3
    move s3, s7
    b VD_CH
    addiu s7, s7, 40
VD_LN:
    andi t0, s4, 1
    addu s4, s4, t0         # records are padded to even
    addiu s5, s5, -1
    b VD_LINE
    addiu s0, s0, LH
VD_END:
    lw t0, 0(s3)            # last primitive: end of list
    lui t1, 0xFF00
    and t0, t0, t1
    lui t1, 0x00FF
    ori t1, t1, 0xFFFF
    or t0, t0, t1
    sw t0, 0(s3)
    la a0, RECTA            # font and palette into video memory (queued after the game's list)
    la a1, FONTA
    jal LOADIMAGE
    nop
    la a0, RECTB
    la a1, FONTB
    jal LOADIMAGE
    nop
    la a0, RECTC
    la a1, PAL
    jal LOADIMAGE
    nop
    la t0, CUR
    lw a0, 8(t0)
    jal ODOT
    nop
VD_RET:
    lw ra, 16(sp)
    lw s0, 20(sp)
    lw s1, 24(sp)
    lw s2, 28(sp)
    lw s3, 32(sp)
    lw s4, 36(sp)
    lw s5, 40(sp)
    lw s6, 44(sp)
    lw s7, 48(sp)
    lw fp, 52(sp)
    jr ra
    addiu sp, sp, 64

MSTART:                     # movie player set-up (jal $80090560 replaced); a2 = the movie's entry
    la t0, MOVENT
    subu t1, a2, t0
    addiu t2, zero, 40
    divu t1, t2
    mflo t1
    sltiu t3, t1, NMOV
    move t4, zero
    beq t3, zero, MS_D
    sll t1, t1, 2
    la t3, MKEYS
    addu t3, t3, t1
    lw t4, 0(t3)
MS_D:
    la t5, MCUR
    sw t4, 0(t5)
    lui t6, %hi(VCOUNT)
    lw t6, %lo(VCOUNT)(t6)
    nop
    sw t6, 4(t5)
    j MPLAY
    nop

MSLICE:                     # LoadImage(a0 = RECT of a 16-pixel strip, 24-bit; a1 = pixels) replaced
    addiu sp, sp, -72
    sw ra, 16(sp)
    sw a0, 20(sp)
    sw a1, 24(sp)
    sw s0, 28(sp)
    sw s1, 32(sp)
    sw s2, 36(sp)
    sw s3, 40(sp)
    sw s4, 44(sp)
    sw s5, 48(sp)
    sw s6, 52(sp)
    sw s7, 56(sp)
    sw fp, 60(sp)
    la t0, MCUR
    lw t1, 0(t0)
    nop
    beq t1, zero, MSL_RET
    nop
    lui t2, %hi(VCOUNT)
    lw t2, %lo(VCOUNT)(t2)
    lw t3, 4(t0)
    nop
    subu t2, t2, t3
    lw t4, 0(t1)
    addiu t1, t1, 4
    move s1, zero
MSL_L:
    beq t4, zero, MSL_HAVE
    nop
    lhu t5, 0(t1)
    lhu t6, 2(t1)
    slt t7, t2, t5
    bne t7, zero, MSL_N
    slt t7, t2, t6
    beq t7, zero, MSL_N
    nop
    lw s1, 4(t1)
    b MSL_HAVE
    nop
MSL_N:
    addiu t4, t4, -1
    b MSL_L
    addiu t1, t1, 8
MSL_HAVE:
    beq s1, zero, MSL_RET
    nop
    lw a0, 20(sp)
    lw s7, 24(sp)           # pixels
    lh t0, 0(a0)            # x (16-bit units)
    lh t3, 4(a0)            # w (units)
    addiu t4, zero, 3
    sll t0, t0, 1
    divu t0, t4
    mflo s2                 # strip x in pixels
    sll s6, t3, 1           # bytes per row
    nop
    divu s6, t4
    mflo s3                 # strip width in pixels
    lhu t5, 0(s1)           # box W
    lbu t6, 2(s1)           # lines
    nop
    sll t7, t6, 4
    addiu t7, t7, PAD2      # box H
    addiu s0, zero, 320
    subu s0, s0, t5
    sra s0, s0, 1           # box x
    addiu s4, zero, MBASE
    subu s4, s4, t7         # box y
    addu t8, s0, t5
    addu t9, s2, s3
    move a2, s0
    slt v0, s0, s2
    beq v0, zero, MS_C0
    nop
    move a2, s2
MS_C0:
    move a3, t8
    slt v0, t9, t8
    beq v0, zero, MS_C1
    nop
    move a3, t9
MS_C1:
    slt v0, a2, a3
    beq v0, zero, MSL_RET
    nop
    move t0, s4             # black box rows
    addu t1, s4, t7
MS_FR:
    slt v0, t0, t1
    beq v0, zero, MS_FD
    nop
    mult t0, s6
    mflo t2
    addu t2, t2, s7
    subu t3, a2, s2
    sll t4, t3, 1
    addu t3, t3, t4
    addu t2, t2, t3
    subu t5, a3, a2
MS_FC:
    sb zero, 0(t2)
    sb zero, 1(t2)
    sb zero, 2(t2)
    addiu t5, t5, -1
    bgtz t5, MS_FC
    addiu t2, t2, 3
    b MS_FR
    addiu t0, t0, 1
MS_FD:
    addiu a2, s1, 4         # line records
    lbu a3, 2(s1)           # lines left
    addiu fp, s4, PAD       # y of the line
MS_LN:
    beq a3, zero, MSL_RET
    nop
    lhu t8, 0(a2)
    lhu t9, 2(a2)
    addiu a2, a2, 4
    addu t8, t8, s0         # pen
MS_CH:
    beq t9, zero, MS_LE
    nop
    lbu t0, 0(a2)
    addiu a2, a2, 1
    addiu t9, t9, -1
    la t1, GLY
    sll t0, t0, 2
    addu t1, t1, t0
    lbu v0, 0(t1)           # u
    lbu v1, 1(t1)           # v
    lbu t2, 3(t1)           # blank
    lbu t1, 2(t1)           # w
    move t3, t8             # glyph x
    addu t8, t8, t1
    bne t2, zero, MS_CH
    nop
    move t4, t3             # columns t4..t5-1 = glyph (w+1 wide) inside the strip
    slt t6, t4, s2
    beq t6, zero, MS_G0
    nop
    move t4, s2
MS_G0:
    addu t5, t3, t1
    addiu t5, t5, 1
    addu t6, s2, s3
    slt t7, t6, t5
    beq t7, zero, MS_G1
    nop
    move t5, t6
MS_G1:
    slt t7, t4, t5
    beq t7, zero, MS_CH
    nop
    move t6, zero           # row
MS_GR:
    move t7, t4
MS_GC:
    subu a0, t7, t3
    addu a0, a0, v0         # u
    addu a1, v1, t6         # v
    sltiu t0, a1, 224
    bne t0, zero, MS_FB
    nop
    addiu t0, a1, -224
    sll t0, t0, 7
    srl t2, a0, 1
    addu t0, t0, t2
    la t2, FONTA
    b MS_FP
    addu t0, t0, t2
MS_FB:
    addiu t0, a1, -144
    sll t0, t0, 5
    addiu t2, a0, -192
    srl t2, t2, 1
    addu t0, t0, t2
    la t2, FONTB
    addu t0, t0, t2
MS_FP:
    lbu t0, 0(t0)
    andi t2, a0, 1
    beq t2, zero, MS_LO
    nop
    srl t0, t0, 4
MS_LO:
    andi t0, t0, 15
    beq t0, zero, MS_NX
    nop
    la t2, LEVB
    addu t2, t2, t0
    lbu t2, 0(t2)
    addu t0, fp, t6
    mult t0, s6
    mflo t0
    addu t0, t0, s7
    subu s5, t7, s2
    sll a0, s5, 1
    addu s5, s5, a0
    addu t0, t0, s5
    sb t2, 0(t0)
    sb t2, 1(t0)
    sb t2, 2(t0)
MS_NX:
    addiu t7, t7, 1
    slt t0, t7, t5
    bne t0, zero, MS_GC
    nop
    addiu t6, t6, 1
    slti t0, t6, CELL
    bne t0, zero, MS_GR
    nop
    b MS_CH
    nop
MS_LE:
    andi t0, a2, 1
    addu a2, a2, t0
    addiu a3, a3, -1
    b MS_LN
    addiu fp, fp, LH
MSL_RET:
    lw ra, 16(sp)
    lw a0, 20(sp)
    lw a1, 24(sp)
    lw s0, 28(sp)
    lw s1, 32(sp)
    lw s2, 36(sp)
    lw s3, 40(sp)
    lw s4, 44(sp)
    lw s5, 48(sp)
    lw s6, 52(sp)
    lw s7, 56(sp)
    lw fp, 60(sp)
    j LOADIMAGE
    addiu sp, sp, 72

    .align 4
CUR: .word 0, 0, 0, 0       # list, start VSync, current primitive buffer, VSync last drawn
MCUR: .word 0, 0            # movie: list, start VSync
LEVB: .byte 0, LV1, LV2, LV3
RECTA: .half AX, AY, AW, AH
RECTB: .half BX, BY, BW, BH
RECTC: .half CX, CY, 16, 1
"""


def record(text, g, gidx):
    """{u16 W, u8 lines, u8 0, per line: u16 x, u16 count, glyph numbers (padded to even)}, padded to 4."""
    lines = wrap(text, g)
    ws = [sum(g[c][0] for c in ln) for ln in lines]
    W = max(ws) + 12
    r = struct.pack("<HBB", W, len(lines), 0)
    for ln, w in zip(lines, ws):
        r += struct.pack("<HH", (W - w) // 2, len(ln)) + bytes(gidx[c] for c in ln)
        if len(r) % 2:
            r += b"\0"
    while len(r) % 4:
        r += b"\0"
    return r


def build(exe):
    """exe: program (bytearray), edited in place. Returns a summary string."""
    ft = file_table(exe)
    clips = load_rows()
    segs = {k: segments(v) for k, v in clips.items()}
    msegs = {k: segments(v) for k, v in load_movie_rows().items()}
    st = staff_segments()
    if st:
        msegs["STAFF"] = st
    chars = {c for v in list(segs.values()) + list(msegs.values()) for _, _, t in v for c in t if c != "\n"} | {" "}
    assert all(32 <= ord(c) < 127 for c in chars), sorted(c for c in chars if not 32 <= ord(c) < 127)
    g = glyphs(chars)
    place, fa, fb = font_page(g)
    order = sorted(place)
    gly = b"".join(bytes((place[c][0], place[c][1], place[c][2], 1 if c == " " else 0)) for c in order)
    gidx = {c: i for i, c in enumerate(order)}
    ext = {"PLAYXA": PLAYXA, "VCOUNT": VCOUNT, "XAFLAG": XAFLAG, "DRAWENV": DRAWENV, "LOADIMAGE": LOADIMAGE,
           "DOT_CONT": DRAWOTAG + 8, "DOTE_CONT": DRAWOTAGENV + 8, "PRIMLIM": PRIMSZ - 48, "PAD": PAD, "PAD2": 2 * PAD, "BOTTOM": BOTTOM, "NBOTTOM": -BOTTOM, "LH": LH, "CELL": CELL,
           "CLUTV": CLUT, "TPAGEV": TPAGE, "AX": UP_A[0], "AY": UP_A[1], "AW": UP_A[2], "AH": UP_A[3],
           "BX": UP_B[0], "BY": UP_B[1], "BW": UP_B[2], "BH": UP_B[3], "CX": CLUT_XY[0], "CY": CLUT_XY[1],
           "MOVENT": MOVENT, "NMOV": len(MOVIES), "MPLAY": MPLAY, "MBASE": MBASE,
           "LV1": LEVELS[1], "LV2": LEVELS[2], "LV3": LEVELS[3]}
    for k in ("MKEYS", "KEYS", "GLY", "PRIMA", "PRIMB", "FONTA", "FONTB", "PAL"):
        ext[k] = 0
    code, sym = assemble(ASM, CODE[0], ext)
    # layout of the CODE block: code | PAL | FONTA | FONTB | GLY | PRIMA | PRIMB | KEYS | lists | records...
    pos = CODE[0] + len(code)
    lay = {}
    for name, size in (("PAL", 32), ("FONTA", len(fa)), ("FONTB", len(fb)), ("GLY", len(gly)),
                       ("PRIMA", PRIMSZ), ("PRIMB", PRIMSZ)):
        lay[name] = pos
        pos += (size + 3) & ~3
    keys = sorted(segs)
    lay["KEYS"] = pos
    pos += 4 + 12 * len(keys)
    lay["MKEYS"] = pos
    pos += 4 * len(MOVIES)
    lists_at = pos
    lists = bytearray()
    recs = []                       # (list offset of the record pointer, record bytes)
    mlist = {}
    for m in MOVIES:
        if m not in msegs:
            continue
        mlist[m] = lists_at + len(lists)
        lists += struct.pack("<I", len(msegs[m]))
        for s, e, text in msegs[m]:
            recs.append((len(lists) + 4, record(text, g, gidx)))
            lists += struct.pack("<HHI", round((s + MLAT) * HZ), round((e + MLAT) * HZ), 0)
    for k in keys:
        lists_k = lists_at + len(lists)
        lists += struct.pack("<I", len(segs[k]))
        for s, e, text in segs[k]:
            r = record(text, g, gidx)
            a, b = round((s + LAT) * HZ), round((e + LAT) * HZ)
            recs.append((len(lists) + 4, r))
            lists += struct.pack("<HHI", a, b, 0)
        k_list = lists_k
        segs[k] = k_list
    pos += len(lists)
    # records: fill the rest of CODE, then the other blocks
    blocks = [[pos, CODE[1]]] + [list(b) for b in MORE]
    rec_at = []
    for off, r in recs:
        for b in blocks:
            if b[0] + len(r) <= b[1]:
                rec_at.append(b[0])
                b[0] += len(r)
                break
        else:
            raise SystemExit("subtitle text does not fit")
    for (off, r), a in zip(recs, rec_at):
        struct.pack_into("<I", lists, off, a)
    ext.update(lay)
    code, sym = assemble(ASM, CODE[0], ext)
    kt = struct.pack("<I", len(keys))
    for k in keys:
        lba = ft[GROUPS_NAME % k[0]][0]
        kt += struct.pack("<III", lba, k[1], segs[k])

    mk = b"".join(struct.pack("<I", mlist.get(m, 0)) for m in MOVIES)

    def put(addr, data):
        o = fo(addr)
        assert exe[o:o + len(data)] == bytes(len(data)), "area not empty at %08X" % addr
        exe[o:o + len(data)] = data
    put(CODE[0], code)
    put(lay["PAL"], clut())
    put(lay["FONTA"], fa)
    put(lay["FONTB"], fb)
    put(lay["GLY"], gly)
    put(lay["KEYS"], kt)
    put(lay["MKEYS"], mk)
    put(lists_at, bytes(lists))
    for (off, r), a in zip(recs, rec_at):
        put(a, r)
    for c in CALLS:
        assert struct.unpack_from("<I", exe, fo(c))[0] == 0x0C000000 | (PLAYXA >> 2 & 0x3FFFFFF), hex(c)
        struct.pack_into("<I", exe, fo(c), 0x0C000000 | (sym["VON"] >> 2 & 0x3FFFFFF))
    for at, old, new in ((MPLAY_CALL, MPLAY, "MSTART"), (MSLICE_CALL, LOADIMAGE, "MSLICE")):
        assert struct.unpack_from("<I", exe, fo(at))[0] == 0x0C000000 | (old >> 2 & 0x3FFFFFF), hex(at)
        struct.pack_into("<I", exe, fo(at), 0x0C000000 | (sym[new] >> 2 & 0x3FFFFFF))
    at, old, new = CLEAR_END
    assert struct.unpack_from("<2I", exe, fo(at)) == old, [hex(x) for x in struct.unpack_from("<2I", exe, fo(at))]
    struct.pack_into("<2I", exe, fo(at), *new)
    assert struct.unpack_from("<2I", exe, fo(DRAWOTAG)) == DOT_OLD
    struct.pack_into("<2I", exe, fo(DRAWOTAG), 0x08000000 | (sym["DOT"] >> 2 & 0x3FFFFFF), 0)
    assert struct.unpack_from("<2I", exe, fo(DRAWOTAGENV)) == DOTE_OLD
    struct.pack_into("<2I", exe, fo(DRAWOTAGENV), 0x08000000 | (sym["DOTE"] >> 2 & 0x3FFFFFF), 0)
    used = blocks[0][0] - CODE[0]
    build.sym, build.lay, build.keys = sym, lay, list(zip(keys, [segs[k] for k in keys]))
    return "voice + movie subtitles: %d clips + %d movies, %d lines; code block used %d of %d bytes; others %s" % (
        len(keys), len(mlist), len(recs), used, CODE[1] - CODE[0], [hex(b[0]) for b in blocks[1:]])


def preview(out):
    from PIL import Image, ImageDraw
    clips = load_rows()
    segs = {k: segments(v) for k, v in clips.items()}
    chars = {c for v in segs.values() for _, _, t in v for c in t} | {" "}
    g = glyphs(chars)
    boxes = []
    for k in sorted(segs):
        for s, e, t in segs[k]:
            lines = wrap(t, g)
            ws = [sum(g[c][0] for c in ln) for ln in lines]
            W, H = max(ws) + 12, len(lines) * LH + 2 * PAD
            im = Image.new("L", (W, H), 0)
            for i, (ln, w) in enumerate(zip(lines, ws)):
                x = (W - w) // 2
                for c in ln:
                    cw, rows = g[c]
                    for yy in range(CELL):
                        for xx, q in enumerate(rows[yy]):
                            if q:
                                im.putpixel((min(W - 1, x + xx), PAD + i * LH + yy), LEVELS[q])
                    x += cw
            boxes.append(("%s/%d %.1f" % (k[0], k[1], s), im))
    cols = 3
    per = (len(boxes) + cols - 1) // cols
    colh = [sum(b.height + 14 for _, b in boxes[c * per:(c + 1) * per]) for c in range(cols)]
    sh = Image.new("L", (420 * cols, max(colh)), 60)
    dr = ImageDraw.Draw(sh)
    for c in range(cols):
        y = 0
        for lab, b in boxes[c * per:(c + 1) * per]:
            dr.text((420 * c + 2, y), lab, fill=255)
            sh.paste(b, (420 * c + 96 + (320 - b.width) // 2, y + 12))
            y += b.height + 14
    sh.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2])

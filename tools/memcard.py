"""Memory-card messages (program text, Shift-JIS, drawn 2 bytes a character with the console's kanji ROM via
Krom2RawAdd $8001C21C): English in full-width letters, each string in its own place, same length (padded with
full-width spaces, centred where the Japanese was centred).
    python -X utf8 -I tools/memcard.py list
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# file offset in SLPS_005.22: (English, centre?)  - None = keep
TEXT = {
    0x75920: ("Memory Card", True),
    0x75964: ("→Load", True),
    0x759A8: ("Save", True),
    0x75A74: ("|" + " " * 9 + "\u2192Yes" + " " * 3 + "No" + " " * 12 + "|", False),
    0x75AC8: ("No Story Mode", True),
    0x75AE8: ("save was found;", True),
    0x75B08: ("starting anew.", True),
    0x75B28: ("Card unformatted! No file.", 25),
    0x75B60: ("Memory card damaged.", 25),
    0x75B8C: ("Save cancelled.", 25),
    0x75BB0: ("Load cancelled.", 25),
    0x75BD4: ("Save failed. Try again.", 25),
    0x75C08: ("Format failed. Try again.", 25),
    0x75C3C: ("Save complete.", 25),
    0x75C60: ("Load complete.", 25),
    0x75C84: ("Overwrite saved data?", 25),
    0x75CB4: ("Load saved data?", 25),
    0x75CE4: ("Card unformatted. Format?", 25),
    0x75D18: ("Not enough free space.", 25),
    0x75D48: ("No file found.", 25),
    0x75D70: ("Insert card in slot 1.", 25),
    0x75DF8: ("Reading card", True),
}


def full(s):
    out = []
    for c in s:
        if c == " ":
            out.append("　")
        elif c == "|":
            out.append("｜")
        elif 0x21 <= ord(c) <= 0x7E:
            out.append(chr(ord(c) + 0xFEE0))
        else:
            out.append(c)
    return "".join(out).encode("cp932")


# Save-file name (shown by the console's memory-card screen; the game copies it with strcpy into the 64-byte
# title field of the save header). The Japanese one has room for 17 characters, so the English one goes in our
# spare memory (end of the last voicesubs MORE block) and the two places that load its address point there.
TITLE = "Ranma 1/2 Battle Renaissance"
TITLE_OLD = 0x800855D4
TITLE_AT = 0x80076BC0          # 64 bytes, kept free in voicesubs.MORE
TITLE_REFS = (0x80097FD4, 0x800980D4)   # lui a1,0x8008 ; addiu a1,a1,0x55D4


def fo(a):
    return a - 0x80010000 + 0x800


def save_title(exe):
    import struct
    t = full(TITLE) + b"\0"
    assert len(t) <= 64
    o = fo(TITLE_AT)
    assert exe[o:o + 64] == bytes(64), "title area not empty"
    exe[o:o + len(t)] = t
    hi, lo = (TITLE_AT + 0x8000) >> 16, TITLE_AT & 0xFFFF
    for at in TITLE_REFS:
        assert struct.unpack_from("<2I", exe, fo(at)) == (0x3C058008, 0x24A555D4), hex(at)
        struct.pack_into("<2I", exe, fo(at), 0x3C050000 | hi, 0x24A50000 | lo)


def build(exe):
    save_title(exe)
    n = 0
    for off, (en, centre) in TEXT.items():
        end = exe.index(b"\0", off)
        old = exe[off:end]
        old.decode("cp932")
        chars = len(old) // 2
        assert len(en) <= chars, (hex(off), en, chars)
        if centre is True:
            lead = (chars - len(en)) // 2
            en = " " * lead + en + " " * (chars - len(en) - lead)
        elif centre:                    # centred in a field `centre` characters wide (strings start at its left)
            lead = max(0, min(round((centre - len(en)) / 2), chars - len(en)))
            en = " " * lead + en + " " * (chars - len(en) - lead)
        else:
            assert len(en) == chars, (en, chars)
        new = full(en)
        assert len(new) == len(old)
        exe[off:end] = new
        n += 1
    return "memory card: %d messages" % n


if __name__ == "__main__":
    exe = bytearray(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "disc",
                                      "SLPS_005.22"), "rb").read())
    for off in TEXT:
        print(hex(off), exe[off:exe.index(b"\0", off)].decode("cp932"))
    print(build(exe))
    for off in TEXT:
        print(hex(off), exe[off:exe.index(b"\0", off)].decode("cp932"))

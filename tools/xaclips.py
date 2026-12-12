"""Cut an XA stream file (raw 2352-byte sectors, as tools/disc.py extracts it) into one WAV per clip.
A clip = the audio sectors of one (file, channel) up to and including a sector with the end-of-record /
end-of-file mark. Decodes XA ADPCM itself (no ffmpeg).

  python -X utf8 -I tools/xaclips.py work/disc/RANMA.XAS work/audio/xas
      -> OUTDIR/c{channel}_{n:03d}.wav + OUTDIR/index.tsv
         (clip, file, channel, first sector, last sector (file-relative), sectors, seconds, rate, stereo)
"""
import os
import struct
import sys
import wave

K0 = (0, 60, 115, 98, 122)
K1 = (0, 0, -52, -55, -60)


def decode_sector(data, stereo, hist):
    """data = 2304 bytes (18 sound groups of 128). hist = [[old, older], [old, older]]. Returns list of samples
    (interleaved L R when stereo)."""
    out = []
    for g in range(18):
        grp = data[g * 128:(g + 1) * 128]
        for u in range(8):
            p = grp[4 + u]
            shift, filt = p & 0x0F, min(p >> 4, 4)
            ch = (u & 1) if stereo else 0
            h = hist[ch]
            smp = []
            for k in range(28):
                b = grp[16 + k * 4 + u // 2]
                n = (b >> 4) if u & 1 else (b & 0x0F)
                if n >= 8:
                    n -= 16
                s = ((n << 12) >> shift) + ((h[0] * K0[filt] + h[1] * K1[filt] + 32) >> 6)
                s = max(-32768, min(32767, s))
                h[1], h[0] = h[0], s
                smp.append(s)
            if stereo:
                if u & 1 == 0:
                    left = smp
                else:
                    for a, b2 in zip(left, smp):
                        out += (a, b2)
            else:
                out += smp
    return out


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    d = open(src, "rb").read()
    n = len(d) // 2352
    cur = {}           # (file, channel) -> dict
    count = {}
    rows = []

    def flush(key, last):
        c = cur.pop(key)
        k = count.get(key[1], 0)
        count[key[1]] = k + 1
        name = f"c{key[1]}_{k:03d}"
        nch = 2 if c["stereo"] else 1
        with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
            w.setnchannels(nch)
            w.setsampwidth(2)
            w.setframerate(c["rate"])
            w.writeframes(struct.pack(f"<{len(c['pcm'])}h", *c["pcm"]))
        secs = len(c["pcm"]) / nch / c["rate"]
        rows.append((name, key[0], key[1], c["first"], last, c["n"], f"{secs:.2f}", c["rate"], int(c["stereo"])))

    for i in range(n):
        s = d[i * 2352:(i + 1) * 2352]
        fn, ch, sm, ci = s[16:20]
        if not sm & 0x04:
            continue
        key = (fn, ch)
        if key not in cur:
            cur[key] = {"first": i, "n": 0, "pcm": [], "stereo": bool(ci & 1), "rate": 18900 if ci & 4 else 37800,
                        "hist": [[0, 0], [0, 0]]}
        c = cur[key]
        c["n"] += 1
        c["pcm"] += decode_sector(s[24:24 + 2304], c["stereo"], c["hist"])
        if sm & 0x81:
            flush(key, i)
    for key in list(cur):
        flush(key, -1)
    rows.sort(key=lambda r: r[3])
    with open(os.path.join(out, "index.tsv"), "w", encoding="utf8") as f:
        f.write("clip\tfile\tchannel\tfirst\tlast\tsectors\tseconds\trate\tstereo\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    print(len(rows), "clips ->", out)


if __name__ == "__main__":
    main()

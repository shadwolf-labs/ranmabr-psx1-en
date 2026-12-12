"""Build the first script tables from the merged speech recognition (script/ja/asr_merged.tsv).
Never overwrites: writes script/voices.tsv and script/movies.tsv only when they do not exist yet.

  python -X utf8 -I tools/make_script.py

voices.tsv: ID GROUP CHANNEL CLIP START END AGREE JAPANESE ENGLISH NOTE
  GROUP = the developer's file name (AK_A ... SP_B, NOTES.md), CHANNEL 0-7 = the clip inside the group;
  the game plays a clip as (file, channel), so subtitles are keyed by GROUP + CHANNEL; START/END in seconds
  from the clip start. Music groups (BGM01/BGM02) are left out.
movies.tsv: ID MOVIE START END AGREE JAPANESE ENGLISH NOTE
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = [("AK_A", 0), ("AK_B", 5208), ("BGM01", 14376), ("BGM02", 29600), ("GM_A", 43680), ("GM_B", 46896),
          ("HA_A", 58808), ("HA_B", 61944), ("KM_A", 75744), ("KM_B", 79576), ("KN_A", 90888), ("KN_B", 94928),
          ("OPENING", 109600), ("RG_A", 121520), ("RG_B", 124672), ("RM_A", 136144), ("RM_B", 139176),
          ("RUSUDEN", 148832), ("SP_A", 150256), ("SP_B", 153856)]
MOVIES = ["BUMPER", "DEMO", "ED_AKA", "ED_GEN", "ED_HAP", "ED_KUM", "ED_KUN", "ED_RAN", "ED_RYO", "ED_SHA",
          "HACHIBU", "STAFF", "STORYOP", "TITLE"]


def group_of(sector):
    g = None
    for name, start in GROUPS:
        if sector >= start:
            g = (name, start)
    return g


def main():
    idx = {r["clip"]: r for r in csv.DictReader(open(os.path.join(ROOT, "work/audio/xas/index.tsv"),
                                                     encoding="utf8"), delimiter="\t")}
    rows = list(csv.DictReader(open(os.path.join(ROOT, "script/ja/asr_merged.tsv"), encoding="utf8"),
                               delimiter="\t"))
    voices, movies = [], []
    for r in rows:
        name = r["NAME"]
        jp = r["CONSENSUS"]
        if name.startswith("m"):
            movies.append([MOVIES[int(name[1:])], name, r["START"], r["END"], r["AGREE"], jp, "", ""])
            continue
        c = idx[name]
        g, start = group_of(int(c["first"]))
        if g.startswith("BGM"):
            continue
        voices.append([g, c["channel"], name, r["START"], r["END"], r["AGREE"], jp, "", ""])
    voices.sort(key=lambda v: (v[0], int(v[1]), float(v[3])))
    for path, head, data in [("script/voices.tsv", ["ID", "GROUP", "CHANNEL", "CLIP", "START", "END", "AGREE",
                                                    "JAPANESE", "ENGLISH", "NOTE"], voices),
                             ("script/movies.tsv", ["ID", "MOVIE", "FILE", "START", "END", "AGREE", "JAPANESE",
                                                    "ENGLISH", "NOTE"], movies)]:
        p = os.path.join(ROOT, path)
        if os.path.exists(p):
            print("kept existing", path)
            continue
        with open(p, "w", encoding="utf8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(head)
            for i, d in enumerate(data, 1):
                w.writerow([f"{'v' if 'voices' in path else 'm'}{i:03d}"] + d)
        print(path, len(data), "lines")


if __name__ == "__main__":
    sys.exit(main())

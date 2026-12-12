"""Write the whole script to script/Ranma_script.xlsx (Japanese, English, where it is used).
Source of truth: script/voices.tsv, script/movies.tsv (+ later tables). Not in git (game text).
  python -X utf8 tools/export_script.py          (needs openpyxl)
"""
import csv
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHO = {"AK": "Akane's story", "GM": "Genma's story", "HA": "Happosai's story", "KM": "Ryu Kumon's story",
       "KN": "Kuno's story", "RG": "Ryoga's story", "RM": "Ranma's story", "SP": "Shampoo's story",
       "OPENING": "story openings (Rouge appears)", "RUSUDEN": "answering-machine messages"}
MOVIE = {"BUMPER": "Rumic Soft logo", "DEMO": "opening movie", "STORYOP": "Story Mode intro", "STAFF": "staff roll",
         "HACHIBU": "seal scene", "TITLE": "title intro"}


def where_voice(g):
    k = g if g in WHO else g[:2]
    part = {"A": " (part 1)", "B": " (part 2)"}.get(g[-1], "") if "_" in g else ""
    return WHO.get(k, g) + part


def where_movie(m):
    if m.startswith("ED_"):
        return {"AKA": "Akane", "GEN": "Genma", "HAP": "Happosai", "KUM": "Ryu Kumon", "KUN": "Kuno",
                "RAN": "Ranma", "RYO": "Ryoga", "SHA": "Shampoo"}[m[3:]] + "'s ending"
    return MOVIE.get(m, m)


def tsv(path):
    p = os.path.join(ROOT, path)
    return list(csv.DictReader(open(p, encoding="utf8"), delimiter="\t")) if os.path.exists(p) else []


def sheet(wb, title, head, widths):
    ws = wb.create_sheet(title)
    ws.append(head)
    for c, w in zip(ws[1], widths):
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="444444")
        ws.column_dimensions[c.column_letter].width = w
    ws.freeze_panes = "A2"
    return ws


def wrap(ws):
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")


def main():
    wb = Workbook()
    wb.remove(wb.active)
    low = PatternFill("solid", fgColor="FFF2CC")
    ws = sheet(wb, "Voices", ["Id", "Where", "Clip (file / channel)", "Start s", "End s", "Japanese (speech recognition)",
                              "English subtitle", "Note"], [7, 30, 16, 8, 8, 60, 60, 30])
    for r in tsv("script/voices.tsv"):
        ws.append([r["ID"], where_voice(r["GROUP"]), f'{r["GROUP"]} / {r["CHANNEL"]}', float(r["START"]),
                   float(r["END"]), r["JAPANESE"], r["ENGLISH"], r["NOTE"]])
        if float(r["AGREE"] or 0) < 0.6:
            ws.cell(ws.max_row, 6).fill = low
    wrap(ws)
    ws = sheet(wb, "Movies", ["Id", "Movie", "Start s", "End s", "Japanese (speech recognition)", "English subtitle",
                              "Note"], [7, 26, 8, 8, 60, 60, 30])
    for r in tsv("script/movies.tsv"):
        ws.append([r["ID"], f'{where_movie(r["MOVIE"])} ({r["MOVIE"]})', float(r["START"]), float(r["END"]),
                   r["JAPANESE"], r["ENGLISH"], r["NOTE"]])
        if float(r["AGREE"] or 0) < 0.6:
            ws.cell(ws.max_row, 5).fill = low
    wrap(ws)
    if os.path.exists(os.path.join(ROOT, "script", "staff.tsv")):
        ws = sheet(wb, "Staff roll", ["Id", "Start s", "End s", "Japanese (on screen)", "English card (| = new line)",
                                      "Note"], [7, 8, 8, 60, 60, 40])
        for r in tsv("script/staff.tsv"):
            ws.append([r["ID"], float(r["START"]), float(r["END"]), r["JAPANESE"], r["ENGLISH"], r["NOTE"]])
            if r["NOTE"].startswith("guess"):
                ws.cell(ws.max_row, 5).fill = low
        wrap(ws)
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import signs
    ws = sheet(wb, "Signboards", ["No.", "Japanese (on the sign, / = new line)", "English (/ = new line)"], [6, 70, 80])
    for n, (jp, lines) in enumerate(zip(signs.JAPANESE, signs.SIGNS)):
        ws.append([n, jp, signs.english(lines)])
    wrap(ws)
    ws = sheet(wb, "Read me", ["About this sheet"], [110])
    for line in ["Japanese = what three speech-recognition models agreed on (yellow = they disagreed: check by ear).",
                 "Voices: story dialogue, played as (file, channel); the subtitles are keyed the same way.",
                 "Movies: times in seconds from the start of the movie.",
                 "Staff roll: English caption cards shown while each part of the credits scrolls by (yellow = a name reading is a guess).",
                 "Signboards: island-map signs (secret moves etc.), English in tools/signs.py (letters = button pictures: R L D U = arrows, O circle, T triangle, X cross, S square, P plus).",
                 "Source files: script/voices.tsv, script/movies.tsv, script/staff.tsv (edit those; this sheet is regenerated)."]:
        ws.append([line])
    out = os.path.join(ROOT, "script", "Ranma_script.xlsx")
    wb.save(out)
    print(out)


if __name__ == "__main__":
    main()

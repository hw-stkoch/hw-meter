"""Writes public/data.js (pair spacing, outlines, character table) from the variable font,
and pairs.js beside it with the spacing and outlines of all characters, loaded on demand.

Usage: python3 tools/fontdata.py VARIABLE.ttf STATIC-REGULAR.ttf VERSION [OUTPUT]
The outlines come from the static font, because its parts do not overlap. Needs fontTools and uharfbuzz.
"""
import json, pathlib, sys, unicodedata as ud
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

path, static, version = sys.argv[1:4]
out = sys.argv[4] if len(sys.argv) > 4 else "public/data.js"
tt = TTFont(path); cmap = tt.getBestCmap()
st = TTFont(static); scmap = st.getBestCmap(); glyphs = st.getGlyphSet()
font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"

def advance(text, kern):  # without the automatic forms, because the page draws the plain letters
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties()
    hb.shape(font, b, {"kern": kern, "calt": False, "rclt": False}); return b.glyph_positions[0].x_advance

pairs = [advance(l + r, True) - advance(l + r, False) for l in CHARS for r in CHARS]
def outline(c):
    pen = SVGPathPen(glyphs, lambda v: str(round(v))); glyphs[scmap[ord(c)]].draw(pen)
    return [glyphs[scmap[ord(c)]].width, pen.getCommands()]
outlines = {c: outline(c) for c in CHARS}

def group(c):
    if ord(c) in (0xAA, 0xBA, 0xB5) or ud.category(c)[0] not in "L": return "Figures and signs"
    name = ud.name(c)
    for s in ("Latin", "Cyrillic", "Greek"):
        if name.startswith(s.upper()): return s
    return "Latin" if c in "ʻʼʷ" else "Figures and signs"

table = {"Latin": "", "Cyrillic": "", "Greek": "", "Figures and signs": ""}
for c in map(chr, sorted(cmap)):
    if ud.category(c) not in ("Mn", "Zs", "Cf", "Cc"): table[group(c)] += c
dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
open(out, "w", encoding="utf-8").write(
    f"// Generated from HW Meter {version}. PAIRS: kerning in font units (4000 per em), Regular, row = left, column = right.\n"
    f"const CHARS={dump(CHARS)};\nconst PAIRS={dump(pairs)};\n"
    "// OUTLINES: character -> [advance width, SVG path], y pointing up\n"
    f"const OUTLINES={dump(outlines)};\nconst GLYPHS={dump(table)};\n")
print({k: len(v) for k, v in table.items()})

# All characters. Many share a row or a column (A and Ä), so each one is written only once.
every = "".join(table.values())
rows = {l: tuple(advance(l + r, True) - advance(l + r, False) for r in every) for l in every}
cols = dict(zip(every, zip(*rows.values())))
lefts, rights = list(dict.fromkeys(rows.values())), list(dict.fromkeys(cols.values()))
place = {c: i for i, c in reversed(list(enumerate(cols.values())))}
pathlib.Path(out).with_name("pairs.js").write_text(
    f"// Generated from HW Meter {version}. Kerning of a and b: values[left[a]][right[b]], both by position in chars.\n"
    f"const ALL={dump({'chars': every, 'left': [lefts.index(rows[c]) for c in every], 'right': [rights.index(cols[c]) for c in every], 'values': [[r[place[c]] for c in rights] for r in lefts], 'outlines': [outline(c) for c in every]})};\n", encoding="utf-8")
print(len(every), "characters,", len(lefts), "x", len(rights), "spacing groups")

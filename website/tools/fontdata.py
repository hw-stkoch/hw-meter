"""Writes public/data.js (pair spacing, outlines, character table) from the variable font.

Usage: python3 tools/fontdata.py VARIABLE.ttf STATIC-REGULAR.ttf VERSION [OUTPUT]
The outlines come from the static font, because its parts do not overlap. Needs fontTools and uharfbuzz.
"""
import json, sys, unicodedata as ud
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

path, static, version = sys.argv[1:4]
out = sys.argv[4] if len(sys.argv) > 4 else "public/data.js"
tt = TTFont(path); cmap = tt.getBestCmap()
st = TTFont(static); scmap = st.getBestCmap(); glyphs = st.getGlyphSet()
font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"

def advance(text, kern):
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties()
    hb.shape(font, b, {"kern": kern}); return b.glyph_positions[0].x_advance

pairs = [advance(l + r, True) - advance(l + r, False) for l in CHARS for r in CHARS]
outlines = {}
for c in CHARS:
    pen = SVGPathPen(glyphs, lambda v: str(round(v))); glyphs[scmap[ord(c)]].draw(pen)
    outlines[c] = [glyphs[scmap[ord(c)]].width, pen.getCommands()]

def group(c):
    if ord(c) in (0xAA, 0xBA, 0xB5) or ud.category(c)[0] not in "L": return "Figures and signs"
    name = ud.name(c)
    for s in ("Latin", "Cyrillic", "Greek"):
        if name.startswith(s.upper()): return s
    return "Latin" if c in "ʻʼ" else "Figures and signs"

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

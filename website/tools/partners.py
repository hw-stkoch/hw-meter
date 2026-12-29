"""Writes the partner fonts for languages that HW Meter cannot write yet.

Usage: python3 tools/partners.py HWMeter-Variable.ttf FOLDER
FOLDER holds the variable Noto Sans fonts from github.com/google/fonts, named NotoSansHebrew.ttf and so on,
and NotoSans.ttf for comparing the stems. Needs fontTools and brotli. Run it after tools/languages.py.
Each file holds only what the page needs. Hebrew, Arabic, Devanagari and Ethiopic get their whole basic block.
"""
import hashlib, io, json, pathlib, sys
from fontTools.pens.boundsPen import BoundsPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont, newTable
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.varLib.models import normalizeValue, piecewiseLinearMap

meter, folder = TTFont(sys.argv[1]), pathlib.Path(sys.argv[2])
own = set(meter.getBestCmap())
out = pathlib.Path("public/partner"); out.mkdir(exist_ok=True)
BLOCKS = {"NotoSansHebrew": [(0x5d0, 0x5f4)], "NotoSansArabic": [(0x600, 0x6ff)],
          "NotoSansDevanagari": [(0x900, 0x97f)], "NotoSansEthiopic": [(0x1200, 0x137f)]}

def stem(font, weight, char):
    """Width of a straight stem in thousandths of the size."""
    loc = {a.axisTag: weight if a.axisTag == "wght" else a.defaultValue for a in font["fvar"].axes}
    glyphs = font.getGlyphSet(location=loc); pen = BoundsPen(glyphs)
    glyphs[font.getBestCmap()[ord(char)]].draw(pen)
    return (pen.bounds[2] - pen.bounds[0]) / font["head"].unitsPerEm * 1000

latin = TTFont(folder / "NotoSans.ttf")
WEIGHTS = range(100, 901, 100)
noto = [stem(latin, w, "l") for w in WEIGHTS]
def matching(w):
    """Weight of Noto Sans with the same stem as HW Meter at weight w."""
    s = stem(meter, w, "I")
    if s <= noto[0]: return 100
    for i, w0 in enumerate(list(WEIGHTS)[:-1]):
        if s <= noto[i+1]: return w0 + 100 * (s - noto[i]) / (noto[i+1] - noto[i])
    return 900
match = {w: matching(w) for w in WEIGHTS}
print("weights", {k: round(v) for k, v in match.items()})

def write(font, chars, name):
    o = Options(); o.flavor = "woff2"; o.layout_features = ["*"]; o.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    o.notdef_outline = True; o.hinting = False
    buffer = io.BytesIO(); font.save(buffer); font = TTFont(buffer)
    s = Subsetter(o); s.populate(unicodes=chars); s.subset(font)
    font.flavor = "woff2"; p = out / "new.woff2"; font.save(p)
    file = f"{name}-{hashlib.sha256(p.read_bytes()).hexdigest()[:8]}.woff2"
    p.rename(out / file); print(file, len(chars), "characters", (out / file).stat().st_size)
    return file

fonts = {}
for old in out.glob("*.woff2"): old.unlink()
for f in sorted(pathlib.Path("src/text").glob("*.json")):
    page = json.loads(f.read_text(encoding="utf-8"))
    if "partner" not in page or page.get("draft"): continue
    name = page["partner"]; src = folder / f"{name}.ttf"
    chars = {ord(c) for c in f.read_text(encoding="utf-8") + pathlib.Path(f"public{page['path']}languages.js").read_text(encoding="utf-8")}
    for a, b in BLOCKS.get(name, []): chars |= set(range(a, b + 1))
    chars -= own | set(range(32))
    def load():
        t = TTFont(src)
        return instantiateVariableFont(t, {"wdth": 100}) if any(a.axisTag == "wdth" for a in t["fvar"].axes) else t
    t = load(); chars &= set(t.getBestCmap())
    if name in BLOCKS:
        # Same family as Noto Sans: move the weights so that the stems are as strong as in HW Meter
        a = next(a for a in t["fvar"].axes if a.axisTag == "wght"); ax = (a.minValue, a.defaultValue, a.maxValue)
        before = t["avar"].segments["wght"] if "avar" in t else {-1: -1, 0: 0, 1: 1}
        # The default has to stay the default, so weights below and above it are mapped separately
        m = {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0}
        for w in WEIGHTS:
            n = normalizeValue(w, ax)
            if n in m: continue
            v = piecewiseLinearMap(normalizeValue(match[w], ax), before)
            m[n] = min(v, 0) if n < 0 else max(v, 0)
        if "avar" not in t: t["avar"] = newTable("avar")
        t["avar"].segments = {"wght": dict(sorted(m.items()))}
    fonts[page["lang"]] = {"text": {"file": write(t, chars, name)}}
    label = {ord(c) for c in page["name"]}
    small = instantiateVariableFont(load(), {"wght": 400})
    fonts[page["lang"]]["name"] = {"file": write(small, label, name + "-name"), "range": ",".join(f"U+{c:X}" for c in sorted(label))}
(out / "fonts.json").write_text(json.dumps(fonts, indent=1) + "\n")

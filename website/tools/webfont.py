"""Splits the web font, so that a visitor loads only what the page shows.

Usage: python3 tools/webfont.py VERSION     Needs fontTools, brotli and uharfbuzz.
Reads the complete font from public/HWMeter-Variable.woff2.

Kerning, accents and language forms only work between letters of the same file. So the font is not
cut by script, because a comma after a Cyrillic word would lose its spacing. There are three files:
  start  every character of the website texts, small and capital, with all spacing between them
         at the optical sizes from 14
  all    the complete font. The page loads it when someone types a character that start does not
         have or chooses an optical size below 14, and then sets the whole text in it, see "one" in src/page.html
  grid   every character, without spacing, Regular only: for the character table
Writes public/font/ and src/font.json, which build.mjs reads. File names carry a checksum, so a new
version can go online in one push. Stops if any pair of characters in start is spaced or drawn
differently than in the complete font (outlines may differ by less than one of 4000 units). Run it again after a new font version or a change to a text.
"""
import hashlib, io, itertools, json, multiprocessing, pathlib, random, re, string, sys, unicodedata
import uharfbuzz as hb
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

out = pathlib.Path("public/font")
AXES = [dict(zip(("wght", "opsz", "slnt"), v)) for v in ((400, 14, 0), (100, 14, 0), (900, 14, -10), (600, 32, 0), (900, 32, -10), (250, 20, -5))]
COMMON = "\u00a0‘’‚“”„‹›«»–—…€£§©×·•ÄÖÜẞßÏïŸÿΪΫΐΰϊϋ"  # often typed, even if no text has them
FEATURES = ("tnum", "zero", "frac", "case", "ss01", "ss02", "ss03", "ss04", "ss05", "cpsp", "sups", "subs", "sinf", "numr", "dnom")

def needed(has):
    page = pathlib.Path("src/page.html").read_text(encoding="utf-8")
    page = re.sub(r"const MAPS=.*?\]\];", "", page, flags=re.S)  # the pair maps are drawings, not text
    texts = [p.read_text(encoding="utf-8") for p in sorted(pathlib.Path("src/text").glob("*.json"))]
    chars = set(map(chr, range(32, 127))).union(COMMON, page, pathlib.Path("src/404.html").read_text(encoding="utf-8"), *texts)
    # Capitals and small letters of all of them, for everyone who types their own language. No combining
    # marks: they turn into accented letters that start does not have, so such text is set in "all".
    chars |= {d for c in chars for d in c.upper() + c.lower()}
    return {ord(c) for c in chars if not unicodedata.combining(c)} & has, texts

def write(font, chars, name, features, limits=None):
    o = Options(); o.layout_features = features; o.notdef_outline = True; o.glyph_names = False; o.name_IDs = ["*"]
    s = Subsetter(o); s.populate(unicodes=chars); s.subset(font)
    if limits:
        font.flavor = None; b = io.BytesIO(); font.save(b); b.seek(0); font = instantiateVariableFont(TTFont(b, recalcTimestamp=False), limits)
    font.flavor = "woff2"
    b = io.BytesIO(); font.save(b); return save(b.getvalue(), name)

def save(data, name):
    file = f"{name}-{hashlib.sha256(data).hexdigest()[:8]}.woff2"; (out / file).write_bytes(data)
    print(f"{file}: {len(data)/1000:.0f} KB"); return file

def ranges(chars):
    r = []
    for c in sorted(chars):
        if r and c == r[-1][1] + 1: r[-1][1] = c
        else: r.append([c, c])
    return ",".join(f"U+{a:X}" + (f"-{b:X}" if b > a else "") for a, b in r)

def headline(font):
    """Widths of the letters of "international" at the weights 100 to 900, and the size that fills the line."""
    up, cmap = font["head"].unitsPerEm, font.getBestCmap(); sets = [font.getGlyphSet(location={"wght": w, "opsz": 32}) for w in range(100, 1000, 100)]
    adv = {c: [round(g[cmap[ord(c)]].width / up, 4) for g in sets] for c in "intreaol"}; width = 0
    for i, c in enumerate("international"):
        p = 8 * i / 12; k = min(7, int(p)); width += adv[c][k] + (adv[c][k+1] - adv[c][k]) * (p - k)
    return adv, int(9960 / width) / 100

class Shaper:
    """Text to a list of shapes and positions, at one point of the axes."""
    def __init__(self, path, axes):
        f = TTFont(path); f.flavor = None; b = io.BytesIO(); f.save(b)
        self.font = hb.Font(hb.Face(hb.Blob(b.getvalue()))); self.font.set_variations(axes); self.drawn = {}
    def shape(self, glyph):
        if glyph not in self.drawn:
            pen = []; add = lambda op: lambda *a: pen.append((op, *a[:-1]))
            d = hb.DrawFuncs(); d.set_move_to_func(add("M")); d.set_line_to_func(add("L")); d.set_quadratic_to_func(add("Q")); d.set_cubic_to_func(add("C")); d.set_close_path_func(add("Z"))
            self.font.draw_glyph(glyph, d, None); self.drawn[glyph] = pen
        return self.drawn[glyph]
    def __call__(self, text, features={}, language=None):
        b = hb.Buffer(); b.add_str(text); b.guess_segment_properties()
        if language: b.language = language
        hb.shape(self.font, b, features)
        return [(i.codepoint, i.cluster, p.x_advance, p.y_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]

def same(a, b, x, y, cache):
    """Equal positions, and outlines that differ by less than one of 4000 units: rounding when the axis is cut."""
    if len(x) != len(y): return False
    for p, q in zip(x, y):
        if p[1:] != q[1:]: return False
        k = p[0], q[0]
        if k not in cache:
            c, d = a.shape(p[0]), b.shape(q[0])
            cache[k] = len(c) == len(d) and all(m[0] == n[0] and all(abs(i - j) < 1 for i, j in zip(m[1:], n[1:])) for m, n in zip(c, d))
        if not cache[k]: return False
    return True

def compare(job):
    """Number of comparisons and the first differences between start and the complete font."""
    start, full, axes, texts, options = job; a, b = Shaper(start, axes), Shaper(full, axes); n, bad, cache = 0, [], {}
    for features, language in options:
        for t in texts:
            n += 1
            if not same(a, b, a(t, features, language), b(t, features, language), cache): bad.append((t, axes, features, language))
    return n, bad[:5]

if __name__ == "__main__":
    source = pathlib.Path("public/HWMeter-Variable.woff2").read_bytes(); font = TTFont(io.BytesIO(source), recalcTimestamp=False); has = set(font.getBestCmap())
    start, texts = needed(has); out.mkdir(exist_ok=True)
    for f in out.iterdir(): f.unlink()
    full = save(source, "all"); small = write(font, start, "start", ["*"], {"opsz": (14, 14, 32)})
    grid = TTFont(io.BytesIO(source), recalcTimestamp=False)
    for t in ("GPOS", "GSUB", "GDEF"): del grid[t]
    grid = instantiateVariableFont(grid, {"wght": 400, "slnt": 0, "opsz": (14, 14, 32)}); b = io.BytesIO(); grid.save(b); b.seek(0)
    grid = write(TTFont(b, recalcTimestamp=False), has, "grid", [])

    chars = [chr(c) for c in sorted(start)]; pairs = [a + b for a, b in itertools.product(chars, chars)]
    paths = (str(out / small), str(out / full)); plain = [({}, None)]
    words = [w for t in texts for w in re.findall(r'"((?:[^"\\]|\\.)*)"', t) if {ord(c) for c in w} <= start]
    jobs = [(*paths, x, pairs, plain) for x in AXES]
    jobs += [(*paths, AXES[0], [p for p in pairs if re.search("[\u0400-\u04ff]", p)], [({}, l)]) for l in ("bg", "sr", "mk")]
    jobs += [(*paths, x, words, [({f: True}, None) for f in FEATURES] + [({}, l) for l in (None, "bg", "sr")]) for x in AXES]
    signs = [p for p in pairs if ord(p[0]) < 0x250 and ord(p[1]) < 0x250 and not p.isalpha()]
    jobs += [(*paths, AXES[3], signs, [({f: True}, None)]) for f in FEATURES]
    # Codes such as B0Il5O and signs beside capitals change by themselves, depending on up to eleven neighbours
    rnd = random.Random(1); pools = (string.ascii_uppercase + "0123456789Il0", string.ascii_letters + "0123456789Il0OO", "AHILO0123lo()–—-: ", "ЯЖαΩÄéŁ012Il0O(-)")
    codes = ["".join(rnd.choices(rnd.choice(pools), k=rnd.randint(3, 14))) for _ in range(40000)] + ["B0Il5O", "(ABC)", "(A–B)", "11:17", "A-B", "TI-l0"]
    jobs += [(*paths, x, codes, [({}, None), ({"ss05": True}, None), ({"rclt": False, "calt": False}, None)]) for x in AXES[::2]]
    with multiprocessing.Pool() as pool: results = pool.map(compare, jobs, 1)
    bad = [x for _, b in results for x in b]
    if bad: sys.exit(f"start differs from the complete font: {bad[:5]}")
    print(f"{len(start)} characters in start, {len(has)} in all, {sum(n for n, _ in results)} comparisons, no difference")
    adv, size = headline(font)
    pathlib.Path("src/font.json").write_text(json.dumps({
        "version": sys.argv[1], "count": len(has), "start": f"/font/{small}", "all": f"/font/{full}", "grid": f"/font/{grid}", "range": ranges(start), "rest": ranges(has - start), "word_size": size, "adv": adv}, indent=1) + "\n", encoding="utf-8")

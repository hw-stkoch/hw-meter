"""Prepares the partner fonts for languages whose letters HW Meter does not have yet.

Usage: python3 tools/partner.py FOLDER     Needs fontTools and brotli.
FOLDER holds the variable fonts from https://github.com/google/fonts (ofl/notosans…), their
licences as OFL-<name>.txt and the slices japanese.txt, korean.txt and simplified-chinese.txt
from https://github.com/googlefonts/nam-files.

Every font is changed in two ways, so that it sits well beside HW Meter: its size, and its weight
axis, which is redrawn so that the stems at 100, 200 … 900 are as heavy as those of HW Meter.
Writes public/partner/ and src/partner.json, which build.mjs reads.
"""
import bisect, copy, hashlib, io, json, multiprocessing, pathlib, sys
from fontTools.pens.basePen import BasePen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

src, out = pathlib.Path(sys.argv[1]), pathlib.Path("public/partner")
METER = TTFont("public/HWMeter-Variable.woff2")
HAS, WEIGHTS = set(METER.getBestCmap()), range(100, 1000, 100)

# name, file, licence, size, letter whose stem is measured, letters of HW Meter it has to match,
# characters. The size brings Arabic, Hebrew and Hindi between x-height and capitals.
# East Asian fonts have Latin letters drawn to fit: match those, not the dense characters.
FONTS = {
    "ar": ("Noto Sans Arabic", "NotoSansArabic-wdth,wght", "notosansarabic", 1.08, "د", "n", [(0x600, 0x6FF), (0x750, 0x77F)]),
    "he": ("Noto Sans Hebrew", "NotoSansHebrew-wdth,wght", "notosanshebrew", 1.06, "ה", "Hn", [(0x591, 0x5F4)]),
    "hi": ("Noto Sans Devanagari", "NotoSansDevanagari-wdth,wght", "notosansdevanagari", 1.05, "न", "n", [(0x900, 0x97F), (0x200C, 0x200D)]),
    "am": ("Noto Sans Ethiopic", "NotoSansEthiopic-wdth,wght", "notosansethiopic", .96, "በ", "n", [(0x1200, 0x139F)]),
    "zh": ("Noto Sans SC", "NotoSansSC-wght", "notosanssc", 1, "H", "H", "gb2312"),
    "ja": ("Noto Sans JP", "NotoSansJP-wght", "notosansjp", 1, "H", "H", "shift_jis"),
    "ko": ("Noto Sans KR", "NotoSansKR-wght", "notosanskr", 1, "H", "H", "euc_kr")}
SLICES = {"zh": "simplified-chinese", "ja": "japanese", "ko": "korean"}

class Lines(BasePen):
    """Outline as line segments."""
    def __init__(self, gs): super().__init__(gs); self.seg = []
    def _moveTo(self, p): self.p = self.start = p
    def _lineTo(self, p): self.seg.append((self.p, p)); self.p = p
    def _qCurveToOne(self, a, b):
        p = self.p
        for i in range(1, 17):
            t = i / 16; self._lineTo(tuple((1-t)**2*p[k] + 2*t*(1-t)*a[k] + t*t*b[k] for k in (0, 1)))
    def _closePath(self): self._lineTo(self.start)

def stem(font, char, **loc):
    """Width of the upright stroke in thousandths of the size."""
    gs = font.getGlyphSet(location=loc); pen = Lines(gs); gs[font.getBestCmap()[ord(char)]].draw(pen)
    ys = [y for s in pen.seg for _, y in s]; lo, hi, found = min(ys), max(ys), []
    for i in range(3, 38):
        y = lo + (hi - lo) * i / 40 + .013
        xs = sorted((p[0] + (y-p[1]) / (q[1]-p[1]) * (q[0]-p[0]), 1 if q[1] > p[1] else -1) for p, q in pen.seg if (p[1] <= y) != (q[1] <= y))
        w = 0
        for x, d in xs:
            if not w: start = x
            w += d
            if not w and x - start > 4: found.append(x - start)
    found.sort(); return found[len(found)//5] / font["head"].unitsPerEm * 1000

def goal(letters, w):
    return sum(stem(METER, c, wght=w, opsz=o) for c in letters for o in (14, 32)) / len(letters) / 2

def norm(axis, v):
    d = axis.defaultValue
    return 0 if v == d else (v-d) / ((d-axis.minValue) if v < d else (axis.maxValue-d))

def along(points, x):
    xs = [p[0] for p in points]; i = min(max(bisect.bisect_left(xs, x), 1), len(xs) - 1)
    (a, b), (c, d) = points[i-1], points[i]; return b + (d-b) * (x-a) / (c-a)

def fitted(name, file, scale, letter, letters):
    font = TTFont(src / f"{file}.ttf")
    curve = [(stem(font, letter, wght=w) * scale, w) for w in range(100, 901, 50)]
    goals = [goal(letters, w) for w in WEIGHTS]
    to = [max(100, min(900, round(along(curve, g)))) for g in goals]
    if to[-2] == to[-1]: to[-2] = (to[-3] + to[-1]) // 2  # the partner is not bold enough: keep the last steps apart
    axis = next(a for a in font["fvar"].axes if a.axisTag == "wght")
    default = axis.defaultValue
    limits = {"wght": (to[0], to[0] if default == 100 else to[3], to[-1])}
    if any(a.axisTag == "wdth" for a in font["fvar"].axes): limits["wdth"] = 100
    font = instantiateVariableFont(font, limits)
    axis = font["fvar"].axes[0]
    old = sorted(font["avar"].segments["wght"].items()) if "avar" in font else [(-1, -1), (0, 0), (1, 1)]
    values = [along(old, norm(axis, w)) for w in to]
    axis.minValue, axis.defaultValue, axis.maxValue = 100, 100 if default == 100 else 400, 900
    if "avar" not in font:
        from fontTools.ttLib import newTable
        font["avar"] = newTable("avar")
    font["avar"].segments = {"wght": {-1: -1, 0: 0, 1: 1, **{norm(axis, w): v for w, v in zip(WEIGHTS, values)}}}
    font["fvar"].instances = []
    font["head"].unitsPerEm = round(font["head"].unitsPerEm / scale)
    for r in list(font["name"].names):
        if r.nameID not in (0, 13, 14): font["name"].names.remove(r)
    for i, s in {1: "Partner " + name.split()[-1], 2: "Regular", 4: "Partner " + name.split()[-1], 6: "Partner-" + name.split()[-1],
                 10: f"Part of {name}. Size and weight changed to sit beside HW Meter."}.items(): font["name"].setName(s, i, 3, 1, 0x409)
    for t in ("STAT", "MVAR", "BASE", "vhea", "vmtx", "VVAR", "VORG", "DSIG", "meta", "prep", "gasp"):
        if t in font: del font[t]
    b = io.BytesIO(); font.save(b); b.seek(0); font = TTFont(b, recalcTimestamp=False)
    now = [round(stem(font, letter, wght=w)) for w in WEIGHTS]
    print(f"{name}: x{scale}, weights {to}\n  stems {now}, HW Meter {[round(g) for g in goals]}")
    return font

def reduced(font, chars):
    f = copy.deepcopy(font); o = Options(); o.notdef_outline = True; o.name_IDs = ["*"]; o.layout_features = [x for x in o.layout_features if x not in ("vert", "vrt2", "palt", "halt")]
    s = Subsetter(o); s.populate(unicodes=chars); s.subset(f); return f

def write(font, chars, name):
    f = reduced(font, chars); f.flavor = "woff2"; f.save(out / name)
    data = (out / name).read_bytes(); file = name.replace(".", f"-{hashlib.sha256(data).hexdigest()[:8]}."); (out / name).rename(out / file)
    ranges, cs = [], sorted(chars)
    for c in cs:
        if ranges and c == ranges[-1][1] + 1: ranges[-1][1] = c
        else: ranges.append([c, c])
    r = ",".join(f"U+{a:X}" + (f"-{b:X}" if b > a else "") for a, b in ranges)
    return {"url": f"/partner/{file}", "range": r}, len(data)

face = lambda family, x: f'@font-face{{font-family:"{family}";src:url({x["url"]}) format("woff2");font-weight:100 900;font-display:{"block" if family == "Names" or not x.get("slice") else "swap"};unicode-range:{x["range"]}}}'
def common(c, codec):
    try: return len(chr(c).encode(codec)) == 2 or 0xFF61 <= c <= 0xFF9F
    except UnicodeEncodeError: return False

def language(lang):
    name, file, licence, scale, letter, letters, chars = FONTS[lang]
    font = fitted(name, file, scale, letter, letters); has = set(font.getBestCmap()) - HAS - set(range(0x20))
    raw = (pathlib.Path("src/text") / f"{lang}.json"); page = json.loads(raw.read_text(encoding="utf-8"))
    used = {ord(c) for c in raw.read_text(encoding="utf-8")}
    lost = {c for c in used - HAS - has if c > 0x20}
    if lost: print("  in no font:", [hex(c) for c in lost])
    (out / f"OFL-{name.replace(' ', '')}.txt").write_text((src / f"OFL-{licence}.txt").read_text(encoding="utf-8"), encoding="utf-8")
    entry, css = {"font": name, "licence": f"/partner/OFL-{name.replace(' ', '')}.txt"}, ""
    entry["name"] = face("Names", write(font, {ord(c) for c in page["name"]} & has, f"name-{lang}.woff2")[0])
    if lang not in SLICES:
        x, n = write(font, {c for c in has if any(a <= c <= b for a, b in chars)} | (used & has), f"{lang}.woff2"); print(f"  {n//1024} KB")
    else:
        font = reduced(font, (used & has) | {c for c in has if common(c, chars)})
        # The first file holds what the page itself says. The rest loads piece by piece when someone types it.
        x, n = write(font, used & has, f"{lang}.woff2"); print(f"  page {n//1024} KB", end="")
        order, seen = [], set(used)
        for line in reversed((src / f"{SLICES[lang]}.txt").read_text(encoding="utf-8").splitlines()):  # most frequent last
            if line.strip().startswith("codepoints:"):
                c = int(line.split(":")[1].split("#")[0])
                if c in has and c not in seen and common(c, chars): seen.add(c); order.append(c)
        total = 0; faces = []
        for i in range(0, len(order), 240):
            y, k = write(font, set(order[i:i+240]), f"{lang}-{i//240+1:02}.woff2"); total += k; faces.append(face("Partner", {**y, "slice": 1}))
        css = "\n".join(faces) + "\n"; file = f"{lang}-{hashlib.sha256(css.encode()).hexdigest()[:8]}.css"; (out / file).write_text(css, encoding="utf-8")
        entry["css"] = f"/partner/{file}"
        print(f", {len(order)} more characters in {len(faces)} files, {total//1024} KB")
    entry["url"], entry["face"] = x["url"], face("Partner", x)
    return lang, entry

if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    for f in out.iterdir(): f.unlink()
    with multiprocessing.Pool(4) as pool: result = dict(pool.map(language, FONTS, 1))
    pathlib.Path("src/partner.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

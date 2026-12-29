"""Writes languages.js for every language of the website: which languages HW Meter can write.

Usage: python3 tools/languages.py FONT.ttf CLDR-MISC-FULL CLDR-LOCALENAMES-FULL [DRAFTS]
DRAFTS, for example ar,he, includes these drafts for a preview.
The two folders are the unpacked npm packages cldr-misc-full and cldr-localenames-full.
Needs fontTools. Only checks that the letters exist, not their form or spacing.
"""
import collections, json, pathlib, re, sys, unicodedata as ud
from fontTools import unicodedata as fu
from fontTools.ttLib import TTFont

cmap = set(TTFont(sys.argv[1]).getBestCmap())
misc, names = (pathlib.Path(p) / "main" for p in sys.argv[2:4])
drafts = sys.argv[4].split(",") if len(sys.argv) > 4 else []
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
def table(loc, what):
    p = names / loc / f"{what}.json"
    return load(p)["main"][loc]["localeDisplayNames"][what] if p.exists() else {}

def parse(s):
    """Letters and clusters of a CLDR exemplar set such as [a b-d {ch} \\u0301]."""
    s = re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m[1], 16)), s.strip()[1:-1])
    out = re.findall(r"\{([^}]*)\}", s)
    chars = [c for c in re.sub(r"\{[^}]*\}", " ", s)]
    i = 0
    while i < len(chars):
        c = chars[i]
        if c == "\\": i += 1; out.append(chars[i])
        elif c == "-" and out and i + 1 < len(chars):
            out += map(chr, range(ord(chars[i-1]) + 1, ord(chars[i+1]) + 1)); i += 1
        elif not c.isspace(): out.append(c)
        i += 1
    return out

def has(c):
    return all(ord(x) in cmap for x in ud.normalize("NFC", c)) or all(ord(x) in cmap for x in ud.normalize("NFD", c))

def upper(c, lang):
    u = c.replace("i", "İ").upper() if lang in ("tr", "az") else c.upper()
    return u if len(u) == len(c) else c

en, sen = table("en", "languages"), table("en", "scripts")
rows, seen = [], set()
for d in sorted(misc.iterdir(), key=lambda p: (p.name.count("-"), p.name)):
    loc = d.name; lang, _, sc = loc.partition("-")
    if sc and not re.fullmatch("[A-Z][a-z]{3}", sc) or not (d / "characters.json").exists(): continue
    chars = parse(load(d / "characters.json")["main"][loc]["characters"]["exemplarCharacters"])
    count = collections.Counter(fu.script(x) for c in chars for x in c if ud.category(x)[0] == "L")
    for k in ("Zyyy", "Zinh"): count.pop(k, None)
    if not count or lang not in en: continue
    main = count.most_common(1)[0][0]
    if main in ("Hira", "Kana"): main = "Jpan"
    if lang == "ja": main = "Jpan"
    if lang == "ko": main = "Kore"
    if (lang, main) in seen: continue
    first = not any(l == lang for l, _ in seen); seen.add((lang, main))
    own, miss, script = table(loc, "languages").get(lang, ""), [], main
    if main in ("Latn", "Cyrl", "Grek"):
        # Single missing characters. Ukrainian and Breton are normally set with ’ instead of ʼ.
        need = [x for c in chars for v in (upper(c, lang), c) if not has(v) for x in ud.normalize("NFC", v)]
        miss = [x for x in dict.fromkeys(need) if ord(x) not in cmap and not (x == "ʼ" and lang in ("uk", "br"))]
        miss = ["◌" + x if ud.combining(x) else x for x in miss]
        if len(miss) > 10: miss = miss[:10] + ["…"]
        script = ""
    rows.append((lang, first, main, own, script, " ".join(miss)))

def capital(s, loc):
    return ("İ" if loc == "tr" and s[0] == "i" else s[0].upper()) + s[1:]

dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
for f in sorted(pathlib.Path("src/text").glob("*.json")):
    page = load(f)
    if page.get("draft") and f.stem not in drafts: continue
    loc = f.stem; names_, scripts = table(loc, "languages"), table(loc, "scripts")
    out = []
    for lang, first, main, own, script, miss in rows:
        n = [capital(names_.get(lang, en[lang]), loc), en[lang]]
        if not first: n[0] += f" ({scripts.get(main, sen[main])})"; n[1] += f" ({sen[main]})"
        out.append([n[0], own, "" if n[1] == n[0] else n[1], script, miss])
    out.sort(key=lambda r: r[0])
    used = {s: capital(scripts.get(s, sen[s]), loc) for s in sorted({r[3] for r in out} - {""})}
    pathlib.Path(f"public{page['path']}languages.js").write_text(
        "// Language data: Unicode CLDR, © Unicode, Inc., Unicode License V3, https://www.unicode.org/license.txt\n"
        "// Written by tools/languages.py\n"
        f"const SCRIPTS={dump(used)};\nconst LANGS=[\n" + ",\n".join(map(dump, out)) + "];\n", encoding="utf-8")
    print(loc, len(out), "languages, not translated in CLDR:", sum(r[0] not in names_ for r in rows))
print(sum(not r[4] and not r[5] for r in rows), "complete")
for r in rows:
    if r[5]: print(en[r[0]], "|", r[5])

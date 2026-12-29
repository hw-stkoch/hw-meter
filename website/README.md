# meter.sarl

The source of the website. Plain HTML, no framework.

- `src/page.html` is the page, `src/text/` holds the texts, one file per language.
- `node build.mjs` writes the finished pages to `public/`. Do not edit any `index.html` or `languages.js` there by hand.
- `tools/languages.py` writes the data for the language search, `tools/fontdata.py` the outlines and pair distances in `public/data.js` and `public/pairs.js`.
- `tools/webfont.py` splits the web font, so that a visitor first loads only what the page shows, and compares the result with the complete font.
- `node tools/share.cjs` draws the pictures shown with shared links. It needs the font file in `public/`.
- Languages that HW Meter cannot write yet use Noto Sans for their letters. `tools/partner.py` cuts these fonts down and fits them to HW Meter in size and weight.
- A text with `"draft": true` is left out until someone has read it.
- The font files are not in `public/`, so a local copy shows a fallback font.

This folder is a copy. The live site is updated from it by hand.

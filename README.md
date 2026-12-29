# HW Meter

**Łódź, Київ, Αθήνα. One typeface.**

I'm st koch and I draw HW Meter, a free variable sans serif for Latin, Cyrillic and Greek. You can write Polish, Ukrainian and Greek without changing the font.

**[Try it and download it at meter.sarl](https://meter.sarl)**

<img src="images/hw-meter-1-weights.svg" width="49%" alt="The word international, set from thin to black"> <img src="images/hw-meter-3-scripts.svg" width="49%" alt="Rhythm, Αθήνα, Київ, Łódź, Việt Nam in HW Meter">

- 1551 characters, among them polytonic Greek and the phonetic alphabet, enough letters for more than 460 languages
- Three variable axes: weight 100–900, optical size from 8, slant up to 10°
- 3,844 letter pairs, each one measured
- Bulgarian, Serbian and Macedonian letterforms, tabular figures, fractions, slashed zero
- In codes such as B0Il5O, I, l and 0 change to clear forms by themselves

## I need your help

"For all times, for all peoples" is the motto of the Metre Convention. I'd like HW Meter to become that kind of typeface: a measure that belongs to everyone. I can't get there alone.

| I'm looking for | What you'd do |
| --- | --- |
| **Readers for the website** | Read one page in your language and tell me what sounds wrong. Most urgent: Amharic, Bulgarian, Finnish, Greek, Hungarian, Turkish and Vietnamese. These seven wait for a reader before they go online. |
| **Eyes on the letters** | Do the Bulgarian forms look right to you? The Serbian and Macedonian б? The hooks in Hausa? Ҙ and Ҫ in Bashkir and Chuvash, which have a straight descender instead of a cedilla? New in 0.5: Ɩ Ɨ Ʉ Ʊ Ǝ Ɠ Ʌ Ʒ for languages like Mossi, Maasai and Kabiyè, Ӕ in Ossetic, Ӈ and Ӄ in Chukchi, Ҝ and Ҹ in Azerbaijani, the Dutch Ĳ. New in 0.6: polytonic Greek, the phonetic alphabet, and letters for Kanuri, Serer, Skolt Sami, Abkhaz and Nivkh. |
| **Translators** | Serbian, Macedonian, Icelandic, Kazakh, Swahili, Hausa, Yoruba and others. The letters are there, the texts are not. |
| **Type designers** | Armenian, Georgian, Hebrew, Arabic, Devanagari. I'd like to draw these with people who read them every day. |
| **Testers** | Set something real with it and show me where it breaks. Version 0.8 has new letter shapes and new spacing, and nobody has read longer texts in it yet. |

You don't need to know Git. [Open an issue](../../issues/new/choose) or write to line(at)meter.sarl. Everything else is in [CONTRIBUTING.md](CONTRIBUTING.md).

## What is in here

| Folder | Content |
| --- | --- |
| [`fonts/`](fonts) | Version 0.8: the variable font, 18 static fonts and a WOFF2 file for websites |
| [`website/`](website) | The source of meter.sarl, with all texts in [`website/src/text/`](website/src/text) |
| [`docs/`](docs) | The study: how the spacing works, drawn with version 0.8 |
| [`ROADMAP.md`](ROADMAP.md) | What comes next |

**Status, December 2026:** version 0.8. The Bulgarian, Serbian and Macedonian forms, the hooks of the Hausa letters, the straight descender of Ҙ and Ҫ and the characters new since 0.5 have not been checked by readers yet. The new shapes, the small optical sizes, the obliques and the automatic code forms have been measured and looked at, but not tested by readers. Texts set in 0.5 will run differently.

## Use it on a website

```css
@font-face {
  font-family: "HW Meter";
  src: url("HWMeter-Variable.woff2") format("woff2");
  font-weight: 100 900;
}
```

The file holds all characters and has 1.2 MB. [`website/tools/webfont.py`](website/tools/webfont.py) shows how meter.sarl splits it, so that a visitor first loads less than a third.

## Licence

The font is free for private and commercial work under the [SIL Open Font License 1.1](OFL.txt). The language data in `website/public` comes from Unicode CLDR, under the [Unicode License V3](https://www.unicode.org/license.txt).

Drawn by st koch, [hello---world.com](https://hello---world.com)

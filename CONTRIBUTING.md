# Helping with HW Meter

Thank you for being here. Write in English or German, or in your own language if that is easier. Short notes are welcome.

## Read a page in your language

The translations were made with Claude, an AI model. No native speaker has read them yet, so you will find things to improve.

| Status | Languages |
| --- | --- |
| Online, not yet read by a native speaker | [French](https://meter.sarl/fr/), [Spanish](https://meter.sarl/es/), [Portuguese (Brazil)](https://meter.sarl/pt/), [Italian](https://meter.sarl/it/), [Dutch](https://meter.sarl/nl/), [Polish](https://meter.sarl/pl/), [Czech](https://meter.sarl/cs/), [Ukrainian](https://meter.sarl/uk/), [Swedish](https://meter.sarl/sv/), [Danish](https://meter.sarl/da/), [Norwegian](https://meter.sarl/no/), [Romanian](https://meter.sarl/ro/), [Slovak](https://meter.sarl/sk/), [Croatian](https://meter.sarl/hr/), [Indonesian](https://meter.sarl/id/), [Russian](https://meter.sarl/ru/), [Arabic](https://meter.sarl/ar/), [Hebrew](https://meter.sarl/he/), [Hindi](https://meter.sarl/hi/), [Chinese (Simplified)](https://meter.sarl/zh/), [Japanese](https://meter.sarl/ja/), [Korean](https://meter.sarl/ko/) |
| Waiting for a reader before going online | [Amharic](website/src/text/am.json), [Bulgarian](website/src/text/bg.json), [Finnish](website/src/text/fi.json), [Greek](website/src/text/el.json), [Hungarian](website/src/text/hu.json), [Turkish](website/src/text/tr.json), [Vietnamese](website/src/text/vi.json) |

Each language is one file in [`website/src/text/`](website/src/text). Open an issue with the sentence and your better version, or edit the file and open a pull request.

What matters:

- **Tone:** one person talking to another, simple and warm. I say "I" and use the informal "you" where your language has one.
- **Typographic terms:** weight, optical size and slant should be the words a designer in your country uses.
- **Gender:** the texts don't say which gender I or the reader have. Please keep it that way.
- Keep `<br>`, `<span id="key"></span>`, `<span id="range">…</span>`, `#` and the spaces at the start of a line as they are.

## Add a language

Copy `website/src/text/en.json`, name it after your language code and translate it. Set `lang`, `name` and `path`. Check first at [meter.sarl](https://meter.sarl/#languages) that HW Meter has all letters of your language.

Some pages use letters HW Meter does not have yet. They are set in Noto Sans, matched in size and weight, and say so.

## Look at the letters

I'm especially unsure about these:

- the Bulgarian forms, for example in Жълтата дюля
- the Serbian and Macedonian б
- the hooks of the Hausa letters Ɓ Ɗ Ƙ Ƴ
- Ҙ and Ҫ in Bashkir and Chuvash, with a straight descender instead of a cedilla
- the letters new in 0.5: Ɩ Ɨ Ʉ Ʊ Ǝ Ɠ Ʌ Ʒ for West and Central African languages, Ӕ for Ossetic, Ӈ and Ӄ for Chukchi, Ҝ and Ҹ for Azerbaijani in Cyrillic
- the letters new in 0.6: polytonic Greek, the phonetic alphabet, and letters for Kanuri, Serer, Skolt Sami, Abkhaz and Nivkh
- the shapes new in 0.8: a with a foot, the straight tails of g and j, and the forms for very small text

Tell me which character, which language and what is wrong. A screenshot or a photo of a good example helps the most. Please don't trace other typefaces.

## Change the drawing

The design files are not in this repository yet, so please don't send edited font files. Describe or sketch the change in an issue instead.

I look at every suggestion, and copy what I take over to the live website myself.

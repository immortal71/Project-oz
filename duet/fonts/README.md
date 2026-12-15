# Font pairing

Three ranked display + body + mono font trios for the room site, all free (SIL OFL 1.1, Google Fonts). Top pick: Archivo Expanded + Geist + Geist Mono.

![preview](preview.png)

## Files

| File | What it is |
|---|---|
| `fonts.md` | The three options, ranked, with licences, import lines and sizes/weights for H1, H2, body, label and mono |
| `specimen.html` | Open in a browser (needs internet for Google Fonts). Each option set as headings, body text, numbers, code and a sample info box |
| `preview.png` | 1600 x 1560 flat picture of the three options, rendered from the real font files |
| `make_preview.py` | Script that draws `preview.png` with Pillow: `python make_preview.py <folder of .ttf files> preview.png` |
| `LICENSE.txt` | Font names, authors, URLs and licence |

No 3D assets in this folder, so no triangle counts.

## Findings

- The site's `web/src/style.css` names Literata and Barlow Semi Condensed, but nothing loads them, so most visitors see Georgia and Arial Narrow. Any option here needs its import line added to `web/index.html`.
- No font files are committed. The specimen and the import lines load them from Google Fonts.

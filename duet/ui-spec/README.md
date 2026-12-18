# Info box (duet/ui-spec)

The glass card that opens when a visitor clicks an object in the room, as a
spec and a working, reusable module. Plain HTML, CSS and an ES module: no
build step, no dependencies, no 3D assets (so no triangle counts).

Open `infobox.html` in a browser (ES modules need a local server on some
browsers: `npx serve duet/ui-spec` or `python3 -m http.server`).

![desktop](preview-desktop.png)

| File | Size | What it is |
|---|---|---|
| `ui-spec.md` | | The spec: anatomy, palette tokens, fonts, motion timings, behaviour, API, how to drop it into the site |
| `infobox.css` | ~8 KB | All styling. Palette, fonts and timings are custom properties at the top |
| `infobox.js` | ~7 KB | `createInfoBox()` with `open()`, `close()`, events, Esc, focus handling |
| `infobox.html` | ~6 KB | Demo: four points (laptop, chessboard, telescope, bike) with text from `CONTENT.md` |
| `preview-desktop.png` | 1440 x 900 | Card on the right |
| `preview-desktop-left.png` | 1440 x 900 | Card on the left after a swap |
| `preview-mobile.png` | 780 x 1688 | Phone bottom sheet (390 x 844 at 2x) |
| `LICENSE.txt` | | Authorship and licence |

## Notes

- Fonts are the `duet/fonts` pick (Archivo Expanded, Geist, Geist Mono), set
  in the three `--ib-font-*` lines at the top of `infobox.css`. The site must
  load them from Google Fonts; the import line is in `ui-spec.md`.
- The palette hex values are a first pass (sage, oat, warm oak, stone, navy);
  change them in one place in `infobox.css`.
- The chess card quotes `CONTENT.md` (Levitsky v Marshall 1912). The
  `duet/chess` branch proposes a different game; update the text if that is merged.
- The demo background is a CSS gradient standing in for the room canvas.

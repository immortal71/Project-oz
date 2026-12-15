# Fonts used

All three are from Google Fonts and released under the SIL Open Font License 1.1.
The OFL lets you use the fonts to make images like these, including on a public
website, with no credit needed in the image. The font files themselves are not
included in this folder; `generate_notes.py` loads them from a folder you pass in.

| Font | Used for | Designer | Licence | Source |
|---|---|---|---|---|
| Caveat (variable, wght 400 to 700) | (a) blue ballpoint study notes, small labels on (d) | Impallari Type | SIL OFL 1.1 | https://github.com/google/fonts/tree/main/ofl/caveat |
| Kalam Light, Regular, Bold | (b) pencil plan body text, (c) marker on the sticky notes (Bold) | Indian Type Foundry | SIL OFL 1.1 | https://github.com/google/fonts/tree/main/ofl/kalam |
| Shadows Into Light | (b) title and goal, (d) room labels | Kimberly Geswein | SIL OFL 1.1 | https://github.com/google/fonts/tree/main/ofl/shadowsintolight |

Licence text: https://openfontlicense.org/open-font-license-official-text/
(each font's own `OFL.txt` is in the Google Fonts folders linked above).

To get the files for re-rendering:

```
mkdir -p fonts/caveat fonts/kalam fonts/shadowsintolight
base=https://raw.githubusercontent.com/google/fonts/main/ofl
curl -L -o "fonts/caveat/Caveat[wght].ttf" "$base/caveat/Caveat%5Bwght%5D.ttf"
for w in Light Regular Bold; do curl -L -o fonts/kalam/Kalam-$w.ttf $base/kalam/Kalam-$w.ttf; done
curl -L -o fonts/shadowsintolight/ShadowsIntoLight.ttf $base/shadowsintolight/ShadowsIntoLight.ttf
```

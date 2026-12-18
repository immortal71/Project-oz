# Font pairing for the room site

Three display + body + mono trios, all free under the SIL Open Font License 1.1 and served by Google Fonts. Ranked for a premium game-UI feel that still reads well over the dark room.

Open `specimen.html` to see each trio set as headings, body text, numbers, code and a sample info box. `preview.png` is the same thing as a flat picture.

## What the site uses today

`web/src/style.css` names `Literata` (body, `--serif`) and `Barlow Semi Condensed` (labels, `--cond`), but nothing in `web/` loads them. There is no `<link>` to Google Fonts and no `@font-face`, so visitors who don't have them installed see Georgia and Arial Narrow. Whichever option is picked, the import line below has to go into `web/index.html` (or the fonts get self-hosted, see the end).

## Ranking

| Rank | Display | Body | Mono | Feel |
|---|---|---|---|---|
| 1 | Archivo, width 118 to 125 (Expanded) | Geist | Geist Mono | Wide HUD, like Forza and Death Stranding menus. Most "premium game" of the three |
| 2 | Saira Condensed | Hanken Grotesk | Martian Mono | Tall condensed caps, like a racing or sports broadcast HUD. Loudest |
| 3 | Barlow Condensed | Literata | IBM Plex Mono | Night film. Keeps the site's current serif voice, smallest change |

**Pick: option 1.** The expanded Archivo caps give the info boxes the clean, wide HUD look the brief asks for without the sci-fi cliché of fonts like Orbitron or Rajdhani. Geist is calm and very legible at small sizes over a busy 3D scene, and Geist Mono shares its proportions, so labels and stats sit well next to body text. Numbers in all three are lining and tabular, so counters like 3/8 don't jitter.

Option 3 is the safe choice if the site should keep its literary, 2 AM tone and only gain a mono.

---

## Option 1: Archivo Expanded + Geist + Geist Mono

**Licences.** Archivo: SIL OFL 1.1, Omnibus-Type, https://fonts.google.com/specimen/Archivo. Geist and Geist Mono: SIL OFL 1.1, Vercel, https://fonts.google.com/specimen/Geist and https://fonts.google.com/specimen/Geist+Mono.

**Import** (put in `<head>` of `web/index.html`):

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,500..900&family=Geist:wght@300..700&family=Geist+Mono:wght@400..600&display=swap" rel="stylesheet">
```

**CSS variables:**

```css
:root {
  --display: 'Archivo', 'Arial', sans-serif;
  --body: 'Geist', system-ui, sans-serif;
  --mono: 'Geist Mono', ui-monospace, monospace;
}
```

| Role | Family | Size | Weight | Other |
|---|---|---|---|---|
| H1 | Archivo | `clamp(2.25rem, 4.6vw, 3.75rem)` | 800 | `font-stretch: 118%`, line-height 1, letter-spacing -0.015em |
| H2 | Archivo | `clamp(1.35rem, 2.2vw, 1.75rem)` | 700 | `font-stretch: 118%`, line-height 1.15 |
| Info box title | Archivo | same as H2 | 700 | `font-stretch: 125%`, uppercase, letter-spacing 0.01em |
| Body | Geist | 1rem (16px) | 400 | line-height 1.6, max 62ch |
| Label | Geist Mono | 0.75rem (12px) | 500 | uppercase, letter-spacing 0.14em |
| Mono / code / stats | Geist Mono | 0.875rem (14px) | 400 (500 for stats) | line-height 1.6, `font-variant-numeric: tabular-nums` |
| Big numbers | Archivo | 1.6rem | 700 | `font-stretch: 112%` |

---

## Option 2: Saira Condensed + Hanken Grotesk + Martian Mono

**Licences.** Saira Condensed: SIL OFL 1.1, Omnibus-Type, https://fonts.google.com/specimen/Saira+Condensed. Hanken Grotesk: SIL OFL 1.1, Hanken Design Co., https://fonts.google.com/specimen/Hanken+Grotesk. Martian Mono: SIL OFL 1.1, Evil Martians, https://fonts.google.com/specimen/Martian+Mono.

**Import:**

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@500;600;700;800&family=Hanken+Grotesk:wght@300..700&family=Martian+Mono:wdth,wght@75..100,300..600&display=swap" rel="stylesheet">
```

```css
:root {
  --display: 'Saira Condensed', 'Arial Narrow', sans-serif;
  --body: 'Hanken Grotesk', system-ui, sans-serif;
  --mono: 'Martian Mono', ui-monospace, monospace;
}
```

| Role | Family | Size | Weight | Other |
|---|---|---|---|---|
| H1 | Saira Condensed | `clamp(2.6rem, 5.4vw, 4.5rem)` | 800 | uppercase, line-height 0.95 |
| H2 / info box title | Saira Condensed | `clamp(1.5rem, 2.4vw, 2rem)` | 700 | uppercase, letter-spacing 0.02em |
| Body | Hanken Grotesk | 1.0625rem (17px) | 400 | line-height 1.6 |
| Label | Martian Mono | 0.7rem (11.2px) | 500 | `font-stretch: 87.5%`, uppercase, letter-spacing 0.1em |
| Mono / code | Martian Mono | 0.8125rem (13px) | 400 | `font-stretch: 87.5%`, line-height 1.7 |
| Big numbers | Saira Condensed | 2rem | 700 | line-height 1 |

Martian Mono is wide, so it is set at 87.5% width here. Keep code blocks short.

---

## Option 3: Barlow Condensed + Literata + IBM Plex Mono

**Licences.** Barlow Condensed: SIL OFL 1.1, Jeremy Tribby, https://fonts.google.com/specimen/Barlow+Condensed. Literata: SIL OFL 1.1, TypeTogether for Google, https://fonts.google.com/specimen/Literata. IBM Plex Mono: SIL OFL 1.1, IBM, https://fonts.google.com/specimen/IBM+Plex+Mono.

**Import:**

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Literata:ital,opsz,wght@0,7..72,300..700;1,7..72,300..500&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
```

```css
:root {
  --display: 'Barlow Condensed', 'Arial Narrow', sans-serif;
  --body: 'Literata', Georgia, serif;
  --mono: 'IBM Plex Mono', ui-monospace, monospace;
}
```

| Role | Family | Size | Weight | Other |
|---|---|---|---|---|
| H1 | Barlow Condensed | `clamp(2.5rem, 5vw, 4.25rem)` | 600 | line-height 1 |
| H2 | Barlow Condensed | `clamp(1.45rem, 2.3vw, 1.9rem)` | 600 | line-height 1.1 |
| Info box title | Barlow Condensed | same as H2 | 600 | uppercase, letter-spacing 0.04em |
| Body | Literata | 1rem (16px) | 400 | line-height 1.65, `font-optical-sizing: auto`; italic for taglines |
| Label | IBM Plex Mono | 0.75rem (12px) | 500 | uppercase, letter-spacing 0.12em |
| Mono / code | IBM Plex Mono | 0.875rem (14px) | 400 | line-height 1.6 |
| Big numbers | Barlow Condensed | 2rem | 600 | line-height 1 |

This option swaps today's Barlow Semi Condensed for Barlow Condensed (same designer, a step narrower). To keep Semi Condensed instead, change the family name in the import and in `--display`.

---

## Notes for whoever wires it in

- `display=swap` shows the fallback font first, then swaps. If the swap is visible during the loader, the loader already covers it: nothing is on screen but the progress bar.
- To avoid the Google request entirely, self-host: download the woff2 files the import CSS points to, put them in `web/public/fonts/`, and copy the `@font-face` blocks into `style.css` with local URLs. OFL allows this. Keep the licence text (in `LICENSE.txt`) next to the files.
- Only the weights listed above are requested. Adding more weights adds download size.

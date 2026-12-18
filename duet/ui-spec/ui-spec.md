# Info box spec

The card that opens when a visitor clicks an object in the room. It should
read like a premium game menu (quiet glass, a thin frame, numbers set in mono)
and never like a web modal. One card is reused for every object.

Files: `infobox.css` (all styling), `infobox.js` (the module), `infobox.html`
(working demo with four objects).

## Anatomy

```
 ┌                                     ┐
   ◆ PROJECT 01                     ✕      kicker (mono, sage) + close button
   OpenOncology                            title (display font)
   Open-source precision oncology...       tag line (body, stone), one or two lines
   ─────────────────────────────────       hairline
   Hit@3, 215-case holdout     0.975       2 or 3 stats: label left, value right (mono)
   MRR                         0.946
   Preprint          Research Square
   [ OPEN PROJECT → ]   Close [Esc]        one CTA + Esc hint (hint hidden on phones)
 └                                     ┘
```

| Part | Rule |
|---|---|
| Kicker | Optional. Section name or "Project 01". Max about 20 characters, upper case via CSS. |
| Title | Required. 1 to 3 words. |
| Tag line | One sentence, max about 90 characters. Text comes from `CONTENT.md` only. |
| Stats | 2 or 3 (the module drops any after the third). Values short: a number, a year, one or two words. |
| CTA | One. A link (`href`) opens in a new tab if it is external; without `href` it is a button and fires `onCta`. Label is a verb: "Open project", "Play the move", "Open star view". |
| Close | Cross in the top right (44 px hit area), Esc, or clicking the same object again. |

## Look

| Token | Value | Use |
|---|---|---|
| `--ib-navy` | `#16202f` | CTA text, base of the glass |
| `--ib-glass` | `rgba(18, 26, 39, 0.66)` + `backdrop-filter: blur(16px) saturate(1.25)` | panel |
| `--ib-glass-solid` | `rgba(18, 26, 39, 0.94)` | panel where backdrop-filter is not supported |
| `--ib-oat` | `#e9e0cd` | title, values, CTA fill |
| `--ib-stone` | `#a7a297` | tag line, labels, close icon |
| `--ib-sage` | `#9db08f` | kicker and its diamond (also the "visited" dot in the demo) |
| `--ib-oak` | `#b5814f` | corner brackets, focus ring, active hotspot |
| `--ib-line` | `rgba(233, 224, 205, 0.16)` | 1 px border and hairline |

These hex values are a first pass at the room palette. If the room's own
materials settle on other values, change them in the `.ib { }` block only.

Frame: 1 px border, 6 px radius, soft drop shadow, plus four 14 px oak corner
brackets inset 5 px. Brackets give the HUD feel without a heavy sci-fi frame.

Size: 23 rem wide (368 px) on desktop, vertically centred, 3.5 rem from the
screen edge. On screens up to 640 px wide it becomes a bottom sheet, 0.75 rem
from the edges, above the iOS home bar (`env(safe-area-inset-bottom)`), max 70%
of the screen high and scrollable inside.

## Fonts

From the `duet/fonts` pick (option 1, all SIL OFL 1.1 via Google Fonts):
Archivo Expanded for the title and CTA, Geist for body text, Geist Mono for
the kicker, stat values and the Esc hint. They sit in three lines at the top
of `infobox.css`, so a later change is one edit:

```css
--ib-font-display: 'Archivo', 'Arial', sans-serif;
--ib-font-body: 'Geist', system-ui, ..., sans-serif;
--ib-font-mono: 'Geist Mono', ui-monospace, ..., monospace;
```

The page has to load them. Put this in the `<head>` of `web/index.html` (the
demo page has it too):

```html
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,500..900&family=Geist:wght@300..700&family=Geist+Mono:wght@400..600&display=swap" rel="stylesheet">
```

Sizes: kicker 0.7 rem, 0.14 em tracking, upper case; title clamp(1.35 rem,
2.2vw, 1.75 rem), weight 700, width 125%, upper case; tag line 0.95 rem / 1.5;
stat label 0.86 rem; stat value 0.875 rem, weight 500, tabular numbers; CTA
0.8 rem, weight 700, width 118%, 0.08 em tracking. Without the web fonts the
box falls back to Arial, the system sans and the system mono.

## Motion (CSS only)

| | Duration | Easing | What moves |
|---|---|---|---|
| Enter | 240 ms | `cubic-bezier(0.16, 1, 0.3, 1)` | fade in, slide 12 px from the screen edge, `clip-path` wipe from that edge |
| Brackets | 240 ms, 60 ms delay | same | slide 4 px into the corners |
| Content | 180 ms, staggered 0 to 110 ms | same | each line fades up 4 px |
| Exit | 160 ms | `cubic-bezier(0.4, 0, 1, 1)` | reverse of enter, no stagger |
| Swap | exit, then enter | | clicking another object while open |

Everything finishes inside 300 ms (longest: content line 5 at 110 + 180 = 290 ms).
Only `opacity`, `transform` and `clip-path` animate, so the canvas keeps its frame rate.

Phones: the sheet slides up 16 px and wipes from the bottom.

`prefers-reduced-motion: reduce`: a 120 ms fade only. No slide, wipe, bracket
move or stagger. The demo also stops the hotspot pulse.

## Behaviour

- One box per page. `open()` on another object swaps the card; on the same
  object it does nothing (the demo closes it instead, so a second click toggles).
- Focus moves to the panel on open so Esc and Tab work straight away. On
  close, focus goes back to whatever opened it (the hotspot or canvas).
- It is a non-modal dialog (`role="dialog"`, `aria-modal="false"`, labelled by
  the title, described by the tag line). The room stays usable behind it.
- Desktop side: put the card on the side away from the object. The demo does
  this from the click point; the site should do it from the camera stop
  (`side` in the stop list in `web/src/main.js`, which the current panel already uses).
- The camera move should frame the object in the other half of the screen so
  the card never covers it. On phones frame it in the top 30%.

## Module API

```js
import { createInfoBox } from './infobox.js';

const box = createInfoBox({
  root: document.body,                       // optional
  onCta: (item, event) => {},                // optional
  onClose: (item, reason) => {},             // reason: 'esc' | 'button' | 'api'
  closeOnEsc: true,                          // optional
});

box.open({
  id: 'laptop',
  kicker: 'Project 01',
  title: 'OpenOncology',
  tagline: 'Open-source precision oncology: ...',
  stats: [{ label: 'MRR', value: '0.946' }],
  cta: { label: 'Open project', href: 'https://oncopurpose.com' },
}, { side: 'right', focus: true });

box.close();
box.isOpen;        // boolean
box.current;       // the open item or null
box.el;            // the <section>, for events
box.destroy();
```

Events on `box.el`: `infobox:open` (detail: item), `infobox:close`
(detail: { item, reason }), `infobox:cta` (detail: item). The progress task
(`duet/progress`) can listen for `infobox:open` to mark an object visited.

All text is set with `textContent`, so content can't inject HTML.

## Dropping it into the site

1. Copy `infobox.css` and `infobox.js` into `web/src/` (or import them from here).
2. `import './infobox.css'` and `createInfoBox()` once in `main.js`.
3. In the click handler, call `box.open(items[key], { side: stop.side })`.
4. The existing `#panel` can stay for scroll stops or be replaced by this box.
   If both are kept, open only one at a time.
5. Item text: build `items` from `CONTENT.md` (the `duet/sections` task maps
   each object to its section and outline).

## Tested

Headless Chromium 131 at 1440 x 900 and 390 x 844 (2x), with and without
reduced motion: open, swap left/right, Esc closes and returns focus to the
hotspot, no console errors. Not tested on real Safari or Firefox; Firefox
before 103 gets the solid panel because it lacks `backdrop-filter`.

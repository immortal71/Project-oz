# duet/progress

The "explored 3/8" layer for the room: counter, unlock chime, check badges on visited objects, and a contact card when everything is found. Design notes and API are in [progress.md](progress.md).

## Files

| File | Size | What it is |
|---|---|---|
| `progress.js` | ~10 KB | Plain ES module, no dependencies. State, localStorage, events, sound, plus optional DOM helpers `mountCounter` and `createMarkers`. |
| `progress.md` | | Design (what the visitor sees), accessibility rules, API, how to hook into `web/viewer/viewer.js` |
| `demo.html` | | Working demo: eight tiles stand in for room objects. Open through a local server (`npx serve duet/progress` or `python -m http.server`), since ES modules do not load from `file://`. |
| `sounds/unlock-chime.mp3` | 4.4 KB | 0.29 s, mono, 96 kbps. Played on each new object. |
| `sounds/finale-chime.mp3` | 9.4 KB | 0.71 s, mono, 96 kbps. Played when the last object is found. |
| `LICENSE.txt` | | Author and licence per file |

No 3D assets here, so no triangle counts or preview render. MP3 plays in every current browser, including Safari on iPhone.

## Quick start

```js
import { createProgress, mountCounter } from '/duet/progress/progress.js';
const progress = createProgress();
mountCounter(progress);
progress.on('complete', () => showContactCard());
progress.restore();
// when an object's info box opens:
progress.visit('laptop');
```

## Checked
- Logic run in Node with an in-memory storage: first visit, repeat visit, unknown id, completion, restore of saved state (fires `complete` with `restored: true` and no sound), mute saved, broken JSON ignored, blocked storage still works, reset.
- Sound needs a user gesture first and is skipped on restore.
- `prefers-reduced-motion` disables the pulse, badge fade and card slide.

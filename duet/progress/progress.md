# Progress / score feel

A quiet sense of "there is more to find", not a game show. One counter, one soft chime, a small check over what you have already opened, and a contact card when you have seen everything.

## What the visitor sees

| Moment | What happens | Motion | Sound |
|---|---|---|---|
| First load | Pill in the top right: `EXPLORED 0/8` with eight faint dots. On phones it sits bottom centre. | none | none |
| Opens an object for the first time | Count goes up, next dot fills sage, that dot pulses once (350 ms). A small check badge appears over the object and stays. | dot pulse, badge fades in (400 ms) | unlock chime, 0.29 s, volume 0.35 |
| Opens an object again | Nothing changes. A `revisit` event fires if the page wants it. | none | none |
| Finds the 8th object | Counter reads `EXPLORED 8/8`, finale chime, then about 450 ms later the contact card slides up from the bottom. | card slides 24 px and fades (350 ms) | finale chime, 0.71 s glass ring |
| Comes back another day | Saved progress loads. Dots and checks are already there; if they had found all 8, the card is available at once. | none | none |

Rules that keep it from feeling childish:
- No confetti, no points, no "Great job!". The number and the dots are the whole score.
- Monospace caps, small size (12 px), glass pill in navy with oat text and a sage fill. Same family as the info boxes.
- The check badge is 18 px, 85 % opacity, and only over objects already opened.
- Sound is short and soft, and there is a "Sound" toggle in the pill. The choice is saved.

## Accessibility and browser rules
- No sound before the visitor's first click, tap or key press, and none on restore. The module listens for the first gesture itself (and uses `navigator.userActivation` where the browser has it).
- `prefers-reduced-motion: reduce` turns off the dot pulse, badge fade and card slide (the card simply appears).
- The pill is `role="status"` with `aria-live="polite"`, so screen readers hear "Explored 3/8".
- Storage that is blocked or full (Safari private mode, for example) does not break anything; progress just lasts for the visit.
- Progress follows other open tabs of the site through the `storage` event.

## Which 8 objects
Default list in `progress.js`, taken from `CONTENT.md`:
`laptop, jar, whiteboard, telescope, chess, cube, bookshelf, window`.
Task 13 (`duet/sections/sections.md`) decides the final object-to-section map; pass its ids to `createProgress({ ids })` and the counter, dots and total follow. The fruit fly is the easter egg and stays out of the count.

## API

```js
import { createProgress, mountCounter, createMarkers } from './progress.js';

const progress = createProgress({
  ids: ['laptop', 'jar', 'whiteboard', 'telescope', 'chess', 'cube', 'bookshelf', 'window'],
  storageKey: 'oz.progress',   // localStorage key
  volume: 0.35,
});

progress.visit(id);        // true if it was new
progress.has(id);          // boolean
progress.count, progress.total, progress.complete, progress.visited
progress.label();          // "Explored 3/8"
progress.muted = true;     // saved
progress.reset();
progress.restore();        // call once after adding listeners: replays saved state, no sound
const off = progress.on('visit', (detail) => {});   // returns an unsubscribe function
```

Events (`CustomEvent`, payload in `detail`):

| Event | When | detail |
|---|---|---|
| `visit` | first time an id is opened | `{ id, count, total, first: true }` |
| `revisit` | an id opened again | `{ id, count, total, first: false }` |
| `change` | the set changed, or `restore()` | `{ visited, count, total, complete }` |
| `complete` | last id found, or `restore()` when already complete | `{ visited, total, restored }` |
| `reset` | `reset()` | `{}` |
| `mute` | sound toggled | `{ muted }` |

Saved shape: `{"v":1,"visited":["laptop","jar"],"muted":false,"completedAt":null}`. Unknown ids and bad JSON are ignored.

## Hooking it into the room viewer

In `web/viewer/viewer.js` the double-click handler already finds the object's key. One line marks it:

```js
// after: const key = Object.keys(roots).find((k) => roots[k] === top);
if (key && key !== 'room') progress.visit(key);
```

Ids must match the viewer's `roots` keys (the jar and window will need their own keys once they are clickable). For the check badges, project the top of each object's bounding box every frame:

```js
const marks = createMarkers(progress, overlayDiv);   // overlayDiv: absolute, inset 0, pointer-events none
const v = new THREE.Vector3(), box = new THREE.Box3();
const tops = {};  // compute once after load: box.setFromObject(roots[id]); tops[id] = new THREE.Vector3(c.x, box.max.y + 0.04, c.z)
function updateMarks() {
  const pos = {};
  for (const id of progress.ids) {
    if (!tops[id]) continue;
    v.copy(tops[id]).project(camera);
    pos[id] = { x: (v.x + 1) / 2 * innerWidth, y: (1 - v.y) / 2 * innerHeight, visible: v.z < 1 };
  }
  marks.update(pos);
}
// call updateMarks() inside renderer.setAnimationLoop
```

The finale card itself belongs to the site (task 11's info box style fits). `demo.html` shows one with the facts from `CONTENT.md` (name, line, GitHub, site).

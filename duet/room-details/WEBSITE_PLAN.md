# Website plan: intro fly-through and inspect mode

A short plan for turning the room viewer into the portfolio site. The room itself is unchanged: same layout, lighting, story camera and models.

## 1. Intro fly-through

The first visit opens on a slow camera path through the room. It ends on the default story view, where the page becomes interactive.

- **Path:** a `CatmullRomCurve3` for the camera position plus a second curve for the look-at target, both sampled with eased time. It lasts 14 to 18 seconds.
- **Stops (shot names from the review renders):**
  1. Wide establishing view (02)
  2. Whiteboard (07)
  3. Wall shelf and clock, tilting down to the desk (05)
  4. Sticky notes and window (06)
  5. Desk, left side (03)
  6. Character, side view (08)
  7. Default story view (01)
- **Captions:** one short line per stop, fading in at the hold point, e.g. "Learning machine learning, one whiteboard at a time".
- **Skip:** a Skip button from the first frame; Esc, a click or a scroll also skips. Skip goes straight to the default view.
- **Reduced motion:** when `prefers-reduced-motion: reduce` matches, there is no fly-through; the page opens on the default view with a 400 ms fade.
- **Repeat visits:** `localStorage` remembers that the intro played, and a small "Replay intro" link in the corner brings it back.
- **Loading:** the intro starts only after the room is ready (the existing ready event). Until then a plain progress bar shows.

## 2. Inspect mode

Each object can introduce itself.

- **Hover:** a thin outline (OutlinePass, or a back-face hull on mobile) and a small label with the object's name.
- **Click:** the camera flies to that object's saved view using the viewer's existing `flyTo`, and a side card opens with a title, two or three lines of text and optional links.
- **Back:** Esc, the card's close button or a click on empty space returns to the previous view.
- **Keyboard:** Tab moves through the hotspots in a fixed order, and Enter opens one. The card is a real dialog, so screen readers read it.
- **Mobile:** tap once to show the label, tap again to open the card. The card is a bottom sheet.

### Hotspots

Content lives in `data/hotspots.json` (id, mesh name, camera view, title, text, links), so text can change without touching code.

| Object | What it introduces |
|---|---|
| Whiteboard | What I am learning in statistics and machine learning now |
| Monitor | The main project I am building (screenshots or a short loop on the screen) |
| Laptop | Code and GitHub |
| Wall shelf | Books that shaped how I learn |
| Bookcase | Reading list |
| Telescope | Interests outside school |
| Window | Where I am from and where I want to go |
| Calendar | Timeline and upcoming milestones |
| Notebook | Notes and writing |
| Lanyard | Programs and courses taken |
| Phone | Contact |
| Clock | "Now" section: what I am working on this week |

The text in this repo stays generic. Personal details go into the JSON at publish time.

## 3. Performance plan

Current build: about 30 MB of base64 models, plus a 7.5 MB unused copy of the old figure.

1. Remove the unused `person.glb.txt` from the build.
2. Serve models as binary `.glb` (not base64 text), which saves about 25%.
3. Recompress with `gltf-transform`: meshopt geometry, WebP or KTX2 textures at 1K for small props. The target is 12 to 15 MB in total.
4. Staged loading: shell and walls first, then desk and character, then shelves and small props. This needs a change in `main.js`.
5. Bake the wall lightmap fix offline instead of patching it at load.
6. Downsize the environment HDR to 1K.
7. Mobile: ambient occlusion is already off at 720 px or narrower. Also cap pixel ratio at 1.5 and shadows at 1024.

The goal is first interaction under 3 seconds on a mid-range phone over 4G.

## 4. Hosting and publishing

- The site is static (Vite build), so any static host works.
- **3dCMS** is an option for the final stage: it can host the scene and give it a public page. Nothing gets published to a public address without the owner's go-ahead.
- The Three.js viewer and 3D CAD converter tools were not available while this plan was written. Nothing here depends on them.

## 5. Order of work

1. Performance steps 1 to 3 (no visual change).
2. Hotspot data and inspect mode.
3. Intro fly-through and captions.
4. Staged loading.
5. Final review on desktop and phone, then publish when approved.

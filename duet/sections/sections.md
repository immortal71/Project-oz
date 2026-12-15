# Object-to-section map

Which room object opens which portfolio section, what the visitor sees on hover,
where the camera goes, what the info box says and how the object reveals itself.

Every fact in the info box outlines comes from `CONTENT.md` (and its copy in
`web/src/content.js`). Nothing here adds new facts. Every object listed exists in
the current build: it is either a node in `room.glb`, a model loaded by
`web/viewer/viewer.js` / `web/src/main.js`, or a part of the training gear that
`fitWardrobe()` in `web/src/room.js` puts inside the wardrobe.

## Conventions

- Positions are Blender world coordinates (+Z up, metres), the same frame as
  `objects/room/layout.json` and the `STOPS` array in `web/src/main.js`.
  In three.js use the existing helper `B(x, y, z) = new Vector3(x, z, -y)`.
- **Camera** = where the camera ends up (`cam`), the point it looks at
  (`target`), the straight-line distance between them, the field of view and the
  fly time. Where `main.js` already has a scroll stop for the object, the values
  are copied from it so the click and the scroll land on the same shot.
  Values for new stops (gloves, medal, envelope, sticky notes, window) were
  worked out from the model positions in `room.js` and `layout.json`; check
  them once in the viewer (`window.__v.flyTo(B(...target), B(...cam))`).
- **Fly** uses the viewer's existing cubic in-out ease (`ease()` in
  `viewer.js`). Durations are 1.2 to 1.6 s. With `prefers-reduced-motion`, cut
  straight to the shot and skip the reveal animation.
- **Hover hint** is at most 6 words, shown in the existing tag (`showTag`).
- **Info box** follows the shape in the game-UI spec (task 11): title, tag line,
  2 or 3 bullets, one call to action. Bullets are outlines of `CONTENT.md`
  text, not new copy.

## The 8 core sections (these count toward "explored x/8")

| # | Section | Object | Hover hint |
|---|---|---|---|
| 1 | Projects | Laptop screen | Open the main project |
| 2 | Research | Research notebook (jar spot) | What the notebook found |
| 3 | Problem solving | Chessboard | Play the winning move |
| 4 | Learning | Whiteboard | Maths in progress |
| 5 | Reading | Bookshelf | 2,000 books and counting |
| 6 | Discipline / About | Boxing gloves (wardrobe) | Open the training wardrobe |
| 7 | Achievements | Medal (wardrobe back panel) | The medal on the hook |
| 8 | Contact | Sealed envelope (desk) | Open the letter |

## Secondary objects (do not count toward the 8, still clickable)

| Object | Opens | Hover hint |
|---|---|---|
| Laptop lid stickers | Open source contributions | Stickers from open source |
| Telescope | Astronomy, star view | Click to look up |
| Window | The future (city view) | Click to open it |
| Stairs | The past (earlier startups) | Walk down the past |
| Rubik's cube | Cubing (scroll scrambles it) | Scramble it |
| Road bike | Triathlon (inside Discipline) | Swim, bike, run |
| Sticky notes | Blog (see open questions) | Notes, more soon |
| Fruit fly | FlyBrain easter egg | Catch it |

---

## 1. Projects: laptop screen

- **Object:** `laptop` (`laptop.glb`, layout pos -0.80, 1.24, 0.75). Hit the screen mesh, not the lid back (the lid back is the stickers stop).
- **Hover:** "Open the main project"
- **Camera:** target (-0.70, 1.36, 0.86), cam (-0.70, 0.92, 1.10), distance 0.50 m, fov 42, 1.4 s. Same as the `screen` scroll stop.
- **Info box:**
  - Title: OpenOncology
  - Tag line: Open-source precision oncology platform: sequencing data in, ranked targeted therapies out.
  - Bullets: pipeline (FastQC, BWA-MEM2, GATK; AlphaMissense, AlphaFold, DiffDock; ranking from OncoKB, OpenTargets, COSMIC, trial phase) / drug-discovery escalation for unmatched cases / Hit@3 0.975, MRR 0.946 on a 215-case holdout.
  - CTA: "Read the preprint" (doi.org/10.21203/rs.3.rs-9707913/v1); second link oncopurpose.com.
- **Reveal:** screen emissive ramps from 0.4 to 1.0 over 400 ms while the screen glow light (`screenGlow` / `glow`) rises with it; the box slides in from the right (`side: 'right'`).

## 2. Research: research notebook at the jar spot

- **Object:** `notebook` (`research_notebook.glb`, placed at -0.50, 1.465, 0.75 by `room.js`). The specimen jar model exists in `objects/desk_props/specimen_jar.glb` but neither page loads it today; if it comes back, bind it to this same section.
- **Hover:** "What the notebook found"
- **Camera:** target (-0.50, 1.47, 0.755), cam (-0.50, 1.17, 1.13), distance 0.48 m, fov 34, 1.4 s. Same as the `jar` scroll stop.
- **Info box:**
  - Title: Bioelectricity research
  - Tag line: Can gene expression reveal the bioelectric state of cancer tissue?
  - Bullets: membrane-potential proxy from ion-channel transcripts (kidney positive control z = +8.3) / tested against measured voltage in 1,328 Patch-seq neurons / finding: ion-channel transcriptomes classify cell types, they are not biophysical predictors of resting potential.
  - Footer line: "Inspired by the bioelectricity work of Michael Levin." (CONTENT.md marks this wording as still to confirm.)
  - CTA: none yet (no public link in CONTENT.md).
- **Reveal:** the open page lifts 2 to 3 degrees and settles (300 ms), a warm rim light brushes across the page. If the jar is restored: the planarian turns slowly once.

## 3. Problem solving: chessboard

- **Object:** `chess` (`chess.glb`, layout pos -1.30, 1.21, 0.75, rot 8). Already a click target in `main.js` (`clickTargets.chess`).
- **Hover:** "Play the winning move"
- **Camera:** target (-1.30, 1.21, 0.77), cam (-1.00, 0.82, 1.20), distance 0.65 m, fov 42, 1.3 s. Same as the `chess` scroll stop.
- **Info box:**
  - Title: Chess
  - Tag line: chess.com peak around 2200.
  - Bullets: founded his school's chess club / the position is Levitsky vs Marshall, Breslau 1912 / the move is 23...Qg3!!, after which spectators are said to have showered the board with gold coins.
  - CTA: "Play the move" (runs the existing `chessU` tween; a second click takes it back).
- **Reveal:** the existing queen move tween (1.1 s, power2.inOut), then a short gold glint across the board (bloom on a thin emissive sweep, 500 ms). No coin particles: keep it quiet.

## 4. Learning: whiteboard

- **Object:** `whiteboard` (`whiteboard.glb`, layout pos -1.80, 0.30, 0.90, rot 90, faces +X).
- **Hover:** "Maths in progress"
- **Camera:** target (-1.80, 0.30, 1.35), cam (0.40, 0.28, 1.42), distance 2.20 m, fov 44, 1.6 s, via (-0.40, 0.45, 1.55). Same as the `whiteboard` scroll stop.
- **Info box:**
  - Title: Mathematics and data science
  - Tag line: MIT MicroMasters in Statistics and Data Science (in progress).
  - Bullets: open-problem attempt: the Erdős–Straus conjecture (4/n = 1/x + 1/y + 1/z) / open-problem attempt: the Ramsey number R(3,10), known to be 40 or 41.
  - CTA: none.
- **Reveal:** the marker writing on the board draws itself in (a clip mask or alpha ramp moving left to right, 800 ms) once the camera arrives.

## 5. Reading: bookshelf

- **Object:** `bookshelf` (`bookshelf.glb`, placed at 1.45, 1.60, 0 by `room.js`), plus the wall-shelf book rows `booksA` / `booksB` as extra hit targets.
- **Hover:** "2,000 books and counting"
- **Camera:** target (1.45, 1.50, 0.92), cam (1.25, 0.15, 1.20), distance 1.39 m, fov 55, 1.4 s. Same as the `bookshelf` scroll stop.
- **Info box:**
  - Title: Reading and writing
  - Tag line: 2,000+ books: philosophy, medicine, pharmacology.
  - Bullets: two blank-spined notebooks on the shelf are two books he has written, unpublished.
  - CTA: none.
- **Reveal:** the two blank-spined notebooks slide out 3 cm from the row (400 ms, ease out) and slide back when the box closes.

## 6. Discipline / About: boxing gloves in the wardrobe

- **Object:** `wardrobe` (`wardrobe.glb`, placed at RIGHT_WALL - 0.275, 0.64, 0, rot -90) with the gloves and hand wraps that `fitWardrobe()` puts on the right column's middle shelf (`obj_dresser_glove_L/R`, `obj_dresser_handwrap_1/2`). Hitting either door or the gloves opens this section.
- **Hover:** "Open the training wardrobe"
- **Camera:** target (2.175, 0.395, 0.80) (the glove shelf), cam (1.15, 0.40, 1.15), distance 1.08 m, fov 50, 1.5 s. The scroll stop `wardrobe` frames the whole wardrobe from further back (2.03 m, fov 56); this click shot is closer, on the gloves.
- **Info box:**
  - Title: Boxing and running
  - Tag line: Boxing. Running. Training for a triathlon.
  - Bullets: 5K under 25 minutes / 10K in 48 to 50 minutes / in training: swim, bike, run.
  - CTA: "See the bike" (flies to the bike, secondary object).
- **Reveal:** the existing `openWardrobe(u)` drives both doors to 1.9 rad and the inside lamp to 0.9 over 900 ms; the gloves get a slight 1.03 scale pulse once the doors are open.

## 7. Achievements: medal on the wardrobe back panel

- **Object:** `obj_dresser_medal`, `obj_dresser_medal_relief`, `obj_dresser_ribbon_0/1`, hung by `fitWardrobe()` on the left column's back panel, above the race bib. Only reachable once the wardrobe is open, so it is the second click inside it.
- **Hover:** "The medal on the hook"
- **Camera:** target (2.43, 0.88, 1.42), cam (1.35, 0.72, 1.50), distance 1.09 m, fov 44, 1.2 s (a short move from the gloves shot).
- **Info box:** a roll-up of results that already appear elsewhere in CONTENT.md.
  - Title: Achievements
  - Tag line: Results so far.
  - Bullets: national finalist, NASO national astronomy competition, 2025 / Stanford Code in Place 2026: built Meteor Dodge (Pygame) / OpenOncology preprint on Research Square.
  - CTA: "Look through the telescope" (flies to the telescope, secondary object).
- **Reveal:** the medal swings on its ribbon (damped rotation about the hook, 3 degrees, settles in 1.2 s) so the relief catches the wardrobe lamp.

## 8. Contact: sealed envelope on the desk

- **Object:** `envelope` (`objects/desk_props/envelope.glb`, layout pos -0.45, 1.30, 0.75). `viewer.js` loads it; `main.js` does not yet (AGENTS.md lists adding it as open work). The flap is `obj_envelope_flap`, pivoting on the fold at local y = +0.081 about its local X.
- **Hover:** "Open the letter"
- **Camera:** target (-0.45, 1.30, 0.77), cam (-0.38, 0.95, 1.12), distance 0.50 m, fov 38, 1.3 s.
- **Info box:**
  - Title: Contact
  - Tag line: Aashish Kharel. Kathmandu.
  - Bullets: GitHub: github.com/immortal71 / oncopurpose.com.
  - CTA: "Open GitHub" (github.com/immortal71).
- **Reveal:** the wax seal (`obj_envelope_seal`) lifts with the flap; the flap rotates to -150 degrees about its local X (600 ms, ease out), then the info box rises out of the envelope like a card.
- **Why not the window:** the brief's example put Contact on the window, but CONTENT.md gives the window to the future city view, and the site already opens that view from the window. A sealed letter reads as "write to me", so Contact moves here.

---

## Secondary objects in detail

### Laptop lid stickers: open source
- Camera: target (-0.82, 1.22, 0.86), cam (-0.66, 1.58, 0.84), 0.39 m, fov 46, 1.4 s (the `lid` stop). Hover: "Stickers from open source".
- Box: title "Open source"; bullets: OWASP Cornucopia (i18n routing, layout fixes) / PyMC, MultiQC, cBioPortal. Each sticker keeps its own hover tag from `STICKERS`.
- Reveal: the existing sticker scale pulse (1.06, 300 ms).

### Telescope: astronomy
- Camera: target (0.30, 1.60, 1.30), cam (0.30, -0.35, 1.35), 1.95 m, fov 50, then the existing push-in into the star view. Hover: "Click to look up" (already in `main.js`).
- Box: "National finalist, NASO national astronomy competition, 2025." The star view shows sotorasib docking into KRAS G12C, the OpenOncology demo case.

### Window: the future
- Camera: target (0.30, 1.60, 1.50), cam (0.30, 0.25, 1.45), 1.35 m, fov 48, then the existing sash open (1.1 s) and push into the city view. Hover: "Click to open it" (already in `main.js`).
- Box (inside the city view, per building): glass-dome biolab, neuron-to-circuit tower, hexagon lattice tower, coral tower, two wrapped towers ("Not revealing these yet. Come back later."), the delivery drones. Text from `DISTRICT` in `content.js`.

### Stairs: the past
- Camera: target (0.55, -2.10, -0.35), cam (2.70, -2.50, 0.35), 2.30 m, fov 50, 1.6 s, via (2.60, -4.60, 2.00). Hover: "Walk down the past".
- Box: one line per step from `STEPS`: startup #1 (grade 11, stalled waiting on central bank approval) / startup #2 (AI for B2B stores, funded, shut down as too early) / Stanford Code in Place 2026, Meteor Dodge / "More soon".
- Note: `viewer.js` hides `step_prop_arcade`; the arcade cabinet on step 3 is gone in the viewer, so the step-3 label carries that item alone.

### Rubik's cube
- Camera: target (-1.02, 1.42, 0.79), cam (-0.86, 1.14, 0.93), 0.35 m, fov 36, 1.2 s. Hover: "Scramble it". Box: "Cubing, 3x3." Reveal: one face turn (300 ms) using `desk_props__scramble.json`.

### Road bike
- Camera: target (2.20, -0.74, 0.60), cam (0.55, -0.40, 1.20), 1.79 m, fov 52, 1.4 s. Hover: "Swim, bike, run". Box: "Triathlon. In training: swim, bike, run." Reveal: front wheel spins a quarter turn.

### Sticky notes: blog
- Object: `notes` (`sticky_notes.glb`, -0.62, 1.02, 0.75, rot -12).
- Camera: target (-0.62, 1.02, 0.75), cam (-0.55, 0.78, 1.05), 0.39 m, fov 40, 1.2 s. Hover: "Notes, more soon".
- Box: CONTENT.md has no blog posts, so for now this shows "More soon" with the GitHub link, the same as the `soon` stop. Reveal: the top note lifts at one corner and drops back (400 ms).

### Fruit fly: easter egg
- No camera move. Hover: "Catch it". Box: "FlyBrain: an open-world game where a fly is driven by its real connectome (in progress)."

---

## Open questions for the owner

1. **Blog:** there is no blog content in CONTENT.md. Keep the sticky notes as "More soon", or drop the blog section until there are posts?
2. **Contact:** the envelope carries GitHub and oncopurpose.com only, because those are the only contact links in CONTENT.md. Add an email address here only if you want one on the site.
3. **Michael Levin wording:** CONTENT.md still asks to confirm it; the box uses "Inspired by" until then.
4. **Jar or notebook:** the scroll stop is called `jar` but the open research notebook now sits there and the jar model is not loaded. This map binds Research to the notebook.
5. **Achievements box:** it repeats NASO, Code in Place and the preprint. If that feels like a repeat of other boxes, the medal can open Discipline instead and the count drops to 7.

## Machine-readable copy

`sections.json` in this folder has the same mapping (keys, mesh names, hover text,
camera values, reveal names) for whoever wires the clicks in `main.js`.

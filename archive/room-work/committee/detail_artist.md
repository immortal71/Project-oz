# Prop & Detail Artist verdict (v19)

**Score: 7/10 for small detailing.** Most of the props are right. The mug, phone and spiral notebook, the marker tray (4 markers, eraser, tray lip), the calendar layout (Dec 2026 starts on a Tuesday and ends on Thursday 31, weekends are red, the 16th is circled), and the clock hands (the hour hand sits correctly for about 4:47) all hold up. What remains is textures that are too low resolution to read, one rule break on the books, and a few clean-up items.

## Ranked fixes

**1. Bookshelf: duplicate and illegible titles.** In v19_story (shelf, x780-1040, y45-180), "We Are Electric" appears twice: once as a spine and once as the face-out cover. The lower half of the face-out cover is plain black. The red spine and the two cream/white spines (x785, x820-835) are blurred colour with no readable title.
**Fix:** Swap the face-out book for a different real cover, such as *Hands-On Machine Learning* (Géron) or *An Introduction to Statistical Learning*. Give every spine real title art at least 512 px tall, with titles at least 40% of spine width so they read at 1440 px.
**Owner:** ROOM. **Effort:** S. **BLOCKER** (rule: every book has a real titled cover).

**2. Window sticky notes cannot be read.** In v19_story (x1285-1390, y295-400), the notes look like textures of about 64 px. The note edges are stair-stepped and the writing is grey smudge even at 4x zoom.
**Fix:** Use a 512x512 canvas per note and 2-3 short lines with cap height at least 12% of the note. Use a dark ink (#1a1a1a). Set texture anisotropy to 16 with mipmaps on. Rotate each note ±2-4° and lift the bottom 15% slightly for curl.
**Owner:** ROOM. **Effort:** S. **BLOCKER** (rudra named sticky notes).

**3. Calendar text and paper.** In v19_whiteboard_calendar (x965-1115), "2026" and the weekday header are at about 15% contrast and are effectively invisible. The notes under dates (11, 15, 18, 25, 29) are blue specks. The crumple normal map makes the paper look like crinkled plastic.
**Fix:** Print the year at 70% ink and the weekday row at 60% grey. Either draw the notes at 2x size with readable words ("exam", "push v3") or remove them. Halve the normal strength (about 0.3).
**Owner:** ROOM. **Effort:** S. Not a blocker, but cheap.

**4. Desk paper floats past the edge.** In v19_story (x1035-1150, y640-685), the loose sheet under the notebook sticks out about 4 cm past the desk edge. It stays perfectly flat and casts no shadow on the leg.
**Fix:** Move the sheet so it sits at least 2 cm inside the edge, or give it a 5-10° droop past the edge.
**Owner:** ROOM. **Effort:** S. **BLOCKER** (a floating object in the hero shot).

**5. Whiteboard handwriting is too clean.** In v19_board_texture, every line is the same font. Baselines are perfectly horizontal, the same letters look identical, stroke weight never varies, and the ghost erasures all have the same opacity.
**Fix:**
- Rotate each line ±0.5-1.5°.
- Jitter each glyph by 1-2 px, vary its scale ±5% and its opacity 85-100%.
- Add dry-marker fade to the last 1-2 letters of 3-4 lines.
- Draw the MicroMasters box as 4 strokes that overshoot at the corners.
- Vary ghost erasure opacity between 4% and 12%, with one wipe-swirl smear.

Content fixes:
- The boxed result should read **β̂** (with a hat).
- The ridge/lasso sketch is missing the point of the diagram: there are no loss contours. Add 2-3 red ellipses from the upper right that touch the diamond at its β2 vertex.

**Owner:** ROOM. **Effort:** M. Not a blocker.

**6. The whiteboard has no gloss.** In v19_whiteboard_calendar and v19_story, the board reads as matte paper. A real melamine board shows a soft window highlight.
**Fix:** Set roughness to 0.18-0.25 and specular around 0.5, so a faint highlight streak (about 10% brightness) shows from the window side. Keep it off the heading. This does not change the lighting rig.
**Owner:** ROOM. **Effort:** S. Not a blocker.

**7. Screens and cables.** In v19_story, the code on the monitor and laptop is soft mush at the story-shot distance, which undercuts the "4K screen" claim. There is no cable from the laptop to the monitor and no charger.
**Fix:**
- Screen textures: anisotropy 16, no negative mip bias, emissive intensity about 1.2.
- Screen material: roughness about 0.1, so a faint glossy reflection shows.
- Cables: add a USB-C cable from the laptop's left side to the monitor stand, and a charger lead that drops behind the desk leg alongside the existing cable.

**Owner:** ROOM. **Effort:** S-M. Not a blocker.

**8. Small clean-ups.**
- **Clock (v19_clock):** the dial is bare and matte, and the "KATHMANDU" brand text is hidden under the hands. Add a glass disc (roughness 0.05, about 12% reflection) and move the brand text between 12 and the centre.
- **Pen (v19_story, x840-865, y655-672):** a black pen lies under the forearm and looks like it passes through the wrist. Move it 6 cm left. This is ROOM's job, but check it against the CHARACTER thread's final arm pose.
- **Brass hook by the shelf (v19_story, x750-770, y40-60):** a dark shadow blob sits *above* the hook, offset in the wrong direction. Remove the decal or move it below the hook.

**Owner:** ROOM, with a CHARACTER check on the pen. **Effort:** S. Not a blocker.

**Note:** committee/inbox/character/ is empty, so I did not review Joe's props or clothing detail.

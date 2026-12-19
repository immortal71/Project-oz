# Devil's Advocate verdict (2026-12-16)

**Score: 6.5/10 for "finished" readiness.** The room clears the bar. The person in it does not, and he sits in the centre of the hero shot. The Joe inbox (committee/inbox/character/) is **empty**, so nothing shows the replacement working yet.

## 1. What a first-time visitor sees in 5 seconds that nobody has fixed

1. **He reads as a game NPC, not a person.** In v19_story.png (centre, x 600-960) the hair is one dark helmet-shaped surface with no hairline breakup, the skin is a single flat tan, the neck is a thick tube going into the collar, and the arms are stiff. Everything around him is close to AAA, and that contrast is the first thing anyone notices.
2. **He isn't sitting in the approved chair.** In back.png the backrest centre is at x≈550 and his spine is at x≈760. His torso floats about 20-25 cm in front of the backrest, and he perches on the right half of the seat. In v19_story the hoodie-draped backrest sits beside his left hip instead of behind his back. In v18_room the chair looks empty next to him. Someone who has never seen the project sees a man next to a chair.
3. **The clothes don't match the plan.** v19 shows a navy polo. The brief says Joe wears an oat tee. If Joe ships half-finished, the viewer and the brief will disagree.

## 2. Over-polish to refuse (risk > reward)

- **Do not move, rotate or re-drape the chair or hoodie to fit the character.** Fit the character's pelvis to the chair, not the other way round.
- **Do not touch the lighting** to "warm up" the grey cast, even though the story shot reads slightly dim. It's approved, and any change also re-tunes how the skin looks.
- **Do not move the telescope**, even though it blocks side.png. That's an orbit angle, not the story shot.
- **No more desk clutter, and no readable sticky notes.** The desk is balanced. More objects mean more noise behind the head silhouette, which is where the eye already goes.
- **Do not animate the screens or add idle or breathing animation now.** That risks frame rate and the uncanny valley for very little gain.
- **Do not reframe the story camera** just because "…ularisation" is cropped at the left edge. The crop reads as deliberate, and the composition is approved.
- **Do not spend effort on facial detail.** The default camera is behind him. The hair, the neck/collar and contact with the seat and hands are 90% of what gets seen.

## 3. Ranked fixes (max 8)

| # | What's wrong (image/location) | Exact fix | Owner | Effort | Blocker |
|---|---|---|---|---|---|
| 1 | Helmet hair, plastic skin, tube neck (v19_story, back_t3 head) | Swap in Joe only if he passes the minimum bar below. Otherwise keep v19 and don't ship a regression | CHARACTER | L | **YES** |
| 2 | Not seated in the chair (back.png backrest x≈550 vs spine x≈760; v19_story) | Move the character's root so the pelvis is centred on the seat (lateral offset ≤3 cm), the spine is ≤8 cm in front of the backrest, and the thighs touch the cushion with no gap or clipping into the hoodie | CHARACTER | S | **YES** |
| 3 | Navy polo vs the specified oat tee | Ship Joe's oat tee, or update the brief. The viewer and the brief must agree | CHARACTER | S | YES |
| 4 | Bias/variance plot is mathematically wrong (v19_board_texture, top right): the red test-error curve drops **below** blue bias² at high λ and below green variance at low λ | Redraw red as bias² + variance + noise so it sits above both curves everywhere, with its minimum at the dashed line. An ML reviewer will catch this | ROOM | S | No (strongly recommended) |
| 5 | Duplicate *We Are Electric* on the wall shelf: spine plus face-out cover side by side (v19_story, x 840-910) | Replace one copy with a different real-cover title, e.g. *Deep Learning* (Goodfellow) or *The Hundred-Page ML Book* | ROOM | S | No |
| 6 | Hand contact (v19_story): right hand hovers over the mouse, left fingers float over the laptop keys | Fingertips within 1 cm of the keys, palm on the mouse | CHARACTER | S | No |
| 7 | Joe hair cards against the bright window and monitor | Check for alpha halos and sorting errors in the story shot and one orbit shot. Use alpha-to-coverage or hashed alpha | CHARACTER | M | Yes if visible |
| 8 | Performance regression from Joe | Load ≤ v19 + 15 MB, fps within 10% of v19 on a mid laptop | CHARACTER | M | Yes |

## 4. The single biggest risk to calling this "finished"

**Joe lands late and breaks approved things**: he clips the hoodie, glows or goes dull under the lighting tuned for the old figure, has haloed hair cards, or slows the live viewer. Then someone "fixes" it by touching the chair or the lights.

**Minimum bar before Joe goes live.** Judge it in the v19_story camera at 1440×900 plus one side orbit:
(a) the hair silhouette breaks up at the hairline and crown, with no helmet edge and no halo; (b) the collar sits on the neck with no visible seam, and the neck is narrower than the head; (c) pelvis, seat and backrest meet the numbers in fix #2, with zero clipping into the hoodie; (d) he reads as about 20: no heavy stubble, no receding hairline, slim build; (e) skin under the existing lights shows some subsurface or roughness variation, not one flat tan; (f) performance and load as in fix #8.

**If Joe misses any of (a)-(c), keep the v19 figure, apply fix #2 to it, and don't ship Joe.** Swapping is not progress if it breaks approved work.

# Room work claims

One line per claim. Read this before editing, re-read before each push.
Leave an item another session has claimed, and add a line instead of editing someone else's.

| When (UTC) | Who | Items | State |
|---|---|---|---|
| 2026-12-16 08:20 | room-details (main project) | Committee room fixes R1-R11: whiteboard plot, box text and gloss; books and face-out cover; sticky notes; loose paper; calendar; clock; desk props; screen textures; pinned papers, bookend, chess felt, coffee, mobile AO | done, live as viewer version 1797412829-b75f (v21) |
| 2026-12-16 08:20 | room-details (main project) | Website plan: intro fly-through and inspect mode (docs only) | done: duet/room-details/WEBSITE_PLAN.md |
| 2026-12-16 08:20 | character thread (assets project) | Joe character, gate C1-C8, front/side/back renders | not claimed here; left with that thread |
| 2026-12-16 12:25 | room-details (main project) | v22 polish: shelf books (Man's Search for Meaning, Surrounded by Idiots, The Book of Five Rings), whiteboard light, headphones moved to the monitor's left corner, sticky notes fixed off the window glass | done, live as viewer version 1797423732-5cd6 (v22) |
| 2026-12-16 12:25 | room-details (main project) | Free character shortlist for the owner's pick (no repo change) | waiting on the owner's pick; figure files not touched |
| 2026-12-18 07:25 | room-details (main project) | v23: calendar page redesigned, ID card and lanyard removed, headphones resting on the monitor corner, pen cup moved clear of the chessboard, captured chess pieces placed on the desk, USB-C cable rerouted, steel bottle added; full live viewer snapshot in duet/room-details/viewer | done in repo; not yet published to the live viewer |
| 2026-12-18 07:25 | room-details (main project) | Posed Rocketbox character (seated, typing) on branch duet/character | waiting on the owner's pick; not merged and not live |
| 2026-12-18 09:25 | character thread (3d project) | v24: character swapped to Rocketbox Male_Adult_20 in a relaxed pose (left hand on the keys, right hand on the mouse, 09:50 fix), steel bottle removed from the desk, chair pulled 14 cm closer; whiteboard in black marker only (to-do list and a handwritten "this week" progress list), tray markers black; Pillars of Creation print above the bed; viewer snapshot now has the rounded laptop, lighter backpack and the Cosmic Cliffs image; branch duet/character-v24 | merged into portfolio-3d on the owner's yes; not yet on the live viewer |
| 2026-12-18 10:15 | character thread (3d project) | v24 fix: the viewer now loads the character from models/avatar_v24.glb.txt (renamed so no cached copy of the old file can load); unused old character file models/person.glb.txt deleted; Pillars print swapped for the 2014 Hubble image without the black stepped corner | merged into portfolio-3d; live viewer still has the older T-shirt character |

Notes
- The live viewer build is edited in place (built JS, GLB and texture swaps), because the build source lives only in the paused project's container.
- Do not republish the live viewer from an older build without merging these changes first.
- 2026-12-16: v21 is the current live viewer. Any further live-viewer work should start from v21 (files in duet/room-details/live-patch and models), not from v19 or v20.
- The character (Joe) belongs to the assets project's character and room threads. v21 does not change the figure.
- 2026-12-16 v22: built on the assets project's live viewer version 1797423528-7236 (quote print, wall seams, desk cables). v22 changes only assets/tweaks.js and the two wall-shelf book models. desk.js shifts the headphones 4 cm; tweaks.js now marks them as placed so the two scripts agree.
- 2026-12-19 v24 polish: eight small scripts in duet/room-details/viewer/assets/polish_*.js, loaded after props.js. They add hair strands on the figure, tip the chair seat forward 9 degrees (the body is not moved), remove the second monitor with its arm, notes and cables (headphones now on the desk), add fleece detail on his hoodie, warm the face skin, add a soft fill and rim on the figure only, relax the top of the comforter, and reframe the prints (quote print frameless and taped, space prints in a black metal frame with a bevelled mat and glass). Each can be switched off with a URL param (see the file headers). Safe point before this pass: branch duet/baseline-v24-before-polish.
- 2026-12-19 v24b: figure re-posed from duet/character-v24/build/cfg.json with the hips 5 cm lower (spine, shoulders and arm targets unchanged) so he sits back on a level seat; polish_chair.js now leaves the seat level and slides the chair 1 cm toward the desk. Hair adds about 4,200 strand cards (assets/polish_hair/hair_cards.bin.txt, base64, built by duet/character-v24/tools/hair_cards.py from the head's surface) over the shells. Face adds an under-eye lift and clearer eye whites. The quote print is a flat sheet with square corners and tape strips set in from the corners.

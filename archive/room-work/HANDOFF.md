# Handoff: unfinished items for the 3D room (written 2026-12-15 ~21:00 UTC)

Live viewer: hosted viewer artifact CbBUrP2y6GccRWMNhDbiJL (v9). Build dir (cloud only, may vanish): /home/agent/work/w_pub3. Source of truth for code changes so far: the patches/files in /mnt/project-files/room-work/ (STATUS.md has the log).

## Done and live
figure6 (Indian Teenager, CC BY, natural pose), 4K screens (assets/screens), Kathmandu window photo (assets/window_view, CC BY: add credit line to CREDITS.md), Kasparov chess, handwritten notes, Sony-style headphones, telescope polish, old-poster ghosts inpainted, paintings removed.

## Not done
1. Back wall colour, backdrop, wall seam/notch fix, grade: assets/color/colorgrade.js + colorgrade.patch exist but were never tested or merged (agent died at usage limit).
2. Real downloaded motivational poster: nothing downloaded yet. Method that works: rudra's Chrome via the Chrome extension tools, open own tab, navigate to the image URL, fetch blob and click an <a download>, wait 6 s before closing, one download per tab; then stage from C:\Users\aashi\Downloads with the exact file path only. Wave2.js addPrints() (unused) hangs a framed print.
3. Character from behind (hair shell looks helmet-like, flat polo): figure7 agent died, assets/figure7 empty.
4. Duet merges (bed 20.5 MB needs compressing, laptop backpack replaces duffel `w2_duffel`, lighting refs): Duet owns these per coordinator.
5. Main scroll site (web/src/main.js) has none of this room work; only the viewer does.
6. Credits: CREDITS.md needs Pixel_Monster (figure), Saddam Hussain Ansari (window photo), NGEXO (headphones), thethieme (bed), Met Open Access items if reused.
7. Licence flags: figure face may be from a real person's photo; Sony wordmark on headphones.

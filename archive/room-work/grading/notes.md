# Grading expert notes
Changes (web/viewer/viewer.js only; tunable by URL: ex, con, sat, sk, ss, vig, cool, tint):
- exposure 1.15 -> 0.8 (AgX kept)
- bake white-balance tint 1.2,1,0.84 -> 1.1,1,0.95 (walls were R/B 1.04 vs target 0.95)
- grade pass: saturation 1.08 -> 0.84 with highlight rolloff; linear contrast 1.2 about 0.45; highlight shoulder (knee 0.3) so lit walls stop clipping to paper-white; shadow cooling 0.12 -> 0.3; vignette 0.62 -> 0.55
Numeric (mean abs RGB delta vs render3.png over 9 regions): fix1 19.2 -> r1 9.8 -> r2 9.1. Walls now within ~5/255 and neutral (were +28..33). Global mean 146/140/128 -> 134/130/122 (target 126/127/121). Lum std 40.9 -> 42.0 (target 42.0).
Remaining: green wall (+27) and bed (+16) still brighter than Blender (albedo/bake level, not grade); wardrobe and sunlit floor still more orange/saturated than target (R/B 2.25 vs 1.70, 1.43 vs 1.27); floor_shade region +27 (may include geometry differences). Target has a darker, more bluish floor/shadow separation.
Unverified: only one camera view and swiftshader render; real GPU/mobile not tested; hue-selective grading (wood vs walls) not done.
Region boxes are in the stat script logic (1440x900): floor_lit 900-1000,700-800; walls 175-230,420-520 etc.

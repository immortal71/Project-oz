# Chess set: notes

## Position
- Game: Stefan Levitsky vs Frank Marshall, Breslau 1912, the "gold coins" game. Board shows the position after 23.Rc5, Black to play.
- FEN `5rk1/pp4pp/4p3/2R3Q1/3n4/2q4r/P1P2PPP/5RK1 b - - 1 23`. Next move 23...Qg3!! (c3 -> g3, `piece_c3_bQ`, no capture). Full PGN, SAN list, next move, after-FEN in `position.json`.
- How it is verified (build.py stops with an assert if any check fails): the game is replayed with python-chess move by move (parse_san raises on any illegal move); asserts Black to move on move 23, White's last move e5c5 (23.Rc5), the next move parses to c3g3 and g3 is attacked by exactly the f2 pawn, h2 pawn and g5 queen. Then all 64 squares of the scene are compared against the replayed board (object name and the square its origin lands on), plus base contact z, footprint inside the square.
- Captured pieces are derived from the replay and cross-checked per type against starting material minus board material: White took bB, bB, bN, bP x3 (6, beside White on the +X side); Black took wB, wB, wN, wN, wP x3 (7, beside Black on the -X side). One pawn on each side lies on its side at its physical resting tilt. 19 pieces on the board.

## Pieces in wood
- Staunton shapes from the Khronos ABeautifulGame geometry (one mesh per piece type, black uses the white shape), decimated, king 9.1 cm incl. 1.2 mm green baize felt disc (merged into each piece mesh as a second material, origin still at the bottom centre of the felt).
- Wood is procedural (object-space wave grain running up the turned axis, mineral drift, source AO softened into the grooves, satin roughness 0.30-0.44, rougher in grooves) baked in Cycles to a new non-overlapping UV set: per type one shared roughness + normal map (source turned detail + faint grain bump), and two basecolours (boxwood, ebony). 24 piece JPGs at 1024 px in `textures/piece_*`.
- Materials: `M_chess_<type>_boxwood|ebony` (12, shared by every piece of that type and colour), `M_chess_felt_baize` (shared, sheen).

## Budget
- GLB 3.9 MB (was 19 MB): 29 JPEG images (24 piece + 5 board, exported as JPEG q85 instead of PNG), 13 meshes, 15 materials.
- Triangles: 42,582 rendered (19 pieces + 13 captured + board), 18,312 unique.

## Self-critique
Pass 1 (first wood render): 1. ebony read as grey pewter, 2. boxwood read cream-white rather than honey, 3. felt invisible from most angles except a thin green rim. Fix: ebony albedo down to ~0.026 linear, boxwood more saturated honey (0.58/0.36/0.14); felt kept subtle on purpose (real felt is inset), visible as a green rim and fully on the tipped pawns.
Pass 2: textures confirm the targets (ebony sRGB mean ~37/29/23, boxwood ~176/141/91), but the shared preview rig still overexposes everything (board and floor too), so ebony renders mid-brown with a grey satin veil. Left albedo physically plausible; judge again under the room lighting.

## Still weak
- Under the preview rig the dark pieces look brown rather than near-black; they do separate from the walnut squares by value and sheen.
- Grain is procedural and fairly regular; no end-grain on the base tops, no wear.
- Decimated rings are slightly faceted close up; the baked normal map hides most of it.
- Normal bake has a few tiny speckles at UV island edges (not visible at preview distance).

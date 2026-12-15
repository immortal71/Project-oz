# Desk chess position

A real, famous mid-game position for the chessboard on the desk.

**Game:** Garry Kasparov vs Veselin Topalov, Hoogovens, Wijk aan Zee 1999, round 4 ("Kasparov's Immortal").
**Shown:** the position after 21...d4, White to play move 22. Two moves later Kasparov plays 24.Rxd4!!, the rook sacrifice that sends Topalov's king across the whole board.

Why this moment: both sides are fully developed, kings are tucked away on the queenside, and the board is still busy (28 pieces), so it reads as a game left mid-way on a desk rather than a puzzle diagram.

```
FEN  b2r3r/k3qp1p/pn3np1/Npp5/3pPQ2/P1N2PPB/1PP4P/1K1RR3 w - - 0 22

  8  b . . r . . . r      Black: Ka7, Qe7, Rd8, Rh8, Ba8, Nb6, Nf6,
  7  k . . . q p . p             pawns a6 b5 c5 d4 f7 g6 h7
  6  p n . . . n p .
  5  N p p . . . . .      White: Kb1, Qf4, Rd1, Re1, Bh3, Na5, Nc3,
  4  . . . p P Q . .             pawns a3 b2 c2 e4 f3 g3 h2
  3  P . N . . P P B
  2  . P P . . . . P
  1  . K . R R . . .
     a b c d e f g h
```

## Captured pieces (2 of each colour, beside the board)

| Piece | Taken by | When | Rest spot |
|---|---|---|---|
| black bishop | White | 9.Qxh6 | White's right, standing |
| black pawn | White | 15.Rxd4 | White's right, lying on its side |
| white bishop | Black | 8...Bxh6 | Black's right, standing |
| white pawn | Black | 14...exd4 | Black's right, lying on its side |

These are exactly the four captures in the game up to this point. The script also checks them against the starting material minus what is on the board.

## Files
- `position.json`: game name, move number (22), FEN, side to move, last move, the next move in the game (22.Nd5, c3 to d5, no capture), every piece as `{piece, colour, square, object}`, the 4 captured pieces with suggested rest spots, board geometry, moves up to this position and the full PGN.
- `make_position.py`: rebuilds `position.json`. It replays the whole game (all 44 moves) with python-chess, so any illegal or wrong move stops it, and asserts the FEN, move number, side to move, last move, next move and captured material.
- `LICENSE.txt`

## How it fits the existing chess set
`position.json` keeps the same field names as `objects/chess/position.json` (`game`, `fen`, `next_move` with `piece`, `captures`, `to_position_blender`, `after_fen`, `board`, `captured_by_white`, `captured_by_black`) and the same object naming (`piece_<square>_<w|b><KQRBNP>`, `captured_<i>_<w|b><type>`). Coordinates are in the board frame used by `objects/chess/build.py`: Blender, +Z up, metres, origin at the board centre on the table, files a to h along +X, White at -Y. `rest_blender_xy_m` are table-level spots; a piece lying on its side needs its own rest height from its mesh.

Swapping it in means pointing `objects/chess/build.py` at this game (moves up to 21...d4, next move Nd5) and rebuilding `chess.glb`; this branch does not change the set itself.

## Rebuild
```
pip install chess
python make_position.py
```
Checked with python-chess 2.0.0. Move list cross-checked against the Wikipedia article "Kasparov's Immortal".

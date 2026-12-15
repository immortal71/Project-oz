"""Build position.json for the desk chessboard.

Game: Garry Kasparov vs Veselin Topalov, Wijk aan Zee (Hoogovens) 1999, round 4.
The board shows the position after 21...d4, White to play move 22. Two pieces of
each colour have been taken so far, one bishop and one pawn each. Two moves later
Kasparov plays 24.Rxd4!!, the rook sacrifice that starts the king hunt.

The whole game is replayed with python-chess (parse_san raises on any illegal or
ambiguous move), and the script stops with an assert if anything does not match.

Run: python make_position.py   (needs: pip install chess)
"""
import json, os
import chess
import chess.pgn

HERE = os.path.dirname(os.path.abspath(__file__))

HEADERS = {"Event": "Hoogovens", "Site": "Wijk aan Zee NED", "Date": "1999.01.20", "Round": "4",
           "White": "Garry Kasparov", "Black": "Veselin Topalov", "Result": "1-0"}
GAME = ("e4 d6 d4 Nf6 Nc3 g6 Be3 Bg7 Qd2 c6 f3 b5 Nge2 Nbd7 Bh6 Bxh6 Qxh6 Bb7 a3 e5 "
        "O-O-O Qe7 Kb1 a6 Nc1 O-O-O Nb3 exd4 Rxd4 c5 Rd1 Nb6 g3 Kb8 Na5 Ba8 Bh3 d5 "
        "Qf4+ Ka7 Rhe1 d4 Nd5 Nbxd5 exd5 Qd6 Rxd4 cxd4 Re7+ Kb6 Qxd4+ Kxa5 b4+ Ka4 "
        "Qc3 Qxd5 Ra7 Bb7 Rxb7 Qc4 Qxf6 Kxa3 Qxa6+ Kxb4 c3+ Kxc3 Qa1+ Kd2 Qb2+ Kd1 "
        "Bf1 Rd2 Rd7 Rxd7 Bxc4 bxc4 Qxh8 Rd3 Qa8 c3 Qa4+ Ke1 f4 f5 Kc1 Rd2 Qa7").split()
SHOWN_PLIES = 42          # after 21...d4
NAME = {"K": "king", "Q": "queen", "R": "rook", "B": "bishop", "N": "knight", "P": "pawn"}

# Board geometry, same frame as objects/chess/build.py (Blender, +Z up, metres,
# origin at the board centre on the table, files a..h along +X, White at -Y).
BOARD, FRAME, TOPZ = 0.40, 0.016, 0.018
SQ = (BOARD - 2 * FRAME) / 8


def sq_xyz(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return [round(-BOARD / 2 + FRAME + (f + 0.5) * SQ, 4), round(-BOARD / 2 + FRAME + (r + 0.5) * SQ, 4), TOPZ]


def colour(c):
    return "white" if c else "black"


# ---------- replay the full game ----------
b = chess.Board()
captured = []     # (taken_by, piece, square, ply)
san_list = []
for ply, s in enumerate(GAME, 1):
    mv = b.parse_san(s)
    if ply <= SHOWN_PLIES and b.is_capture(mv):
        p = b.piece_at(mv.to_square)
        captured.append({"by": colour(b.turn), "piece": NAME[p.symbol().upper()], "colour": colour(p.color),
                         "square": chess.square_name(mv.to_square),
                         "on_move": f"{b.fullmove_number}{'.' if b.turn else '...'}{s}"})
    san_list.append(b.san(mv))
    b.push(mv)
    if ply == SHOWN_PLIES:
        shown = b.copy()
assert b.is_game_over() is False and len(GAME) == 87, "full game is 44.Qa7, 87 plies"

pos = shown
FEN = pos.fen()
assert FEN == "b2r3r/k3qp1p/pn3np1/Npp5/3pPQ2/P1N2PPB/1PP4P/1K1RR3 w - - 0 22"
assert pos.turn == chess.WHITE and pos.fullmove_number == 22
assert pos.peek().uci() == "d5d4"

# exactly one bishop and one pawn of each colour are off the board
assert len(captured) == 4
for c, C in (("white", chess.WHITE), ("black", chess.BLACK)):
    off = sorted(x["piece"] for x in captured if x["colour"] == c)
    assert off == ["bishop", "pawn"], off
    # cross-check: starting material minus material on the board
    for pt in chess.PIECE_TYPES:
        start = len(chess.Board().pieces(pt, C))
        now = len(pos.pieces(pt, C))
        assert start - now == sum(1 for x in captured if x["colour"] == c and x["piece"] == NAME[chess.piece_symbol(pt).upper()])

# next move in the game: 22.Nd5 (quiet knight jump, no capture)
nxt = pos.parse_san(GAME[SHOWN_PLIES])
assert nxt.uci() == "c3d5" and not pos.is_capture(nxt)
after = pos.copy(); after.push(nxt)

# ---------- pieces on the board ----------
pieces = []
for sq in sorted(pos.piece_map()):
    p = pos.piece_at(sq)
    t = p.symbol().upper()
    pieces.append({"piece": NAME[t], "colour": colour(p.color), "square": chess.square_name(sq),
                   "object": f"piece_{chess.square_name(sq)}_{'w' if p.color else 'b'}{t}"})
assert len(pieces) == 28

# Captured pieces beside the board. Each player keeps what he took on his own
# right-hand side, as in objects/chess/build.py: White's haul (black pieces) at +X
# near White (-Y), Black's haul (white pieces) at -X near Black (+Y). The pawn in
# each pair lies on its side; the bishop stands.
REST = {
    ("white", "bishop"): {"xy_m": [-0.236, 0.150], "lying_on_side": False, "rot_z_deg": 23},
    ("white", "pawn"):   {"xy_m": [-0.262, 0.098], "lying_on_side": True,  "rot_z_deg": 205},
    ("black", "bishop"): {"xy_m": [0.236, -0.150], "lying_on_side": False, "rot_z_deg": 161},
    ("black", "pawn"):   {"xy_m": [0.264, -0.094], "lying_on_side": True,  "rot_z_deg": 70},
}
caps = []
for i, x in enumerate(sorted(captured, key=lambda x: (x["by"] != "white", x["piece"]))):
    r = REST[(x["colour"], x["piece"])]
    caps.append({"piece": x["piece"], "colour": x["colour"], "taken_by": x["by"], "taken_on": x["on_move"],
                 "taken_on_square": x["square"],
                 "object": f"captured_{i}_{'w' if x['colour'] == 'white' else 'b'}{'B' if x['piece'] == 'bishop' else 'P'}",
                 "rest_blender_xy_m": r["xy_m"], "lying_on_side": r["lying_on_side"], "rot_z_deg": r["rot_z_deg"]})

# ---------- PGN text ----------
g = chess.pgn.Game()
for k, v in HEADERS.items():
    g.headers[k] = v
node = g
for s in GAME:
    node = node.add_variation(node.board().parse_san(s))
pgn = str(g)


def numbered(sans):
    out, n = [], 1
    for i, s in enumerate(sans):
        out.append(f"{n}. {s}" if i % 2 == 0 else s)
        if i % 2 == 1:
            n += 1
    return " ".join(out)


out = {
    "game": "Garry Kasparov vs Veselin Topalov, Wijk aan Zee 1999 ('Kasparov's Immortal')",
    "story": "Two moves after this position Kasparov played 24.Rxd4!!, giving up a rook to drag Topalov's king across the whole board. It is often called the finest game he ever played.",
    "event": HEADERS,
    "move_number": 22,
    "position_after": "21...d4",
    "side_to_move": "white",
    "fen": FEN,
    "last_move": {"san": "21...d4", "uci": "d5d4"},
    "next_move": {"san": "22.Nd5", "uci": "c3d5", "from": "c3", "to": "d5", "piece": "piece_c3_wN",
                  "captures": None, "to_position_blender": sq_xyz(chess.D5), "after_fen": after.fen()},
    "pieces": pieces,
    "captured": caps,
    "captured_by_white": [c["object"] for c in caps if c["taken_by"] == "white"],
    "captured_by_black": [c["object"] for c in caps if c["taken_by"] == "black"],
    "board": {"size_m": BOARD, "square_m": round(SQ, 4), "frame_m": FRAME, "top_z_m": TOPZ,
              "a1_centre_blender_xyz": sq_xyz(chess.A1),
              "a1_centre_gltf_xyz": [sq_xyz(chess.A1)[0], TOPZ, -sq_xyz(chess.A1)[1]],
              "white_side": "-Y in Blender (+Z in glTF)", "files": "a..h along +X"},
    "naming": "piece_<square>_<w|b><KQRBNP>; captured_<i>_<w|b><type> lie beside the board",
    "moves_to_position_pgn": numbered(san_list[:SHOWN_PLIES]),
    "pgn": pgn,
    "verified_with": f"python-chess {chess.__version__}: full game replayed, every move legal",
}
with open(os.path.join(HERE, "position.json"), "w") as f:
    json.dump(out, f, indent=2)
    f.write("\n")
print("OK", FEN)
print(pos)
print("captured:", [(c["colour"], c["piece"], c["taken_on"]) for c in caps])

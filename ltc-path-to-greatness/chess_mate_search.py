"""Forced-mate search in the chess-clue position, both sides to move.
Prints every mating first move with one full forced line (SAN, no spaces/numbers) and its
length: the chess answer is 12 case-preserving characters, and algebraic notation is the
obvious case-sensitive format."""
import chess

FEN = "4r3/rkp2p2/1p1p1np1/6N1/3B4/1QP5/2K5/8"

def forced_mate(board, depth):
    """Return one forced mating line (list of SAN) for the side to move within `depth` moves, else None."""
    if depth == 0: return None
    for mv in list(board.legal_moves):
        san = board.san(mv); board.push(mv)
        try:
            if board.is_checkmate(): return [san]
            if depth > 1 and not board.is_game_over():
                worst = None; ok = True
                for r in list(board.legal_moves):
                    rsan = board.san(r); board.push(r)
                    try: sub = forced_mate(board, depth - 1)
                    finally: board.pop()
                    if sub is None: ok = False; break
                    cand = [san, rsan] + sub
                    if worst is None or len(cand) > len(worst): worst = cand
                if ok and worst: return worst
        finally:
            board.pop()
    return None

def all_mating_first_moves(board, depth):
    out = []
    for mv in list(board.legal_moves):
        san = board.san(mv); board.push(mv)
        try:
            if board.is_checkmate(): out.append([san]); continue
            if depth > 1 and not board.is_game_over():
                ok = True; worst = None
                for r in list(board.legal_moves):
                    rsan = board.san(r); board.push(r)
                    try: sub = forced_mate(board, depth - 1)
                    finally: board.pop()
                    if sub is None: ok = False; break
                    cand = [san, rsan] + sub
                    if worst is None or len(cand) > len(worst): worst = cand
                if ok and worst: out.append(worst)
        finally:
            board.pop()
    return out

for side in ("w", "b"):
    board = chess.Board(f"{FEN} {side} - - 0 1")
    print(f"--- {'White' if side=='w' else 'Black'} to move; legal moves: {board.legal_moves.count()}; in check: {board.is_check()}")
    found = False
    for depth in (1, 2, 3, 4):
        lines = all_mating_first_moves(board, depth)
        if lines:
            found = True
            for ln in lines:
                s = "".join(ln)
                print(f"mate in {depth}: {' '.join(ln)}  -> '{s}' ({len(s)} chars)")
            break
    if not found: print("no forced mate within 4 moves")

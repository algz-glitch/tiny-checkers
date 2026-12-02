# tiny-checkers engine v2 -- English draughts (8x8, 32 dark squares).
# Bitboard negamax + PVS, transposition table, killer/history ordering
# and a fixed node budget per move: no clock, no random -- every move
# is a pure function of the position (replay-safe).
# Protocol: poll MAKEFUN_ENV_URL/game; on our move answer /move with
# the squares the piece stands on, e.g. "c3d4" or "a3c5e7".
#
# Packaging note (repo-v5, 2026-12-02): this readable source is the one
# and only engine -- main.py beside it is a pure transport packing of
# these exact bytes: an LZMA stream of this file carried as base64, so
# the entrypoint stays plain UTF-8 text.  (The earlier hand-rolled
# packing embedded the raw stream under a latin-1 coding cookie -- and
# the kit's own compress stub does the same -- which is not UTF-8 and
# could not be pushed; hence this repack.)  No playing logic, constant
# or budget differs from the verified v2 engine in any way.

import json
import os
import urllib.request

# Geometry: square q (0..31) is on row q>>2, file (q&3)*2 + (row&1) --
# dark squares rank by rank: a1 c1 e1 g1 b2 ... h8.  STEP[q][d] is the
# diagonal neighbour in direction d, JUMP[q][d] the square beyond it
# (-1 off board).  Directions 0,1 head to rank 8, 2,3 to rank 1.
STEP = []
JUMP = []
_DIRS = ((1, -1), (1, 1), (-1, -1), (-1, 1))
for _q in range(32):
    _r = _q >> 2
    _f = (_q & 3) * 2 + (_r & 1)
    _s = []
    _j = []
    for _dr, _df in _DIRS:
        _r1, _f1 = _r + _dr, _f + _df
        if 0 <= _r1 < 8 and 0 <= _f1 < 8:
            _s.append(_r1 * 4 + _f1 // 2)
            _r2, _f2 = _r1 + _dr, _f1 + _df
            _j.append(_r2 * 4 + _f2 // 2 if 0 <= _r2 < 8 and 0 <= _f2 < 8 else -1)
        else:
            _s.append(-1)
            _j.append(-1)
    STEP.append(tuple(_s))
    JUMP.append(tuple(_j))


def move_dirs(is_king, side):
    if is_king:
        return (0, 1, 2, 3)
    return (0, 1) if side == 0 else (2, 3)


def crowns(side, sq):
    return sq >= 28 if side == 0 else sq < 4


# Piece-square tables, packed: each byte minus 40 is a square's value,
# in square order 0..31 from Black's side (White mirrors with 31-q).
MEN_PST = [c - 40 for c in b"'0,0(((')--*,//+.22/36627888((('"]
KING_PST = [c - 40 for c in b'"(+%(.+%(.1+.41++14.+1.(%+.(%+("']
MAN_VALUE = 100
KING_VALUE = 145
MATE = 100000

# Position state: black/white/kings bitboards, side to move (0 black,
# 1 white) and plies since the last capture.
B = V = K = SIDE = QUIET = 0
UNDO = []


# Move generation.  A move is (code, captured_mask): code packs the
# origin square, the landing square << 5 and a crowning bit << 10.
# Captures are compulsory and a jump continues while it can; captured
# men are lifted at once, so none can be taken twice or block a later
# hop of the same sequence.
def _jump_from(start, cur, king, dirs, occ, them, taken, out):
    extended = False
    for d in dirs:
        mid = STEP[cur][d]
        if mid < 0 or not (them >> mid) & 1:
            continue
        land = JUMP[cur][d]
        if land < 0 or (occ >> land) & 1:
            continue
        extended = True
        ntaken = taken | (1 << mid)
        if not king and crowns(SIDE, land):
            out.append((start | land << 5 | 1 << 10, ntaken))
        else:
            _jump_from(start, land, king, dirs,
                       occ & ~(1 << mid), them & ~(1 << mid), ntaken, out)
    if not extended and taken:
        out.append((start | cur << 5, taken))


def gen_moves():
    us = B if SIDE == 0 else V
    them = V if SIDE == 0 else B
    occ = B | V
    caps = []
    rest = us
    while rest:
        bit = rest & -rest
        rest ^= bit
        q = bit.bit_length() - 1
        king = (K >> q) & 1
        _jump_from(q, q, king, move_dirs(king, SIDE),
                   occ & ~(1 << q), them, 0, caps)
    if caps:
        return list(dict.fromkeys(caps))
    quiet = []
    rest = us
    while rest:
        bit = rest & -rest
        rest ^= bit
        q = bit.bit_length() - 1
        king = (K >> q) & 1
        for d in move_dirs(king, SIDE):
            t = STEP[q][d]
            if t >= 0 and not (occ >> t) & 1:
                crown = 1 if not king and crowns(SIDE, t) else 0
                quiet.append((q | t << 5 | crown << 10, 0))
    return quiet


def scan_moves():
    """Cheap leaf probe: (any capture?, any quiet step?) for the mover."""
    us = B if SIDE == 0 else V
    them = V if SIDE == 0 else B
    occ = B | V
    any_quiet = False
    rest = us
    while rest:
        bit = rest & -rest
        rest ^= bit
        q = bit.bit_length() - 1
        for d in move_dirs((K >> q) & 1, SIDE):
            t = STEP[q][d]
            if t < 0:
                continue
            if (occ >> t) & 1:
                if (them >> t) & 1:
                    land = JUMP[q][d]
                    if land >= 0 and not (occ >> land) & 1:
                        return 1, 1
            else:
                any_quiet = True
    return 0, 1 if any_quiet else 0


def evaluate():
    mat = 0
    pst = 0
    rest = B
    while rest:
        bit = rest & -rest
        rest ^= bit
        q = bit.bit_length() - 1
        if (K >> q) & 1:
            mat += KING_VALUE
            pst += KING_PST[q]
        else:
            mat += MAN_VALUE
            pst += MEN_PST[q]
    rest = V
    while rest:
        bit = rest & -rest
        rest ^= bit
        q = bit.bit_length() - 1
        if (K >> q) & 1:
            mat -= KING_VALUE
            pst -= KING_PST[31 - q]
        else:
            mat -= MAN_VALUE
            pst -= MEN_PST[31 - q]
    # A material lead counts for more as the board empties.
    swing = mat * (24 - (B | V).bit_count())
    total = mat + pst + (swing // 96 if swing >= 0 else -((-swing) // 96))
    return total if SIDE == 0 else -total


def make(code, cap):
    global B, V, K, SIDE, QUIET
    UNDO.append((B, V, K, QUIET))
    a = code & 31
    t = (code >> 5) & 31
    if SIDE == 0:
        B = (B ^ (1 << a)) | (1 << t)
        V &= ~cap
    else:
        V = (V ^ (1 << a)) | (1 << t)
        B &= ~cap
    kings = K & ~cap
    if (K >> a) & 1:
        kings = (kings ^ (1 << a)) | (1 << t)
    elif code >> 10:
        kings |= 1 << t
    K = kings
    QUIET = 0 if cap else QUIET + 1
    SIDE ^= 1


def unmake():
    global B, V, K, SIDE, QUIET
    B, V, K, QUIET = UNDO.pop()
    SIDE ^= 1


# Search: negamax with PVS over a transposition table mapping
# (B, V, K, side) -> (best move, depth, score, flag), flag 0 exact,
# 1 lower bound, 2 upper bound.  Passing the node budget aborts the
# current iteration; the root keeps the previous iteration's best.
TT = {}
KILLERS = [0] * 256
HISTORY = {}
nodes = 0
budget = 0
aborted = False
use_budget = True


def search(depth, alpha, beta, ply):
    global nodes, aborted
    nodes += 1
    if aborted or (use_budget and nodes > budget):
        aborted = True
        return 0
    if QUIET >= 40:
        return 0
    key = (B, V, K, SIDE)
    entry = TT.get(key)
    tt_move = -1
    if entry is not None:
        tt_move, e_depth, e_score, e_flag = entry
        if e_depth >= depth and (e_flag == 0
                                 or (e_flag == 1 and e_score >= beta)
                                 or (e_flag == 2 and e_score <= alpha)):
            return e_score
    if depth <= 0:
        has_cap, has_quiet = scan_moves()
        if not has_cap:
            return evaluate() if has_quiet else -MATE + ply
    moves = gen_moves()
    if not moves:
        return -MATE + ply
    if depth <= 0 and moves[0][1] == 0:
        return evaluate()
    killer = KILLERS[ply] if ply < 256 else 0
    scored = []
    for code, cap in moves:
        if code == tt_move:
            s = 1 << 30
        elif cap:
            s = (1 << 29) + (cap.bit_count() * 4
                             + (cap & K).bit_count()) * 2 + (code >> 10)
        elif code == killer:
            s = 1 << 28
        elif code >> 10:
            s = 1 << 27
        else:
            s = HISTORY.get(code, 0)
        scored.append((-s, code, cap))
    scored.sort()
    alpha0 = alpha
    best = -MATE - 1
    best_code = scored[0][1]
    first = True
    for _, code, cap in scored:
        make(code, cap)
        if first:
            score = -search(depth - 1, -beta, -alpha, ply + 1)
            first = False
        else:
            score = -search(depth - 1, -alpha - 1, -alpha, ply + 1)
            if alpha < score < beta:
                score = -search(depth - 1, -beta, -alpha, ply + 1)
        unmake()
        if aborted:
            return 0
        if score > best:
            best = score
            best_code = code
        if score > alpha:
            alpha = score
            if alpha >= beta:
                if not cap and not (code >> 10):
                    if ply < 256:
                        KILLERS[ply] = code
                    HISTORY[code] = HISTORY.get(code, 0) + depth * depth
                break
    flag = 2 if best <= alpha0 else (1 if best >= beta else 0)
    TT[key] = (best_code, depth, best, flag)
    return best


def find_path(code, capmask):
    """Rebuild a capture's full square chain from its mask."""
    start = code & 31
    target = (code >> 5) & 31
    them = V if SIDE == 0 else B
    king = (K >> start) & 1

    def dfs(cur, occ, taken, path):
        for d in move_dirs(king, SIDE):
            mid = STEP[cur][d]
            if (mid < 0 or not (them >> mid) & 1
                    or not (capmask >> mid) & 1 or (taken >> mid) & 1):
                continue
            land = JUMP[cur][d]
            if land < 0 or (occ >> land) & 1:
                continue
            ntaken = taken | (1 << mid)
            if ntaken == capmask and land == target:
                return path + [land]
            if king or not crowns(SIDE, land):
                found = dfs(land, occ & ~(1 << mid), ntaken, path + [land])
                if found:
                    return found
        return None

    return dfs(start, (B | V) & ~(1 << start), 0, [start])


def choose_move(black, white, kings, side, quiet, plies):
    global B, V, K, SIDE, QUIET, nodes, budget, aborted, use_budget
    B, V, K, SIDE, QUIET = black, white, kings, side, quiet
    root = [[code, cap, 0] for code, cap in gen_moves()]
    best = root[0]
    if len(root) > 1:
        budget = (13000 + (24 - (black | white).bit_count()) * 300) // (
            1 + (plies > 120) + (plies > 220))
        TT.clear()
        HISTORY.clear()
        for i in range(256):
            KILLERS[i] = 0
        nodes = 0
        depth = 1
        while depth <= 64:
            aborted = False
            # Budget bites from iteration 2 on: iteration 1 always ends.
            use_budget = depth >= 2
            alpha = -MATE - 1
            finished = True
            for cand in root:
                make(cand[0], cand[1])
                cand[2] = -search(depth - 1, -MATE - 1, -alpha, 1)
                unmake()
                if aborted:
                    finished = False
                    break
                if cand[2] > alpha:
                    alpha = cand[2]
            if not finished:
                break
            root.sort(key=lambda c: -c[2])
            best = root[0]
            if best[2] >= MATE - 128:
                break
            depth += 1
    code, cap = best[0], best[1]
    if not cap:
        return [code & 31, (code >> 5) & 31]
    return find_path(code, cap)


# Aliases for the local test harness.
W = choose_move


def square_name(q):
    return "abcdefgh"[((q & 3) << 1) | ((q >> 2) & 1)] + str(q // 4 + 1)


O = square_name


# Env protocol driver.
def parse_position(text):
    board, sd, qt = text.split()
    b = w = k = 0
    for i, ch in enumerate(board):
        v = ".bBwW".find(ch)
        if v > 0:
            if v < 3:
                b |= 1 << i
            else:
                w |= 1 << i
            if v % 2 == 0:
                k |= 1 << i
    return b, w, k, 0 if sd == "b" else 1, int(qt)


def post(path, payload):
    req = urllib.request.Request(rl + path,
                                 json.dumps(payload).encode(),
                                 {"content-type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


rl=os.environ["MAKEFUN_ENV_URL"]
while True:
    game = post("/game", {})
    if game["status"] == "done":
        break
    while game["status"] == "your_move":
        squares = choose_move(*parse_position(game["position"]), game["plies"])
        game = post("/move", {"game": game["game"],
                              "move": "".join(square_name(s) for s in squares)})

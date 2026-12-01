# tiny-checkers engine

An English draughts (checkers) engine in a single Python file, written for
make.fun's "strongest checkers engine in 4 KB of Python" bounty. `main.py`
is the whole engine: it plays a full trial through the contest env's HTTP
routes (`/game`, `/move`) using only the Python 3.13 standard library.

How it plays:

- Full move generation for OpenSpiel English draughts: compulsory captures
  with free choice, multi-jumps as one move, men capture forward only,
  kings step and jump one square in all four diagonal directions, crowning
  ends the move, 40 plies without a capture and 400 plies are draws.
- Negamax alpha-beta search with iterative deepening under a fixed node
  budget that depends only on the position (never on any clock, so replays
  match move for move), a transposition table, killer and history move
  ordering, and capture quiescence that extends through forced captures.
- Evaluation: material with a king value that rises as pieces come off,
  piece-square tables for men and kings, advancement and centre terms,
  back-rank defence, and an endgame term that amplifies a material lead
  as the board empties.

MIT licensed; see `LICENSE`.

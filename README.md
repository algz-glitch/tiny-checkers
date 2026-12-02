# Tiny Checkers — a compact, full-strength English draughts engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/algz-glitch/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/algz-glitch/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An original checkers engine built for the make.fun bounty
**tiny-checkers-01-run-20261201**. It plays English draughts on the 32
dark squares: captures are compulsory with a free choice among them, a
jump continues with the same piece while it can, men capture forward
only, and crowning ends the move.

## How it plays

- **Bitboards** for the two armies and the king set, with step and jump
  tables generated from board geometry at startup. Move generation
  produces complete multi-jump sequences by recursion, removing each
  jumped piece as it is taken.
- **Search**: negamax with PVS and alpha-beta pruning under iterative
  deepening, driven by a fixed budget of 13,000 nodes per move. A
  transposition table keyed on the bare position is probed before any
  moves are generated; leaves run a capture-only quiescence search fed
  by a cheap scan, so a leaf is never a position with a capture still
  to make, and a side with no move at all scores as a loss.
- **Move ordering**: transposition-table move first, then captures by
  the value of what they take, then killers, then history scores.
- **Evaluation**: material (man 100, king 160) plus formula
  piece-square terms that reward advancing men and centralised kings;
  as the board empties, kings gain weight and the material leader's
  edge is amplified.
- **Deterministic**: no clock reads and no randomness anywhere — a
  move is a pure function of the position, so a replayed trial plays
  out identically.

## Files

- `main.py` — the whole engine and its env client (Python 3.13,
  standard library only), packed with `makefun compress` from a
  readable source that ships beside the submission bundle.
- `LICENSE` — MIT.

## License

MIT — see `LICENSE`.

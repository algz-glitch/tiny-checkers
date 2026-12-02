# Tiny Checkers — a compact English draughts engine

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/algz-glitch/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/algz-glitch/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An original checkers engine written for
the make.fun bounty **tiny-checkers-01-run-20261201**.
It plays English draughts on the 32 dark squares: captures are compulsory,
a jump continues while it can, and crowning ends the move.

## How it plays

- **Bitboards** for men, kings and occupancy, with precomputed step and
  jump tables; move generation produces whole multi-jump sequences.
- **Negamax search with PVS** and alpha-beta pruning, a transposition
  table keyed on the bare position, and capture-only quiescence so a leaf
  is never a position with a capture still to make.
- **Move ordering** by transposition-table move, captured material,
  killers and a history table.
- **Evaluation**: material (man 100, king 145) plus piece-square tables
  for men and kings, with a term that grows the leader's edge as pieces
  come off the board.
- **Fixed node budget per move** with iterative deepening — no clock
  reads and no randomness, so every move is a pure function of the
  position and replays byte for byte.

## Files

- `main.py` — the engine entrypoint (Python 3.13, standard library only),
  packed with `makefun compress` from the readable source kept beside it.
- `engine.py` — the readable source of the engine.
- `LICENSE` — MIT.

## License

MIT — see `LICENSE`.

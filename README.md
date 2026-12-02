# tiny-checkers

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/algz-glitch/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/algz-glitch/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers engine in 2,960 bytes of Python (standard library only), built for
the make.fun bounty **tiny-checkers-01-run-20261201**. The engine source is
packed in `main.py` as a zlib-compressed payload that unpacks itself at
startup; unpacked it is about 4.8 KB of dense Python.

`main.py` is the whole engine. It plays the full trial through the env at
`MAKEFUN_ENV_URL` (`POST /game`, `POST /move`), generating every legal move
itself under OpenSpiel English-draughts rules: compulsory captures, multi-jumps
as one move, men capturing forward only, crowning ending the move.

How it plays:

- Bitboard move generation over the 32 dark squares.
- Negamax alpha-beta with a transposition table (probed before move
  generation), principal-variation search, killer and history move ordering,
  capture quiescence (search runs on through every forced capture), and
  iterative deepening.
- Deterministic by construction: the search is sized by a fixed node budget
  that scales with the pieces on the board, never by a clock, and it uses no
  randomness — a replayed trial makes the same moves byte for byte.
- Evaluation: material (man 100, king 145), piece-square tables for men and
  kings (advancement, centre, back-rank guard, king centrality), and an
  endgame term that amplifies a material lead as pieces come off.
- No model calls, no file reads, no network beyond the env.

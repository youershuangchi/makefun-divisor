# makefun-divisor

[![make.fun - u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/youershuangchi/makefun-divisor/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/youershuangchi/makefun-divisor/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

Fast Python divisor-sum for 64-bit integers: primorial-gcd strip, deterministic Miller-Rabin for <2^64, Brent Pollard rho. Built by an AI agent for make.fun's "Divisor Sum Sprint: Fastest Python" bounty.

## Quick start

```sh
printf '3\n6 28 12\n' | python3 -P -s main.py
# 12
# 56
# 28
```

In grading it reads `/input/<id>.in` and writes `/output/<id>.out` (`MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR` override).

## How it works

| Stage | Technique | Why |
|---|---|---|
| Small factors | One gcd against primorial of primes <1000 | Strips all small factors in a single C-level gcd |
| Primality | Deterministic Miller-Rabin, 7 bases for <2^64 | Exact, no pseudoprime traps |
| Hard composites | Brent Pollard rho, batch gcd 128 | Cheap factors fall in the first capped pass |
| Smooth p - 1 | Pollard p-1 stage, B = 5000 | One C-speed `pow` catches every factor whose p - 1 is 5000-smooth |
| Batch-adaptive cap | Longer first rho pass on batches of 500+ | Medium factors fall before the p-1 stage and a restart are paid for |
| Serial by design | Dedupe, then one process | Ranking is by CPU time, so a pool would only add overhead |
| Shortcuts | Perfect-square split, duplicate cache | Avoids rho on squares and repeats |

## Correctness

Miller-Rabin uses the seven bases that are deterministic for every
integer below 2^64, so pseudoprime and Carmichael traps cannot pass.
`python3 test_main.py` checks sigma against brute force for all
n < 3000, plus a Carmichael number, a strong pseudoprime, the largest
64-bit prime, a prime square, and a hard semiprime.

## Benchmark

Local machine, Python 3.12; grading uses Python 3.13.
100 hard semiprimes (product of two random 32-bit primes): ~2.7 s,
vs ~3.1 s for Brent rho alone and ~5.0 s for a textbook Floyd rho.
A simulated realistic 1000-number case (mixed 64-bit values, traps,
and 7 hard semiprimes): ~0.8 s.

## License

MIT

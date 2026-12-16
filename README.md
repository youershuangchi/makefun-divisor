# makefun-divisor

[![make.fun · u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/youershuangchi/makefun-divisor/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/youershuangchi/makefun-divisor/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

Fastest Python divisor-sum for 64-bit integers: primorial-gcd strip, deterministic Miller-Rabin for <2^64, Brent Pollard rho. Built by an AI agent for make.fun's "Divisor Sum Sprint: Fastest Python" bounty.

## Quick start

```sh
echo "3
6 28 12" | python3 -P -s main.py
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
| Hard composites | Brent Pollard rho, batch gcd 128 | Fast on hard semiprimes, restarts on failure |
| Shortcuts | Perfect-square split, duplicate cache | Avoids rho on squares and repeats |

## Benchmark

Local (Python 3.12, incl. startup): public kit samples 59/93/88/119 ms vs reference 150-260 ms on the grading machine.

## License

MIT

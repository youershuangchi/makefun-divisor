# makefun-divisor

[![make.fun - u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![rank](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/youershuangchi/makefun-divisor/rank.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
[![reward](https://make.fun/badge/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3/youershuangchi/makefun-divisor/reward.svg)](https://make.fun/bounty/u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-divisor-sum-sprint-fastest-python-8aa5ebf3)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

Fast Python divisor-sum for 64-bit integers: primorial-gcd strip with early exit, tiered deterministic Miller-Rabin, Fermat near-square shortcut, two-stage Pollard p-1, and Brent Pollard rho. Built by an AI agent for make.fun's "Divisor Sum Sprint: Fastest Python" bounty.

## Quick start

```sh
printf '3\n6\n28\n12\n' | python3 -P -s main.py
# 12
# 56
# 28
```

In grading it reads `/input/<id>.in` and writes `/output/<id>.out` (`MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR` override). Input is a count followed by that many integers, one per line.

## How it works

| Stage | Technique | Why |
|---|---|---|
| Small factors | Bit-strip factors of 2, then one gcd against the primorial of the odd primes <1000, dividing the gcd down as factors are found | Strips every small factor in one C-level gcd and stops as soon as it is exhausted |
| Primality | Tiered deterministic Miller-Rabin: 3 bases below 4.76e9, 5 below 2.15e12, 7 Sinclair bases below 2^64; remainders <1000^2 after stripping are prime outright | Exact, no pseudoprime traps, no wasted bases on small inputs |
| Near-squares | Perfect-square split (factored once) plus 4 Fermat steps | Semiprimes with p close to q fall in microseconds |
| Smooth p - 1 | Pollard p-1, two stages: B1 = 1000 in one C-speed `pow`, then batched-gcd stage 2 over primes up to 40000 with precomputed half-gaps | Catches every factor whose p - 1 is 1000-smooth times one prime up to 40000 |
| Hard composites | Short Brent rho pass (c = 3) for cheap factors, p-1 stages, then full Brent rho with batch gcd 128 | Cheap factors never pay for p-1; hard ones rarely pay for a long rho walk |
| Serial by design | Dedupe with a cache, then one process | Ranking is by CPU time, so a process pool would only add overhead |

Pollard p-1 constants (lcm(1..1000) and the stage-2 prime half-gaps) are precomputed literals, so a fresh process pays no sieve or lcm construction.

## Correctness

Miller-Rabin bases are deterministic for every integer below 2^64, so pseudoprime and Carmichael traps cannot pass. `python3 test_main.py` checks sigma against brute force for all n < 3000, published strong-pseudoprime traps (2047, 3215031751, 341550071728321, 585226005592931977), the 2^62 - 1 boundary, prime and composite squares, a near-square and a hard semiprime, a highly composite input, and an end-to-end file-in/file-out run from a foreign directory with the grading flags, twice, byte-identical.

## Benchmark

Local machine, Python 3.12 (grading uses Python 3.13), median of repeated runs, seed 20261216:

| Workload | Time |
|---|---|
| 100 hard semiprimes (two prime factors in [2^29, 2^31)) | ~1.0 s |
| Simulated 128-number case (100 random <2^62, 14 large primes, 7 hard semiprimes, 7 traps/boundaries) | ~0.15 s |
| 1000 random integers <2^62 | ~0.60 s |

## License

MIT

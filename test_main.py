"""Correctness checks for main.sigma. Run: python3 test_main.py"""

import os
import subprocess
import sys
import tempfile

from main import is_prime, sigma, solve

HERE = os.path.dirname(os.path.abspath(__file__))


def brute(n):
    return sum(d for d in range(1, n + 1) if n % d == 0)


def sigma_from_factors(factors):
    """sigma from a known prime factorization [(p, e), ...]."""
    result = 1
    for p, e in factors:
        result *= (p ** (e + 1) - 1) // (p - 1)
    return result


def check_known(n, factors):
    rebuilt = 1
    for p, e in factors:
        assert is_prime(p), p
        rebuilt *= p ** e
    assert rebuilt == n, n
    assert sigma(n) == sigma_from_factors(factors), n


def main():
    # Exhaustive against brute force on small inputs.
    for n in range(1, 3000):
        assert sigma(n) == brute(n), n

    # Edge cases must not hang.
    assert sigma(0) == 0
    assert sigma(1) == 1
    assert solve([]) == ""
    assert solve([6]) == "12\n"
    assert solve([28, 6, 28]) == "56\n12\n56\n"

    # Carmichael numbers and strong pseudoprimes must not fool
    # Miller-Rabin, including the published trap values.
    check_known(561, [(3, 1), (11, 1), (17, 1)])
    check_known(2047, [(23, 1), (89, 1)])
    check_known(2789 * 1277, [(1277, 1), (2789, 1)])
    # Strong pseudoprime to bases 2, 3, 5, 7.
    check_known(3215031751, [(151, 1), (751, 1), (28351, 1)])
    # Strong pseudoprime to the first eight prime bases.
    check_known(341550071728321, [(10670053, 1), (32010157, 1)])
    check_known(585226005592931977, [(382500329, 1), (1530001313, 1)])
    # Strong pseudoprime to the first nine prime bases; the Sinclair
    # bases must still reject it.
    assert not is_prime(3825123056546413051)

    # Contest-range boundary 2**62 - 1 and the largest 64-bit prime.
    check_known(2 ** 62 - 1, [(3, 1), (715827883, 1), (2147483647, 1)])
    p = 18446744073709551557
    assert sigma(p) == p + 1

    # Prime square, composite square, near-square semiprime, and a
    # hard semiprime.
    q = 999999937
    assert sigma(q * q) == 1 + q + q * q
    check_known((10007 * 10009) ** 2, [(10007, 2), (10009, 2)])
    check_known(1000000007 * 1000000009,
                [(1000000007, 1), (1000000009, 1)])
    r = 1000000007
    assert sigma(q * r) == (1 + q) * (1 + r)

    # Highly composite input with many small prime powers.
    check_known(
        2 ** 8 * 3 ** 5 * 5 ** 3 * 7 ** 2 * 11 * 13 * 17 * 19 * 23 * 29 * 31,
        [(2, 8), (3, 5), (5, 3), (7, 2), (11, 1), (13, 1), (17, 1),
         (19, 1), (23, 1), (29, 1), (31, 1)],
    )

    # End to end: file in, file out, run from a foreign directory
    # with the grading flags, twice, byte-identical output.
    nums = [6, 28, 12, 561, 2 ** 62 - 1, 999999937 * 1000000007]
    expected = "".join("%d\n" % sigma(n) for n in nums)
    with tempfile.TemporaryDirectory() as tmp:
        indir = os.path.join(tmp, "input")
        outdir = os.path.join(tmp, "output")
        os.makedirs(indir)
        with open(os.path.join(indir, "f01.in"), "w") as f:
            f.write("%d\n" % len(nums))
            for n in nums:
                f.write("%d\n" % n)
        env = dict(os.environ, MAKEFUN_INPUT_DIR=indir,
                   MAKEFUN_OUTPUT_DIR=outdir)
        outputs = []
        for _ in range(2):
            subprocess.run(
                [sys.executable, "-P", "-s", os.path.join(HERE, "main.py")],
                cwd=tmp, env=env, check=True, timeout=30,
            )
            with open(os.path.join(outdir, "f01.out"), "rb") as f:
                outputs.append(f.read())
        assert outputs[0] == outputs[1]
        assert outputs[0].decode() == expected

    print("all checks passed")


if __name__ == "__main__":
    main()

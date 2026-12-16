"""Correctness checks for main.sigma. Run: python3 test_main.py"""

from main import is_prime, sigma


def brute(n):
    return sum(d for d in range(1, n + 1) if n % d == 0)


def main():
    # Exhaustive against brute force on small inputs.
    for n in range(1, 3000):
        assert sigma(n) == brute(n), n

    # Edge cases must not hang.
    assert sigma(0) == 0
    assert sigma(1) == 1

    # Carmichael numbers and strong pseudoprimes must not fool Miller-Rabin.
    assert sigma(561) == 864
    # 3215031751 = 151 * 751 * 28351, a strong pseudoprime to bases 2, 3, 5, 7.
    assert sigma(3215031751) == (1 + 151) * (1 + 751) * (1 + 28351)

    # Strong pseudoprime to the first nine prime bases; the Sinclair
    # bases must still reject it.
    assert not is_prime(3825123056546413051)

    # Largest 64-bit prime, a prime square, and a hard semiprime.
    p = 18446744073709551557
    assert sigma(p) == p + 1
    q = 999999937
    assert sigma(q * q) == 1 + q + q * q
    r = 1000000007
    assert sigma(q * r) == (1 + q) * (1 + r)

    print("all checks passed")


if __name__ == "__main__":
    main()

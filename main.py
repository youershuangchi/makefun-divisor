"""Divisor-sum (sigma) for 64-bit integers, built for speed.

Small factors are stripped with one gcd against the primorial of the
primes below 1000, primality is exact below 2**64 via deterministic
Miller-Rabin, and hard composites fall to Brent's Pollard rho with a
Pollard p-1 stage in between: rho runs briefly first (cheap factors),
then one C-speed modular exponentiation catches every factor whose
p - 1 is 5000-smooth, then rho resumes for the rest.
"""

import os
import sys
from math import gcd, isqrt


def _primes(limit):
    s = bytearray(b"\x01") * limit
    s[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if s[i]:
            s[i * i::i] = b"\x00" * len(s[i * i::i])
    return [i for i in range(limit) if s[i]]


PRIMES = _primes(1000)
PRIMORIAL = 1
for _p in PRIMES:
    PRIMORIAL *= _p

# Deterministic Miller-Rabin bases: five bases suffice below
# 2,152,302,898,747; the seven Sinclair bases cover all of 2**64.
BASES_SMALL = (2, 3, 5, 7, 11)
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

_PM1_EXPONENT = None


def _pm1_exponent():
    """lcm(1..5000), built lazily: only hard composites pay for it."""
    global _PM1_EXPONENT
    if _PM1_EXPONENT is None:
        k = 1
        for p in _primes(5001):
            pe = p
            while pe * p <= 5000:
                pe *= p
            k *= pe
        _PM1_EXPONENT = k
    return _PM1_EXPONENT


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    bases = BASES_SMALL if n < 2152302898747 else BASES
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n, c, cap):
    """Brent's Pollard rho; returns a factor, or None past the cap."""
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        while g == 1:
            if r > cap:
                return None
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = 128 if 128 < r - k else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def pollard(n, cap=2048):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    # Cheap factors first, then the p-1 stage (one built-in pow, run
    # in C), then rho again on a fresh polynomial for what is left.
    d = _rho(n, 1, cap)
    if d is not None:
        return d
    g = gcd(pow(2, _pm1_exponent(), n) - 1, n)
    if 1 < g < n:
        return g
    return _rho(n, 3, 1 << 62)


def factor(n, out, known_composite=False, cap=2048):
    if n == 1:
        return
    if not known_composite and is_prime(n):
        out.append(n)
        return
    r = isqrt(n)
    if r * r == n:
        factor(r, out, cap=cap)
        factor(r, out, cap=cap)
        return
    d = pollard(n, cap)
    factor(d, out, cap=cap)
    factor(n // d, out, cap=cap)


def sigma(x, cap=2048):
    if x <= 0:
        return 0
    n = x
    result = 1
    g = gcd(n, PRIMORIAL)
    if g > 1:
        for p in PRIMES:
            if n % p == 0:
                e = 0
                while n % p == 0:
                    n //= p
                    e += 1
                result *= (p ** (e + 1) - 1) // (p - 1)
                if n == 1:
                    return result
            if p * p > n:
                break
    if n == 1:
        return result
    if is_prime(n):
        return result * (n + 1)
    facs = []
    factor(n, facs, known_composite=True, cap=cap)
    facs.sort()
    i = 0
    while i < len(facs):
        p = facs[i]
        e = 1
        i += 1
        while i < len(facs) and facs[i] == p:
            e += 1
            i += 1
        result *= (p ** (e + 1) - 1) // (p - 1)
    return result


def solve(nums):
    # Dedupe first. The first rho pass runs longer on large batches,
    # where most inputs have a medium factor that a longer pass finds
    # before the p-1 stage and a polynomial restart would be paid for;
    # small batches are likelier to be hard-heavy, so they reach the
    # p-1 stage sooner. Serial on purpose: ranking is by CPU time,
    # so a process pool would only add overhead.
    unique = list(dict.fromkeys(nums))
    cap = 32768 if len(unique) >= 500 else 2048
    cache = {x: sigma(x, cap) for x in unique}
    return "\n".join(str(cache[x]) for x in nums) + "\n" if nums else ""


def parse(data):
    """Input is a count followed by that many integers."""
    if not data:
        return []
    return list(map(int, data[1:1 + int(data[0])]))


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(os.listdir(indir))
    except OSError:
        names = []
    inputs = [name for name in names if name.endswith(".in")] or names[:1]
    if inputs:
        os.makedirs(outdir, exist_ok=True)
        for name in inputs:
            with open(os.path.join(indir, name), "rb") as f:
                nums = parse(f.read().split())
            out_name = name.rsplit(".", 1)[0] + ".out"
            with open(os.path.join(outdir, out_name), "w") as f:
                f.write(solve(nums))
    else:
        sys.stdout.write(solve(parse(sys.stdin.buffer.read().split())))


if __name__ == "__main__":
    main()

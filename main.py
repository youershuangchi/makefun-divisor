import os
from math import gcd, isqrt

# primes below 1000, primorial for one-shot gcd strip
def _primes():
    s = bytearray(b"\x01") * 1000
    s[0:2] = b"\x00\x00"
    for i in range(2, 32):
        if s[i]:
            s[i*i::i] = b"\x00" * len(s[i*i::i])
    return [i for i in range(1000) if s[i]]

PRIMES = _primes()
PRIMORIAL = 1
for _p in PRIMES:
    PRIMORIAL *= _p

# deterministic Miller-Rabin bases for n < 2^64
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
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

def pollard(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        m = 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = m if m < r - k else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1

def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    r = isqrt(n)
    if r * r == n:
        factor(r, out)
        factor(r, out)
        return
    d = pollard(n)
    factor(d, out)
    factor(n // d, out)

def sigma(x):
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
    factor(n, facs)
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

def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(indir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(indir, name), "rb") as f:
            data = f.read().split()
        nums = list(map(int, data[1:]))
        cache = {}
        out = []
        for x in nums:
            v = cache.get(x)
            if v is None:
                v = sigma(x)
                cache[x] = v
            out.append(str(v))
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, name.rsplit(".", 1)[0] + ".out"), "w") as f:
            f.write("\n".join(out) + "\n")
    else:
        import sys
        data = sys.stdin.buffer.read().split()
        if data:
            nums = list(map(int, data[1:]))
            sys.stdout.write("\n".join(str(sigma(x)) for x in nums) + "\n")

if __name__ == "__main__":
    main()

"""Standard resistor value helpers (E96 / E192), used by every calc script."""
import math


def series(n):
    vals = sorted({round(10 ** (i / n), 2) for i in range(n)})
    if n == 192:
        vals = sorted(set(vals) | {9.2})      # the one E192 value that rounding misses (9.20)
    return vals


def nearest(value, n=96):
    """Nearest standard value to `value` (ohms)."""
    dec = math.floor(math.log10(value))
    cands = [v * 10 ** d for d in (dec - 1, dec, dec + 1) for v in series(n)]
    return min(cands, key=lambda c: abs(c - value))


def fmt(r):
    if r >= 1e6:
        return f"{r/1e6:.3g} M"
    if r >= 1e3:
        return f"{r/1e3:.4g} k"
    return f"{r:.4g} ohm"

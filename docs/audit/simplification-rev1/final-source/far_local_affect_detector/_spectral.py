"""Independent causal spectral measurements."""
import numpy as np

def spectrum(x, rate, lo, hi):
    n = len(x)
    k = 1 << (n - 1).bit_length()
    w = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)
    X = np.fft.rfft(x * w, n=k)
    q = np.abs(X) ** 2 / (k * np.dot(w, w))
    q[1:-1] *= 2
    f = np.fft.rfftfreq(k, 1 / rate)
    mask = (f >= lo) & (f <= min(hi, rate / 2))
    return (f[mask], q[mask])

def concentration(f, q, width, lo, hi):
    total = float(q.sum())
    if total <= 1e-24:
        return 0.0
    left = np.searchsorted(f, f - width, 'left')
    right = np.searchsorted(f, f + width, 'right')
    prefix = np.r_[0.0, np.cumsum(q)]
    c = (prefix[right] - prefix[left]) / total
    b = (np.minimum(hi, f + width) - np.maximum(lo, f - width)) / (hi - lo)
    return float(np.clip((c - b) / (1 - b), 0, 1).max())

"""Synthetic ciphers made from held-out corpus text (never used to train the model)."""
import numpy as np
from solver import lm as L


def make(lang, n_chars, n_symbols, seed=0, offset=None):
    """Homophonic encipherment of held-out text: each letter gets homophones roughly by frequency."""
    rng = np.random.default_rng(seed)
    held = L.load(lang).held()
    start = int(rng.integers(0, len(held) - n_chars)) if offset is None else offset
    x = held[start:start + n_chars]
    freq = np.bincount(x, minlength=L.A).astype(float) + 0.5
    present = [a for a in range(L.A) if (x == a).any()]
    # allocate homophones: every present letter gets one, the rest go to frequent letters
    alloc = {a: 1 for a in present}
    extra = max(0, n_symbols - len(present))
    w = np.array([freq[a] for a in present]); w /= w.sum()
    for a in rng.choice(present, size=extra, p=w):
        alloc[a] += 1
    sym_of = {}
    s = 0
    for a in present:
        sym_of[a] = list(range(s, s + alloc[a])); s += alloc[a]
    perm = rng.permutation(s)
    ct = [f'S{perm[rng.choice(sym_of[a])]}' for a in x]
    return ct, x


def accuracy(tokens, key, gold):
    got = np.array([L.IDX.get(key.get(t, '?'), -9) for t in tokens])
    return float((got == gold).mean())

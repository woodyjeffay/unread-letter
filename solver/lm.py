"""Character n-gram language models built from period corpora.

Text is normalised the way early modern cipher clerks wrote it: lower case, accents removed,
j folded into i and v into u, no spaces or punctuation (most cipher letters have no word division).
The model gives log P(letter | previous N-1 letters) with interpolated Witten-Bell smoothing,
stored densely as an A^N float32 table so the C annealer can look windows up directly.
"""
import json
import os
import re
import unicodedata

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'corpora', 'cache')
RAW = os.path.join(ROOT, 'corpora', 'raw')
ALPHA = 'abcdefghiklmnopqrstuwxyz'   # 24 letters: j -> i, v -> u
A = len(ALPHA)
IDX = {ch: i for i, ch in enumerate(ALPHA)}
LANGS = ['it', 'fr', 'es', 'la', 'de', 'en', 'nl', 'pt', 'ca']
FOLD = {'j': 'i', 'v': 'u', 'ß': 'ss', 'æ': 'ae', 'œ': 'oe', 'ſ': 's', 'ø': 'o', 'å': 'a', 'ð': 'd', 'þ': 'th'}


def norm(text):
    """Normalise to the 24-letter alphabet, dropping everything else."""
    t = text.lower()
    t = ''.join(FOLD.get(ch, ch) for ch in t)
    t = unicodedata.normalize('NFKD', t)
    t = ''.join(ch for ch in t if not unicodedata.combining(ch))
    t = ''.join(FOLD.get(ch, ch) for ch in t)
    return re.sub(r'[^a-z]', '', t)


def encode(text):
    return np.array([IDX[c] for c in norm(text)], dtype=np.int32)


def decode(arr):
    return ''.join(ALPHA[i] if i >= 0 else '|' for i in arr)


def _counts(x, n):
    """Counts of all n-grams of the int array x, as an array of length A^n."""
    m = len(x) - n + 1
    idx = np.zeros(m, dtype=np.int64)
    for k in range(n):
        idx = idx * A + x[k:k + m]
    return np.bincount(idx, minlength=A ** n).astype(np.float64)


def build(x, order=5):
    """Interpolated Witten-Bell conditional model. Returns (logP table A^order float32, unigram log q)."""
    c1 = _counts(x, 1)
    p = (c1 + 1.0) / (c1.sum() + A)          # P_1(w), add-one
    logq = np.log(p)
    for n in range(2, order + 1):
        cn = _counts(x, n).reshape(A ** (n - 1), A)
        ch = cn.sum(1)
        uh = (cn > 0).sum(1)
        lower = p.reshape(A ** (n - 2), A) if n > 2 else p.reshape(1, A)
        low_full = lower[np.arange(A ** (n - 1)) % (A ** (n - 2))] if n > 2 else np.repeat(lower, A, 0)
        denom = ch + uh
        with np.errstate(invalid='ignore', divide='ignore'):
            pn = np.where(denom[:, None] > 0, (cn + uh[:, None] * low_full) / np.maximum(denom, 1)[:, None], low_full)
        p = pn.reshape(-1)
    return np.log(p).astype(np.float32), logq


class LM:
    def __init__(self, lang, order=5):
        self.lang, self.order = lang, order
        os.makedirs(CACHE, exist_ok=True)
        tab = os.path.join(CACHE, f'{lang}{order}.npy')
        meta = os.path.join(CACHE, f'{lang}{order}.json')
        if os.path.exists(tab) and os.path.exists(meta):
            self.table = np.load(tab)
            m = json.load(open(meta))
            self.logq = np.array(m['logq'])
            self.ref = m['ref']
        else:
            x = encode(open(os.path.join(RAW, f'{lang}.txt'), encoding='utf-8', errors='replace').read())
            # hold out every 20th block of 10,000 letters, so the held-out text samples every source
            blk = np.arange(len(x)) // 10_000
            mask = (blk % 20) == 7
            train, held = x[~mask], x[mask]
            self.table, self.logq = build(train, order)
            self.ref = {
                'train_chars': int(len(train)),
                'held_chars': int(len(held)),
                'held_per_char': float(self.per_char(held[:200000])),
                'random_per_char': float(self.per_char(np.random.default_rng(1).integers(0, A, 200000).astype(np.int32))),
                'unigram_shuffle_per_char': float(self.per_char(np.random.default_rng(1).permutation(held[:200000]))),
            }
            np.save(tab, self.table)
            np.save(os.path.join(CACHE, f'{lang}_held.npy'), held)
            json.dump({'logq': self.logq.tolist(), 'ref': self.ref}, open(meta, 'w'), indent=1)

    def held(self):
        p = os.path.join(CACHE, f'{self.lang}_held.npy')
        return np.load(p)

    def scores(self, x):
        """Per-window log-probs of an int array (breaks = -1 split it)."""
        N = self.order
        out = []
        segs = np.split(x, np.where(x < 0)[0])
        for s in segs:
            s = s[s >= 0]
            if len(s) < N:
                continue
            m = len(s) - N + 1
            idx = np.zeros(m, dtype=np.int64)
            for k in range(N):
                idx = idx * A + s[k:k + m]
            out.append(self.table[idx])
        return np.concatenate(out) if out else np.zeros(0, dtype=np.float32)

    def per_char(self, x):
        s = self.scores(np.asarray(x, dtype=np.int32))
        return float(s.mean()) if len(s) else float('nan')

    def kl(self, x):
        x = np.asarray(x)
        x = x[x >= 0]
        c = np.bincount(x, minlength=A).astype(float)
        p = c / max(c.sum(), 1)
        nz = p > 0
        return float((p[nz] * (np.log(p[nz]) - self.logq[nz])).sum())


_CACHE = {}


def load(lang, order=5):
    key = (lang, order)
    if key not in _CACHE:
        _CACHE[key] = LM(lang, order)
    return _CACHE[key]


if __name__ == '__main__':
    import sys
    for lg in (sys.argv[1:] or LANGS):
        m = load(lg)
        print(lg, json.dumps(m.ref))

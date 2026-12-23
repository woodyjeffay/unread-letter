"""Python driver for the C annealer: restarts in parallel, keeps every restart's result.

    from solver.anneal import solve
    r = solve(tokens, 'it')        # tokens: list of cipher symbols as strings, '|' for a break
    r['plain'], r['per_char'], r['key']
"""
import ctypes
import multiprocessing as mp
import os
import subprocess

import numpy as np

from . import lm as LMmod

HERE = os.path.dirname(os.path.abspath(__file__))
SO = os.path.join(HERE, 'libcore.so')


def _lib():
    src = os.path.join(HERE, 'core.c')
    if not os.path.exists(SO) or os.path.getmtime(SO) < os.path.getmtime(src):
        subprocess.check_call(['cc', '-O3', '-shared', '-fPIC', '-o', SO, src, '-lm'])
    lib = ctypes.CDLL(SO)
    P = np.ctypeslib.ndpointer
    lib.anneal.restype = ctypes.c_double
    lib.anneal.argtypes = [P(np.int32), ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                           P(np.float32), P(np.float64), P(np.int32),
                           ctypes.c_long, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_int,
                           ctypes.c_uint64, P(np.float64)]
    lib.set_trace.restype = None
    lib.set_trace.argtypes = [P(np.int32), ctypes.c_int, ctypes.c_long]
    lib.get_trace_len.restype = ctypes.c_int
    return lib


def trace_run(tokens, lang, frames=120, iters=None, seed=1, T0=None, beta=None, gamma=None):
    """One single-threaded restart that records the key as it evolves (for the website)."""
    ct, syms = symbolize(tokens)
    K, A = len(syms), LMmod.A
    n_letters = int((ct >= 0).sum())
    iters = iters or int(4 * max(200_000, 2_000 * K + 300 * n_letters))
    m = LMmod.load(lang)
    lib = _lib()
    buf = np.zeros(frames * K, dtype=np.int32)
    lib.set_trace(buf, frames, max(1, iters // frames))
    rng = np.random.default_rng(seed)
    q = np.exp(m.logq); q /= q.sum()
    key = rng.choice(A, size=K, p=q).astype(np.int32)
    out = np.zeros(4)
    lib.anneal(ct, len(ct), K, K, A, 5, m.table, np.ascontiguousarray(m.logq, dtype=np.float64), key, iters,
               DEFAULTS['T0'] if T0 is None else T0, DEFAULTS['T1'], DEFAULTS['beta'] if beta is None else beta,
               DEFAULTS['gamma'] if gamma is None else gamma, 1, seed, out)
    n = lib.get_trace_len()
    lib.set_trace(np.zeros(1, dtype=np.int32), 0, 0)
    snaps = buf[:n * K].reshape(n, K)
    L = lambda v: LMmod.ALPHA[v] if v < A else NULL
    return {'symbols': syms, 'frames': [[L(v) for v in row] for row in snaps] + [[L(v) for v in key]],
            'final_key': {syms[i]: L(key[i]) for i in range(K)}, 'per_char': float(out[0] / max(out[2], 1))}


DEFAULTS = dict(iters=None, T0=10.0, T1=0.05, beta=3.0, gamma=-1.0, restarts=16, rounds=3, perturb=0.3)   # tuned on synthetic ciphers only (notes/tuning.md)


def symbolize(tokens):
    """Map string tokens to ints; '|' becomes -1. Returns (array, list of symbols)."""
    syms, idx, out = [], {}, []
    for t in tokens:
        if t == '|':
            out.append(-1)
            continue
        if t not in idx:
            idx[t] = len(syms)
            syms.append(t)
        out.append(idx[t])
    return np.array(out, dtype=np.int32), syms


NULL = '-'   # key value for a null symbol
_G = {}


def _worker(args):
    ct, K, Kx, lang, order, iters, T0, T1, beta, gamma, mode, seed = args[:12]
    init = args[12] if len(args) > 12 else None
    if 'lib' not in _G:
        _G['lib'] = _lib()
    m = LMmod.load(lang, order)
    rng = np.random.default_rng(seed)
    A = LMmod.A
    if init is not None:
        key = np.array(init, dtype=np.int32).copy()
    elif mode == 0:
        key = rng.permutation(np.arange(Kx) % A).astype(np.int32) if Kx > A else rng.permutation(A)[:Kx].astype(np.int32)
    else:
        q = np.exp(m.logq); q /= q.sum()
        key = rng.choice(A, size=Kx, p=q).astype(np.int32)
    out = np.zeros(4)
    F = _G['lib'].anneal(ct, len(ct), K, Kx, A, order, m.table, np.ascontiguousarray(m.logq, dtype=np.float64),
                         key, iters, T0, T1, beta, gamma, mode, int(seed), out)
    return F, key[:K].copy(), out.copy()


def solve(tokens, lang, mode='auto', order=5, restarts=None, iters=None, T0=None, T1=None, beta=None,
          gamma=None, rounds=None, seed=0, procs=None, symbols=None):
    """Solve a substitution cipher. Returns a dict with the best key and every restart's score."""
    ct, syms = symbolize(tokens) if symbols is None else (tokens, symbols)
    K = len(syms)
    A = LMmod.A
    if mode == 'auto':
        mode = 'homophonic'   # homophonic search also covers simple substitution; 'simple' only on request
    md = 0 if mode == 'simple' else 1
    Kx = max(K, A) if md == 0 else K
    n_letters = int((ct >= 0).sum())
    restarts = restarts or DEFAULTS['restarts']
    iters = iters or int(4 * max(200_000, 2_000 * K + 300 * n_letters))
    T0 = DEFAULTS['T0'] if T0 is None else T0
    T1 = DEFAULTS['T1'] if T1 is None else T1
    beta = DEFAULTS['beta'] if beta is None else beta
    gamma = DEFAULTS['gamma'] if gamma is None else gamma
    LMmod.load(lang, order)  # build the cache once before forking
    jobs = [(ct, K, Kx, lang, order, iters, T0, T1, beta, gamma, md, seed * 1000 + r + 1) for r in range(restarts)]
    procs = procs or min(restarts, os.cpu_count() or 4)
    rounds = DEFAULTS['rounds'] if rounds is None else rounds
    pool = mp.get_context('fork').Pool(procs) if procs > 1 else None
    run = (lambda js: pool.map(_worker, js)) if pool else (lambda js: [_worker(j) for j in js])
    res = run(jobs)
    # iterated local search: perturb the best keys found so far and anneal again from a cooler start
    for rd in range(1, rounds):
        res.sort(key=lambda r: -r[0])
        rng = np.random.default_rng(seed * 7919 + rd)
        more = []
        for j in range(restarts):
            base = res[j % max(1, min(4, len(res)))][1].copy()
            if md == 1:
                pick = rng.random(K) < DEFAULTS['perturb']
                base[pick] = rng.integers(0, A, pick.sum())
            full = np.concatenate([base, np.arange(K, Kx) % A]).astype(np.int32) if Kx > K else base
            more.append((ct, K, Kx, lang, order, iters, T0 * 0.5, T1, beta, gamma, md, seed * 1000 + rd * 100 + j + 1, full))
        res = res + run(more)
    if pool:
        pool.close(); pool.join()
    res.sort(key=lambda r: -r[0])
    F, key, out = res[0]
    m = LMmod.load(lang, order)
    plain = np.where(ct >= 0, key[np.maximum(ct, 0)], -1).astype(np.int32)
    plain = plain[plain < A]                      # nulls (value A) are dropped from the reading
    return {
        'lang': lang, 'mode': mode, 'K': K, 'n': n_letters, 'iters': iters, 'restarts': restarts,
        'F': float(F), 'per_char': float(out[0] / max(out[2], 1)), 'kl': float(out[1]), 'null_tokens': int(out[3]), 'gamma': gamma,
        'key': {syms[s]: (LMmod.ALPHA[key[s]] if key[s] < A else NULL) for s in range(K)},
        'plain': LMmod.decode(plain),
        'restart_F': [float(r[0]) for r in res],
        'restart_keys': [r[1] for r in res],
        'agreement_top2': float(np.mean([(res[0][1][ct[ct >= 0]] == r[1][ct[ct >= 0]]).mean() for r in res[1:4]])) if len(res) > 1 else 1.0,
        'symbols': syms,
        'ref': m.ref,
    }


def apply_key(tokens, key, unknown='?'):
    """Apply a symbol->letter key to tokens; '|' stays a break, nulls are dropped."""
    return ''.join('|' if t == '|' else ('' if key.get(t) == NULL else key.get(t, unknown)) for t in tokens)

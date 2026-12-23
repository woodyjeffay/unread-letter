"""The attack protocol, with its controls.

A substitution solver always finds something that scores better than noise, so every result is
compared with what the same search achieves on material that cannot contain a message:

  1. language scan   solve the ciphertext under every language model
  2. shuffle control the same tokens in a random order (same symbol frequencies, no language),
                     solved with the same budget in the same language
  3. held-out test   solve on the first 75% of the text only, freeze the key, read the last 25%
  4. consistency     how often independent restarts agree on the letter of each token

Scores are mean log-probability per letter (nats) under the language model; genuine period text
scores about -1.6 to -1.9 (see corpora/cache/*.json, 'held_per_char').
"""
import json
import time

import numpy as np

from . import lm as L
from .anneal import solve, symbolize


def read_ct(path):
    toks = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        # a line holding only '|' marks a break (cleartext or a gap); ordinary line ends are not
        # breaks, because words run on across manuscript lines
        toks.extend(['|'] if line == '|' else line.split())
    return toks


def shuffled(tokens, seed):
    rng = np.random.default_rng(seed)
    body = [t for t in tokens if t != '|']
    return list(rng.permutation(body))


def per_char_with_key(tokens, key, lang):
    """Score a decryption made with a frozen key; symbols the key lacks become breaks."""
    m = L.load(lang)
    x = np.array([L.IDX[key[t]] if (t != '|' and t in key) else -1 for t in tokens
                  if not (t != '|' and key.get(t) == '-')], dtype=np.int32)   # nulls dropped, unknowns break
    s = m.scores(x)
    cover = float(np.mean([t in key for t in tokens if t != '|'])) if tokens else 0.0
    return (float(s.mean()) if len(s) else float('nan')), cover


def lang_scan(tokens, langs=None, restarts=8, seed=0):
    langs = langs or L.LANGS
    rows = []
    for lg in langs:
        r = solve(tokens, lg, restarts=restarts, seed=seed)
        c = solve(shuffled(tokens, seed + 99), lg, restarts=restarts, seed=seed + 7)
        rows.append({'lang': lg, 'per_char': r['per_char'], 'shuffle_per_char': c['per_char'],
                     'margin': r['per_char'] - c['per_char'], 'ref': r['ref']['held_per_char'],
                     'plain_head': r['plain'][:80]})
    rows.sort(key=lambda d: -d['margin'])
    return rows


def heldout(tokens, lang, frac=0.75, restarts=16, seed=0, n_controls=3):
    """Key from the first part only, applied to the rest. Controls: keys from shuffled first parts."""
    body_idx = [i for i, t in enumerate(tokens) if t != '|']
    cut_at = body_idx[int(len(body_idx) * frac)]
    train, test = tokens[:cut_at], tokens[cut_at:]
    r = solve(train, lang, restarts=restarts, seed=seed)
    pc, cover = per_char_with_key(test, r['key'], lang)
    ctrl = []
    for k in range(n_controls):
        rc = solve(shuffled(train, seed + 500 + k), lang, restarts=restarts, seed=seed + 300 + k)
        ctrl.append(per_char_with_key(test, rc['key'], lang)[0])
    return {'train_per_char': r['per_char'], 'test_per_char': pc, 'test_cover': cover,
            'control_test_per_char': ctrl, 'test_plain': ''.join('|' if t == '|' else r['key'].get(t, '?') for t in test),
            'n_train': sum(t != '|' for t in train), 'n_test': sum(t != '|' for t in test)}


def full(tokens, langs=None, restarts=16, n_shuffles=5, seed=0, log=print):
    """Everything: scan, final solve in the best language, shuffle distribution, held-out test."""
    t0 = time.time()
    scan = lang_scan(tokens, langs, restarts=8, seed=seed)
    log(f'  scan: ' + ', '.join(f"{d['lang']} {d['per_char']:.2f}/{d['shuffle_per_char']:.2f}" for d in scan))
    best = scan[0]['lang']
    final = solve(tokens, best, restarts=restarts, seed=seed + 1)
    shuf = [solve(shuffled(tokens, seed + 10 + k), best, restarts=restarts, seed=seed + 20 + k)['per_char']
            for k in range(n_shuffles)]
    ho = heldout(tokens, best, restarts=restarts, seed=seed + 2)
    # restart agreement per token: share of restarts giving the same letter as the best key
    ct, syms = symbolize(tokens)
    keys = np.array(final['restart_keys'])
    valid = ct >= 0
    letters = keys[:, ct[valid]]
    agree = (letters == letters[0]).mean(0)
    return {
        'lang': best, 'scan': scan, 'final': {k: v for k, v in final.items() if k not in ('restart_keys',)},
        'shuffle_per_char': shuf, 'heldout': ho,
        'token_agreement': agree.tolist(), 'mean_agreement': float(agree.mean()),
        'seconds': time.time() - t0,
    }


def verdict(res):
    """Plain-language summary of the evidence. A reading is never called solved by this function."""
    f, ho = res['final'], res['heldout']
    gap_shuffle = f['per_char'] - max(res['shuffle_per_char'])
    gap_ref = f['per_char'] - f['ref']['held_per_char']
    ho_gap = ho['test_per_char'] - max(ho['control_test_per_char']) if ho['control_test_per_char'] else float('nan')
    second = res['scan'][1] if len(res['scan']) > 1 else None
    lines = [
        f"best language {res['lang']} (margin over shuffle {res['scan'][0]['margin']:.2f}; next {second['lang']} {second['margin']:.2f})" if second else '',
        f"score {f['per_char']:.2f} vs genuine text {f['ref']['held_per_char']:.2f} (gap {gap_ref:.2f}) and best shuffled control {max(res['shuffle_per_char']):.2f} (gap {gap_shuffle:.2f})",
        f"held-out 25%: {ho['test_per_char']:.2f} with frozen key vs control keys {max(ho['control_test_per_char']):.2f} (gap {ho_gap:.2f}), coverage {ho['test_cover']:.2f}",
        f"restart agreement {res['mean_agreement']:.2f}",
    ]
    strong = gap_shuffle > 0.8 and ho_gap > 0.8 and gap_ref > -0.6
    weak = gap_shuffle > 0.3 and ho_gap > 0.3
    level = 'consistent with language (needs a human reader)' if strong else ('weak signal' if weak else 'no signal beyond controls')
    return level, [x for x in lines if x], {'gap_shuffle': gap_shuffle, 'gap_ref': gap_ref, 'heldout_gap': ho_gap}


def dump(obj, path):
    json.dump(obj, open(path, 'w'), indent=1, ensure_ascii=False, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))

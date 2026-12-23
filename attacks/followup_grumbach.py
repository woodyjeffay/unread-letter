"""Follow-up checks on grumbach1553_f304r after its first attempt gave a weak signal in German.

    python3 attacks/followup_grumbach.py

1. Deeper unguided search in German (64 restarts x 5 rounds) on the same tokens.
2. Held-out test with the FIRST quarter held back instead of the last.
3. Word test: the letter's own word divisions (never shown to the solver) cut the decryption into
   words; we count how many letters fall in words found in the German corpus vocabulary, and compare
   with the same count for keys whose values are randomly permuted (200 controls).
4. Agreement with the 14-value hand-crib core published on cyphersolver (targets/grumbach1564/NOTES.md),
   which the search never saw.
Appends one entry to attacks/LOG.md.
"""
import json, os, re, sys, collections
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from solver import analyze, lm as L
from solver.anneal import solve
from attacks.run import raw, flat, VARIANTS, commit

CID = 'grumbach1553_f304r'
CRIB = dict(zip('6 S G V P 8 Z L 3 Y H T F C'.split(), 'u n d e m a a c h s k t r p'.split()))


def words_of(key):
    """Decrypt with word divisions; code numbers and special signs end a word."""
    words, cur = [], ''
    for t in flat(raw(CID)):
        t = t[:-1] if t.endswith('?') and len(t) > 1 else t
        if t in ('/', '|') or (t.isdigit() and len(t) == 2) or t.startswith('['):
            if cur:
                words.append(cur)
            cur = ''
            continue
        v = key.get(t, '?')
        cur += '' if v == '-' else v
    if cur:
        words.append(cur)
    return words


def vocab():
    txt = open(os.path.join(ROOT, 'corpora', 'raw', 'de.txt'), encoding='utf-8', errors='ignore').read()
    c = collections.Counter(L.norm(w) for w in re.findall(r'[^\W\d_]+', txt))
    return {w for w, n in c.items() if n >= 3 and len(w) >= 2}


def word_cover(key, V):
    ws = words_of(key)
    tot = sum(len(w) for w in ws)
    hit = sum(len(w) for w in ws if len(w) >= 2 and w in V)
    return hit / tot, ws


def recut_cover(ws, V, rng):
    """Same decrypted letters, cut at a random order of the same word lengths."""
    stream = ''.join(ws)
    lens = rng.permutation([len(w) for w in ws])
    out, i = [], 0
    for n in lens:
        out.append(stream[i:i + n]); i += n
    tot = sum(len(w) for w in out)
    return sum(len(w) for w in out if len(w) >= 2 and w in V) / tot


def main():
    toks = VARIANTS[CID]['codes_break'](raw(CID))
    first = json.load(open(os.path.join(ROOT, 'runs', 'attacks', f'{CID}__codes_break.json')))
    deep = solve(toks, 'de', restarts=64, rounds=5, seed=101)
    # held-out: first quarter held back (reverse the token order trick: key from last 75%)
    body = [i for i, t in enumerate(toks) if t != '|']
    cut = body[len(body) // 4]
    test, train = toks[:cut], toks[cut:]
    r = solve(train, 'de', restarts=32, seed=202)
    pc, cover = analyze.per_char_with_key(test, r['key'], 'de')
    ctrl = []
    for k in range(3):
        rc = solve(analyze.shuffled(train, 900 + k), 'de', restarts=32, seed=300 + k)
        ctrl.append(analyze.per_char_with_key(test, rc['key'], 'de')[0])
    V = vocab()
    rng = np.random.default_rng(7)
    out = {}
    for name, key in (('first attempt', first['final']['key']), ('deep search', deep['key'])):
        cov, ws = word_cover(key, V)
        vals = list(key.values())
        ctl = []
        for _ in range(200):
            perm = rng.permutation(vals)
            ctl.append(word_cover(dict(zip(key.keys(), perm)), V)[0])
        recut = [recut_cover(ws, V, rng) for _ in range(200)]
        crib_agree = sum(key.get(s) == v for s, v in CRIB.items())
        out[name] = {'per_char': analyze.per_char_with_key(toks, key, 'de')[0], 'word_cover': cov,
                     'control_max': max(ctl), 'control_mean': float(np.mean(ctl)),
                     'recut_max': max(recut), 'recut_mean': float(np.mean(recut)),
                     'crib_agree': crib_agree, 'words': ' '.join(ws)}
    res = {'case': CID, 'solver_commit': commit(), 'deep_F': deep['F'], 'first_F': first['final']['F'],
           'deep_per_char': deep['per_char'], 'deep_key': deep['key'], 'deep_agreement_top2': deep['agreement_top2'],
           'heldout_first_quarter': {'test_per_char': pc, 'cover': cover, 'controls': ctrl}, 'keys': out}
    analyze.dump(res, os.path.join(ROOT, 'runs', 'attacks', f'{CID}__followup.json'))
    lines = [f"\n## {CID} / follow-up checks (solver {res['solver_commit']})", '',
             f"- deeper search (64 restarts x 5 rounds): {deep['per_char']:.2f} per letter, objective {deep['F']:.1f} "
             f"vs {first['final']['F']:.1f} in the first attempt",
             f"- first quarter held back: {pc:.2f} with the frozen key vs control keys {max(ctrl):.2f} "
             f"(gap {pc - max(ctrl):.2f})"]
    for name, o in out.items():
        lines.append(f"- {name}: {100 * o['word_cover']:.0f}% of letters fall in German corpus words when cut at the "
                     f"letter's own word divisions; 200 permuted keys reach at most {100 * o['control_max']:.0f}% "
                     f"(mean {100 * o['control_mean']:.0f}%); the same letters cut at shuffled word lengths reach at most "
                     f"{100 * o['recut_max']:.0f}% (mean {100 * o['recut_mean']:.0f}%). Agrees with {o['crib_agree']} of the 14 hand-crib values.")
        lines.append(f"  words: `{o['words'][:300]}`")
    lines.append('')
    with open(os.path.join(ROOT, 'attacks', 'LOG.md'), 'a') as f:
        f.write('\n'.join(lines))
    print('\n'.join(lines))


if __name__ == '__main__':
    main()

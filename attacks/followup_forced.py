"""Forced-language deep search for one attack variant (used when the scan's best language makes no
historical sense). Appends to attacks/LOG.md.

    python3 attacks/followup_forced.py sforza1597_R5420 slash_drop it
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from solver import analyze
from solver.anneal import solve
from attacks.run import raw, VARIANTS, commit

cid, variant, lang = sys.argv[1:4]
toks = VARIANTS[cid][variant](raw(cid))
r = solve(toks, lang, restarts=64, rounds=5, seed=404)
shuf = [solve(analyze.shuffled(toks, 70 + k), lang, restarts=32, seed=80 + k)['per_char'] for k in range(3)]
ho = analyze.heldout(toks, lang, restarts=32, seed=405, n_controls=3)
res = {'case': cid, 'variant': variant, 'lang': lang, 'final': {k: v for k, v in r.items() if k != 'restart_keys'},
       'shuffle_per_char': shuf, 'heldout': ho, 'solver_commit': commit()}
analyze.dump(res, os.path.join(ROOT, 'runs', 'attacks', f'{cid}__{variant}__forced_{lang}.json'))
lines = [f"\n## {cid} / {variant}, forced {lang}, 64 restarts x 5 rounds (solver {res['solver_commit']})", '',
         f"- score {r['per_char']:.2f} vs genuine text {r['ref']['held_per_char']:.2f}; shuffled controls up to {max(shuf):.2f}",
         f"- held-out 25%: {ho['test_per_char']:.2f} vs control keys {max(ho['control_test_per_char']):.2f}",
         f"- restart agreement (top two) {r['agreement_top2']:.2f}",
         f"- start of reading: `{r['plain'][:120]}`", '']
open(os.path.join(ROOT, 'attacks', 'LOG.md'), 'a').write('\n'.join(lines))
print('\n'.join(lines))

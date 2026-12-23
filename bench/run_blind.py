"""Blind benchmark run. Reads ONLY bench/cases/<id>/ct.txt (never gold.tsv, key.tsv, plaintext.txt
or meta.json) and writes the solver's output to runs/bench/<id>.json. Scoring is a separate step
(bench/score.py), run after every case has been solved with the frozen solver.

    python3 bench/run_blind.py            # all cases in bench/cases/INDEX.json order
    python3 bench/run_blind.py ewsum1535  # one case
"""
import json, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from solver import analyze, lm as L
from solver.anneal import solve

CASES = os.path.join(ROOT, 'bench', 'cases')
OUT = os.path.join(ROOT, 'runs', 'bench')


def commit():
    try:
        sha = subprocess.check_output(['git', '-C', ROOT, 'rev-parse', 'HEAD'], text=True).strip()
        dirty = subprocess.call(['git', '-C', ROOT, 'diff', '--quiet', '--', 'solver']) != 0
        return sha + ('-dirty' if dirty else '')
    except Exception:
        return 'unknown'


def run(case):
    toks = analyze.read_ct(os.path.join(CASES, case, 'ct.txt'))   # the only file read from the case
    t = time.time()
    scan = analyze.lang_scan(toks, restarts=8, seed=11)
    lang = scan[0]['lang']
    final = solve(toks, lang, restarts=16, seed=12)
    shuf = [solve(analyze.shuffled(toks, 40 + k), lang, restarts=16, seed=50 + k)['per_char'] for k in range(3)]
    ho = analyze.heldout(toks, lang, restarts=16, seed=13, n_controls=2)
    res = {'case': case, 'solver_commit': commit(), 'lang': lang, 'scan': scan,
           'key': final['key'], 'per_char': final['per_char'], 'plain': final['plain'],
           'shuffle_per_char': shuf, 'heldout': ho, 'agreement_top2': final['agreement_top2'],
           'restart_F': final['restart_F'], 'ref': final['ref'], 'seconds': time.time() - t,
           'n_tokens': sum(x != '|' for x in toks), 'K': final['K']}
    # second run with each language forced, so we can separate "wrong language" from "search failed"
    res['per_lang_keys'] = {d['lang']: None for d in scan}
    analyze.dump(res, os.path.join(OUT, f'{case}.json'))
    print(f"{case}: lang={lang} pc={final['per_char']:.2f} shuffle={max(shuf):.2f} heldout={ho['test_per_char']:.2f}/{max(ho['control_test_per_char']):.2f} {time.time()-t:.0f}s", flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    ids = sys.argv[1:] or json.load(open(os.path.join(CASES, 'INDEX.json')))
    if isinstance(ids, dict):
        ids = ids.get('cases', list(ids))
    for c in ids:
        run(c if isinstance(c, str) else c['id'])

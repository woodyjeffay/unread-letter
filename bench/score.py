"""Score blind runs against the hidden ground truth. Run only after run_blind.py has finished.

Symbol accuracy = share of ciphertext tokens whose letter in the solver's key equals the letter
the historical key or contemporary decipherment gives. Counted over tokens the ground truth marks
as letters and sure. Nulls, syllables and word codes are reported separately: a pure letter solver
cannot get them right, so they set a ceiling on whole-text accuracy.
"""
import csv, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from solver import lm as L
from solver.analyze import read_ct


def load_gold(case):
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'bench', 'cases', case, 'gold.tsv'), encoding='utf-8'), delimiter='\t'))
    return rows


def score_case(case, run):
    gold = load_gold(case)
    toks = [t for t in read_ct(os.path.join(ROOT, 'bench', 'cases', case, 'ct.txt')) if t != '|']
    assert len(toks) == len(gold), (case, len(toks), len(gold))
    key = run['key']
    n = ok = n_all = ok_all = 0
    kinds = {}
    errors = {}
    for t, g in zip(toks, gold):
        assert t == g['token'], (case, t, g['token'])
        kinds[g['kind']] = kinds.get(g['kind'], 0) + 1
        v = L.norm(g['value'] or '')
        got = key.get(t, '?')
        if g['kind'] == 'letter' and len(v) == 1:
            n_all += 1; ok_all += (got == v)
            if g['sure'] == '1':
                n += 1; ok += (got == v)
                if got != v:
                    errors[f'{v}->{got}'] = errors.get(f'{v}->{got}', 0) + 1
    meta = json.load(open(os.path.join(ROOT, 'bench', 'cases', case, 'meta.json')))
    return {'case': case, 'language': meta.get('language'), 'lang_picked': run['lang'],
            'tokens': len(toks), 'symbols': run['K'], 'letter_tokens_sure': n,
            'accuracy': ok / n if n else None, 'accuracy_all_letters': ok_all / n_all if n_all else None,
            'non_letter_share': 1 - n_all / len(toks), 'kinds': kinds,
            'top_errors': sorted(errors.items(), key=lambda kv: -kv[1])[:6],
            'per_char': run['per_char'], 'shuffle_best': max(run['shuffle_per_char']),
            'heldout': run['heldout']['test_per_char'], 'heldout_control': max(run['heldout']['control_test_per_char']),
            'solver_commit': run['solver_commit'], 'system': meta.get('system'), 'date': meta.get('date'), 'title': meta.get('title')}


if __name__ == '__main__':
    sub = sys.argv[1] if len(sys.argv) > 1 else 'bench'
    out = []
    for f in sorted(os.listdir(os.path.join(ROOT, 'runs', sub))):
        if f.endswith('.json'):
            run = json.load(open(os.path.join(ROOT, 'runs', sub, f)))
            out.append(score_case(run['case'], run))
    for r in out:
        print(f"{r['case']:24s} {r['language']}/{r['lang_picked']} tok={r['tokens']:5d} K={r['symbols']:3d} acc={r['accuracy'] if r['accuracy'] is None else round(r['accuracy'],3)} nonletter={r['non_letter_share']:.2f} pc={r['per_char']:.2f} shuf={r['shuffle_best']:.2f} ho={r['heldout']:.2f}/{r['heldout_control']:.2f}")
    json.dump(out, open(os.path.join(ROOT, 'runs', f'{sub}_scores.json'), 'w'), indent=1, ensure_ascii=False)

"""Build site/data.json from the recorded runs. Nothing here changes a result: it reads
runs/bench_scores.json, runs/bench/*.json, runs/attacks/*.json and attacks/letters.json, and records
one traced search per replay (a single restart, so the page can show the key changing).

    python3 tools/build_site.py --test birago1448 --unsolved capilupi1546_X__slash_drop
"""
import argparse, csv, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from solver import analyze, lm as L
from solver.anneal import trace_run

LANG_NAME = {'it': 'Italian', 'fr': 'French', 'es': 'Spanish', 'la': 'Latin', 'de': 'German', 'en': 'English',
             'nl': 'Dutch', 'pt': 'Portuguese', 'ca': 'Catalan', 'nds': 'Low German'}
FROZEN = '7ac0122'
SHOW = 260          # cipher signs shown on the worksheet


def j(p):
    return json.load(open(os.path.join(ROOT, p), encoding='utf-8'))


def frame_scores(tokens, syms, frames, lang):
    out = []
    for f in frames:
        key = dict(zip(syms, f))
        out.append(round(analyze.per_char_with_key(tokens, key, lang)[0], 3))
    return out


def thin(frames, keep=90):
    """Keep the snapshots where the key changed (the search settles early, so most later snapshots
    repeat), then take at most `keep` of them, evenly spaced, always including the last."""
    d = [frames[0]] + [f for a, f in zip(frames, frames[1:]) if f != a]
    if len(d) <= keep:
        return d
    idx = sorted({round(i * (len(d) - 1) / (keep - 1)) for i in range(keep)})
    return [d[i] for i in idx]


def best_trace(tokens, lang, target_pc, seeds=range(1, 9)):
    """Trace single restarts until one ends within 0.03 of the full solver's score."""
    best = None
    for s in seeds:
        tr = trace_run(tokens, lang, frames=600, seed=s)
        tr['frames'] = thin(tr['frames'])
        pc = analyze.per_char_with_key(tokens, tr['final_key'], lang)[0]
        if best is None or pc > best[0]:
            best = (pc, s, tr)
        if pc >= target_pc - 0.03:
            break
    return best


def display_label(t):
    return str(int(t[1:])) if len(t) > 1 and t[0] == 's' and t[1:].isdigit() else t


def replay_test(case, scores, letters):
    run = j(f'runs/bench/{case}.json')
    meta = j(f'bench/cases/{case}/meta.json')
    toks = analyze.read_ct(os.path.join(ROOT, 'bench', 'cases', case, 'ct.txt'))
    gold_rows = list(csv.DictReader(open(os.path.join(ROOT, 'bench', 'cases', case, 'gold.tsv'), encoding='utf-8'), delimiter='\t'))
    lang = run['lang']
    pc, seed, tr = best_trace(toks, lang, run['per_char'])
    syms = tr['symbols']
    sidx = {s: i for i, s in enumerate(syms)}
    gold, gi = [], 0
    shown = toks[:SHOW + toks[:SHOW].count('|')]
    for t in shown:
        if t == '|':
            gold.append(None); continue
        g = gold_rows[gi]; gi += 1
        v = L.norm(g['value'] or '')
        gold.append(v if (g['kind'] == 'letter' and len(v) == 1 and g['sure'] == '1') else None)
    final = tr['final_key']
    n = ok = 0
    gi = 0
    for t in toks:
        if t == '|':
            continue
        g = gold_rows[gi]; gi += 1
        v = L.norm(g['value'] or '')
        if g['kind'] == 'letter' and len(v) == 1 and g['sure'] == '1':
            n += 1; ok += final.get(t) == v
    sc = next(s for s in scores if s['case'] == case)
    return {
        'title': f"{meta['title']}, {meta['date']}",
        'subtitle': f"{sc['tokens']} cipher signs, {sc['symbols']} different ones. The first {SHOW} are shown. "
                    + letters.get('_test_answer', {}).get(case, ''),
        'tokens': [display_label(t) if t != '|' else '|' for t in shown],
        'index': [sidx.get(t, 0) if t != '|' else -1 for t in shown],
        'frames': tr['frames'], 'scores': frame_scores(toks, syms, tr['frames'], lang),
        'gold': gold, 'shuffle': max(run['shuffle_per_char']), 'real': run['ref']['held_per_char'],
        'langName': LANG_NAME.get(lang, lang),
        'result': (f"This search ended with <strong>{100 * ok / n:.1f}%</strong> of signs read correctly. "
                   f"The full solver, with all its restarts, scored {100 * sc['accuracy']:.1f}% on this letter. "
                   f"Use Mark errors to see where it went wrong."),
        'trace_seed': seed,
    }


def replay_unsolved(cid, variant, letters):
    res = j(f'runs/attacks/{cid}__{variant}.json')
    toks = res['tokens']
    lang = res['lang']
    pc, seed, tr = best_trace(toks, lang, res['final']['per_char'])
    syms = tr['symbols']
    sidx = {s: i for i, s in enumerate(syms)}
    shown = toks[:SHOW + toks[:SHOW].count('|')]
    u = letters[cid]
    return {
        'title': f"{u['title']}, {u['date']}",
        'subtitle': f"{res['n_tokens']} cipher signs, {res['K']} different ones. The first {SHOW} are shown. "
                    f"No one has a key for this letter.",
        'tokens': shown, 'index': [sidx.get(t, 0) if t != '|' else -1 for t in shown],
        'frames': tr['frames'], 'scores': frame_scores(toks, syms, tr['frames'], lang),
        'gold': None, 'shuffle': max(res['shuffle_per_char']), 'real': res['final']['ref']['held_per_char'],
        'langName': LANG_NAME.get(lang, lang),
        'result': u['replay_result'],
        'trace_seed': seed,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--test', required=True)
    ap.add_argument('--unsolved', required=True)
    a = ap.parse_args()
    scores = j('runs/bench_scores.json')
    letters = j('attacks/letters.json')
    tests = []
    for s in sorted(scores, key=lambda s: -(s['accuracy'] or 0)):
        m = j(f"bench/cases/{s['case']}/meta.json")
        tests.append({'case': s['case'], 'title': m['title'], 'date': m['date'],
                      'language': LANG_NAME.get(s['language'], s['language']),
                      'lang_picked_name': LANG_NAME.get(s['lang_picked'], s['lang_picked']),
                      'tokens': s['tokens'], 'symbols': s['symbols'], 'accuracy': s['accuracy'],
                      'note': letters['_test_notes'].get(s['case'], '')})
    accs = [s['accuracy'] for s in scores if s['accuracy'] is not None]
    good = sum(a >= 0.9 for a in accs)
    summary = (f"{len(accs)} letters. Median accuracy {100 * sorted(accs)[len(accs) // 2]:.1f}%, "
               f"mean {100 * sum(accs) / len(accs):.1f}%. {good} of {len(accs)} were read at 90% or better; "
               f"failures are marked with a red rule.")
    allc = j('bench/cases/INDEX.json')['cases']
    pending = [c for c in allc if c not in {s['case'] for s in scores}]
    if pending:
        summary = (f"{len(accs)} of {len(allc)} letters scored so far; {', '.join(pending)} still running with the same "
                   f"frozen solver. ") + summary
    unsolved = []
    for cid in letters['_order']:
        u = letters[cid]
        atts = []
        for v in u['variants']:
            p = os.path.join(ROOT, 'runs', 'attacks', f'{cid}__{v}.json')
            if not os.path.exists(p):
                continue
            r = json.load(open(p, encoding='utf-8'))
            atts.append({'variant': v.replace('_', ' '), 'description': u['variants'][v],
                         'verdict': r['verdict'][0].upper() + r['verdict'][1:], 'lines': r['verdict_lines'],
                         'head': r['final']['plain'][:90]})
        atts += u.get('extra_attempts', [])
        unsolved.append({'title': u['title'], 'meta': u['meta'], 'summary': u['summary'], 'prior': u['prior'],
                         'attempts': atts, 'image': u.get('image')})
    sha = subprocess.check_output(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'], text=True).strip()
    data = {
        'replays': {'test': replay_test(a.test, scores, letters), 'unsolved': replay_unsolved(*a.unsolved.split('__'), letters)},
        'tests': tests, 'tests_summary': summary, 'unsolved': unsolved,
        'footer': (f"The solver was frozen at commit {FROZEN} before any test answer was opened, and its code has not "
                   f"changed since. Page data built at commit {sha}."),
        'image_credits': letters.get('_image_credits', ''),
    }
    for k in ('test', 'unsolved'):
        img = letters.get('_images', {}).get(k)
        if img:
            data['replays'][k]['image'] = img
    json.dump(data, open(os.path.join(ROOT, 'site', 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('wrote site/data.json', os.path.getsize(os.path.join(ROOT, 'site', 'data.json')), 'bytes')


if __name__ == '__main__':
    main()

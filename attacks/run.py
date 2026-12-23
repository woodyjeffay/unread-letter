"""Attack one unsolved letter with the full protocol and record the attempt.

    python3 attacks/run.py capilupi1546_X slash_drop
    python3 attacks/run.py --list

Each attempt = one tokenisation variant of data/unsolved/<id>/ct.txt, run through solver.analyze.full:
language scan with a shuffled control per language, final solve in the best language, five shuffled
controls, a 25% held-out section read with a key frozen on the other 75%, and restart agreement.
The result goes to runs/attacks/<id>__<variant>.json and one entry is appended to attacks/LOG.md,
whatever the outcome.
"""
import json, os, re, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from solver import analyze

OUT = os.path.join(ROOT, 'runs', 'attacks')
LOG = os.path.join(ROOT, 'attacks', 'LOG.md')


def raw(cid):
    """Tokens as written, line structure kept: list of lines, '|' lines are breaks."""
    return [l.split() if l.strip() != '|' else ['|']
            for l in open(os.path.join(ROOT, 'data', 'unsolved', cid, 'ct.txt'), encoding='utf-8') if l.strip()]


def flat(lines):
    return [t for l in lines for t in l]


def base(toks, slash='drop', doubt='strip', unknown='break'):
    """Common clean-up. slash: '/' word dividers dropped or made breaks. doubt: 'x?' read as 'x'
    (strip) or kept as its own symbol (keep). unknown: '?' and blots become breaks."""
    out = []
    for t in toks:
        if t == '/':
            if slash == 'break':
                out.append('|')
            continue
        if t in ('?', '??', '#', '[…]'):
            out.append('|' if unknown == 'break' else t)
            continue
        if doubt == 'strip' and t.endswith('?') and len(t) > 1:
            t = t[:-1]
        out.append(t)
    return out


def digits_pairs(toks, offset):
    """Birago: join the digit stream into two-digit groups; non-digit signs and marks break runs."""
    out, run = [], []

    def flush():
        s = ''.join(run)[offset:] if run else ''
        out.extend(s[i:i + 2] for i in range(0, len(s) - 1, 2))
        run.clear()
    for t in toks:
        d = re.sub(r'[^0-9]', '', t)
        if t.isdigit() or (d and len(d) == 1 and t[0].isdigit()):
            run.append(d)
        else:
            flush()
            out.append('|')
    flush()
    return out


def digits_prefix(toks, prefixes='1'):
    """Birago: variable-length figures. A digit in `prefixes` opens a two-digit figure with the next
    digit (the rule Desenclos and Lasry found for a 1592 Nevers digit cipher); others stand alone.
    Marks on digits are dropped; letters and the wavy sign break the stream."""
    out, i = [], 0
    ds = []
    for t in toks:
        d = re.sub(r'[^0-9]', '', t)
        ds.append(d if (t[0].isdigit() and len(d) == 1) else '|')
    while i < len(ds):
        d = ds[i]
        if d in prefixes and i + 1 < len(ds) and ds[i + 1] != '|':
            out.append(d + ds[i + 1]); i += 2
        else:
            out.append(d); i += 1
    return out


# Capilupi system X: the two-digit codes of the layout proposed on cyphersolver (23 Dec 2026,
# targets/capilupi1546/system_x_2312/key_proposed.txt). Only WHICH digit pairs are codes is taken
# from it; the letter values are searched from scratch here.
CAPX_CODES = {'05', '06', '11', '17', '18', '19', '40', '41', '44', '45', '46', '48', '49', '55', '58',
              '61', '64', '65', '77', '99'}


def capx_layout(toks, nulls23):
    out, i = [], 0
    toks = base(toks)
    while i < len(toks):
        t = toks[i]
        if nulls23 and t[0] in '23':
            i += 1; continue
        if t.isdigit() and i + 1 < len(toks) and toks[i + 1].isdigit() and t + toks[i + 1] in CAPX_CODES:
            out.append(t + toks[i + 1]); i += 2; continue
        out.append(t); i += 1
    return out


def grumbach(toks, codes):
    out = []
    for t in base(toks):
        if t.isdigit() and len(t) == 2:      # two-digit code numbers stand for words
            out.append('|' if codes == 'break' else t)
        elif t.startswith('['):              # special signs
            out.append('|')
        else:
            out.append(t)
    return out


VARIANTS = {
    'capilupi1546_X': {
        'slash_drop': lambda l: base(flat(l)),
        'slash_break': lambda l: base(flat(l), slash='break'),
        'doubt_keep': lambda l: base(flat(l), doubt='keep'),
        'layout_2and3_null': lambda l: capx_layout(flat(l), True),
        'layout_keep_2and3': lambda l: capx_layout(flat(l), False),
    },
    'sforza1597_R5420': {
        'slash_drop': lambda l: base(flat(l)),
        'slash_break': lambda l: base(flat(l), slash='break'),
    },
    'sforza1597_R5441': {
        'slash_drop': lambda l: base(flat(l)),
    },
    'birago1571': {
        'single_signs': lambda l: base(flat(l)),
        'single_no_letters': lambda l: [t for t in base(flat(l)) if not t.isalpha()],
        'pairs_offset0': lambda l: digits_pairs(flat(l), 0),
        'pairs_offset1': lambda l: digits_pairs(flat(l), 1),
        'one_opens_pair': lambda l: digits_prefix(flat(l), '1'),
        'one_two_open_pair': lambda l: digits_prefix(flat(l), '12'),
    },
    'grumbach1553_f304r': {
        'codes_break': lambda l: grumbach(flat(l), 'break'),
        'codes_symbols': lambda l: grumbach(flat(l), 'keep'),
    },
}


def commit():
    try:
        sha = subprocess.check_output(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'], text=True).strip()
        dirty = subprocess.call(['git', '-C', ROOT, 'diff', '--quiet', '--', 'solver']) != 0
        return sha + ('-dirty' if dirty else '')
    except Exception:
        return 'unknown'


def attempt(cid, variant, seed=0):
    toks = VARIANTS[cid][variant](raw(cid))
    n = sum(t != '|' for t in toks)
    K = len({t for t in toks if t != '|'})
    t0 = time.time()
    res = analyze.full(toks, seed=seed, log=lambda s: print(s, flush=True))
    level, lines, gaps = analyze.verdict(res)
    res.update({'case': cid, 'variant': variant, 'solver_commit': commit(), 'n_tokens': n, 'K': K,
                'verdict': level, 'verdict_lines': lines, 'gaps': gaps, 'tokens': toks,
                'started': time.strftime('%Y-%m-%d %H:%M', time.localtime(t0))})
    os.makedirs(OUT, exist_ok=True)
    analyze.dump(res, os.path.join(OUT, f'{cid}__{variant}.json'))
    entry = [f"\n## {cid} / {variant}  ({res['started']}, solver {res['solver_commit']})", '',
             f"{n} tokens, {K} symbols. Verdict: **{level}**.", '']
    entry += [f'- {x}' for x in lines]
    entry += ['- language scan (real / shuffled): ' + ', '.join(
        f"{d['lang']} {d['per_char']:.2f}/{d['shuffle_per_char']:.2f}" for d in res['scan'])]
    entry += [f"- start of best reading ({res['lang']}): `{res['final']['plain'][:120]}`",
              f"- run time {res['seconds'] / 60:.0f} min", '']
    with open(LOG, 'a') as f:
        f.write('\n'.join(entry))
    print('\n'.join(entry), flush=True)
    return res


if __name__ == '__main__':
    if sys.argv[1:] == ['--list']:
        for c, v in VARIANTS.items():
            print(c, list(v))
    else:
        cid, variants = sys.argv[1], sys.argv[2:] or list(VARIANTS[sys.argv[1]])
        for v in variants:
            attempt(cid, v)

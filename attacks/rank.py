"""Rank the unsolved candidates by likely solvability, with a fixed, stated formula.

    python3 attacks/rank.py      # writes attacks/RANKING.md

score = log2(tokens per symbol)          statistics: how often each symbol is seen
      + language    (high 1, med 0.5, low 0)
      + transcription (human or two readers checked on images 1, one AI reader 0.5,
                       preliminary 0.25, no images 0)
      - 1 if the tokenisation itself is unknown
      - 0.5 if more than 2% of slots are illegible
Letters whose key is already in hand or claimed are verification work, not unread letters, and
are listed but not picked. Letters under the unicity bound (tokens < 2.3 x symbols x 3, a rough
homophonic rule) are flagged.
"""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'data', 'unsolved', 'candidates.json')))

LANG = {'high': 1.0, 'med': 0.5, 'low': 0.0}


def transcription(s):
    s = s.lower()
    if s.startswith('no'):
        return 0.0
    if 'preliminary' in s or 'first pass' in s:
        return 0.25
    if '1 reader' in s or 'ai only' in s or 'ai, 1' in s or 'ai-assisted' in s or '17th-c copy' in s:
        return 0.5
    return 1.0


rows = []
for c in d['candidates']:
    t, k = c['n_tokens'], c['n_distinct']
    s = math.log2(t / k) + LANG[c['language_confidence']] + transcription(c['transcription_checked'])
    notes = []
    if c['id'] == 'birago1571':
        s -= 1; notes.append('tokenisation unknown')
    if (c.get('n_unknown_slots') or 0) > 0.02 * t:
        s -= 0.5; notes.append('many illegible slots')
    if t < 2.3 * k * 3:
        notes.append('near or below unicity')
    keyed = 'KEY' in c['status']
    if keyed:
        notes.append('key already in hand: verification, not picked')
    rows.append((s, c, keyed, notes))
rows.sort(key=lambda r: -r[0])

picked = [r[1]['id'] for r in rows if not r[2]][:5]
out = ['# Ranking of unsolved candidates', '',
       'Made by `attacks/rank.py` from `data/unsolved/candidates.json`; the formula is in the script.',
       '', 'Picked for attack: ' + ', '.join(f'`{p}`' for p in picked), '',
       '| rank | id | score | tokens | symbols | tokens/symbol | language | transcription | notes |',
       '|---|---|---|---|---|---|---|---|---|']
for i, (s, c, keyed, notes) in enumerate(rows, 1):
    out.append(f"| {i} | {c['id']} | {s:.2f} | {c['n_tokens']} | {c['n_distinct']} | {c['tokens_per_symbol']} | "
               f"{c['probable_language'].split(' (')[0]} ({c['language_confidence']}) | {c['transcription_checked']} | "
               f"{'; '.join(notes)} |")
open(os.path.join(ROOT, 'attacks', 'RANKING.md'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[:20]))

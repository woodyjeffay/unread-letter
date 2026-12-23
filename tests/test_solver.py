import os, re, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from solver import lm as L
from solver.anneal import solve, apply_key
from solver.analyze import read_ct, shuffled, per_char_with_key
from tests.synth import make, accuracy


def test_norm_folds_period_spelling():
    assert L.norm('Jean Vive l’Œuvre, ça!') == 'ieanuiueloeuureca'
    assert L.norm('Straße') == 'strasse'


def test_model_ranks_text_above_noise():
    m = L.load('it')
    assert m.ref['held_per_char'] > m.ref['unigram_shuffle_per_char'] + 1.5 > m.ref['random_per_char'] + 1.5


def test_recovers_synthetic_homophonic_cipher():
    ct, gold = make('fr', 400, 40, seed=7)
    r = solve(ct, 'fr', restarts=8)
    assert accuracy(ct, r['key'], gold) > 0.95


def test_shuffled_ciphertext_scores_lower():
    ct, gold = make('la', 400, 40, seed=8)
    real = solve(ct, 'la', restarts=8)['per_char']
    ctrl = solve(shuffled(ct, 1), 'la', restarts=8)['per_char']
    assert real > ctrl + 0.8


def test_frozen_key_reads_held_out_text():
    ct, gold = make('es', 800, 40, seed=9)
    r = solve(ct[:600], 'es', restarts=8)
    pc, cover = per_char_with_key(ct[600:], r['key'], 'es')
    assert cover > 0.95 and pc > L.load('es').ref['held_per_char'] - 0.6


def test_read_ct_breaks(tmp_path):
    p = tmp_path / 'ct.txt'
    p.write_text('a b c\n|\nd e\n')
    assert read_ct(str(p)) == ['a', 'b', 'c', '|', 'd', 'e']
    assert apply_key(['a', '|', 'b'], {'a': 'x'}) == 'x|?'


def test_blind_runner_never_opens_answers():
    src = open(os.path.join(ROOT, 'bench', 'run_blind.py')).read()
    code = '\n'.join(l for l in src.split('\n') if not l.lstrip().startswith('#') and '"""' not in l)
    body = src.split('"""', 2)[2]
    for name in ('gold', 'key.tsv', 'plaintext', 'meta.json'):
        assert name not in body, name


def test_scoring_counts_only_sure_letters(tmp_path, monkeypatch):
    import bench.score as S
    case = tmp_path / 'bench' / 'cases' / 'toy'
    case.mkdir(parents=True)
    (case / 'ct.txt').write_text('1 2 3 9\n')
    (case / 'gold.tsv').write_text('i\ttoken\tvalue\tkind\tsure\n0\t1\ta\tletter\t1\n1\t2\tb\tletter\t1\n2\t3\tc\tletter\t0\n3\t9\t\tnull\t1\n')
    (case / 'meta.json').write_text('{"language": "it"}')
    monkeypatch.setattr(S, 'ROOT', str(tmp_path))
    run = {'key': {'1': 'a', '2': 'x', '3': 'c', '9': 'e'}, 'lang': 'it', 'K': 4, 'per_char': -2, 'shuffle_per_char': [-4],
           'heldout': {'test_per_char': -2, 'control_test_per_char': [-4]}, 'solver_commit': 'x'}
    r = S.score_case('toy', run)
    assert r['accuracy'] == 0.5 and r['letter_tokens_sure'] == 2 and abs(r['non_letter_share'] - 0.25) < 1e-9

# Solver tuning (synthetic ciphers only)

All tuning used synthetic homophonic ciphers made from the language models' held-out text
(`tests/synth.py`), never the historical benchmark, so the benchmark stays blind.

| setting | tried | chosen | why |
|---|---|---|---|
| start temperature T0 | 4, 10, 20 | 10 | 4 froze early; 20 no better and slower |
| KL weight beta | 0, 1, 3, 6 | 3 | stops the "all e" degenerate keys on short texts |
| iterations | 1x, 2x, 4x of base | 4 x max(200k, 2000K + 300n) | accuracy still rising at 2x |
| restarts x rounds | 16x1, 48x1, 16x3 | 16 restarts, 3 iterated-local-search rounds | 16x1 mean 0.859, 48x1 0.904, 16x3 0.904 on hard small cases (250 letters, 35 symbols) |
| null price gamma | off, 1, 2, 3, 4, 6 | off | with 5% nulls in the cipher: off 0.959, 3 → 0.901, 6 → 0.867 (one failure each) |

Mean accuracy on 12 synthetic texts (it/fr/la/es, 150–600 letters, 20–60 symbols) with the chosen
settings: 0.993 without nulls, 0.959 with 5% nulls.

A failure found while tuning: one "Italian" held-out passage was really French, because the
nunciature reports on the Internet Archive mix languages. The true key scored worse than the found
one, so no amount of search could fix it. The Italian filter was tightened and the held-out set is
now every 20th 10,000-letter block rather than the tail of the corpus.

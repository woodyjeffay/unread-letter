# unread-letter

A codebreaker for historical substitution ciphers. It was tested blind on solved letters first, then
turned on letters that nobody has read. The website shows the solver at work, symbol by symbol, with the
test results and an honest log of the attempts on unsolved letters.

Site: <https://unread-letter.vercel.app>

## What is here

| path | what it is |
|---|---|
| `solver/core.c` | simulated annealing over substitution keys, with incremental n-gram scoring (C, called via ctypes) |
| `solver/lm.py` | character 5-gram models of period text (interpolated Witten-Bell), 24-letter alphabet (i=j, u=v) |
| `solver/anneal.py` | parallel restarts, key tracing for the website |
| `solver/analyze.py` | the attack protocol: language scan, shuffled-ciphertext controls, held-out test, restart agreement |
| `corpora/sources.json` | the public-domain texts behind each language model |
| `bench/` | solved historical ciphers for blind testing: `ct.txt` is all the solver sees; `gold.tsv` is read only by `bench/score.py` |
| `data/unsolved/` | transcriptions of unsolved letters with provenance (`meta.json`) |
| `attacks/` | the attack log and the script that runs it |
| `site/` | the static page |
| `notes/` | the survey, tuning notes and ranking |

## Commands

```bash
python3 tools/fetch_corpora.py          # downloads the corpora into corpora/raw (about 50 MB)
python3 -m solver.lm                    # builds the 5-gram tables into corpora/cache
python3 -m pytest -q tests              # solver and scoring tests
python3 bench/run_blind.py              # blind benchmark: reads only bench/cases/*/ct.txt
python3 bench/score.py                  # scores the blind runs against gold.tsv
python3 attacks/rank.py                 # ranks data/unsolved candidates -> attacks/RANKING.md
python3 attacks/run.py --list           # the tokenisation variants tried per letter
python3 attacks/run.py capilupi1546_X   # one attack; appends to attacks/LOG.md, writes runs/attacks/
python3 tools/build_site.py --test birago1448 --unsolved <id>__<variant>   # builds site/data.json
cd site && python3 -m http.server 8000  # view the page locally
```

Deployment is a static upload of `site/` to Vercel (`vercel deploy --prod` from inside `site/`).

Run times on an 8-core laptop: a few minutes per short letter, up to about an hour for the
7,000-sign test case. The attack protocol for one variant of a 500-sign letter takes 5-15 minutes.

The C core compiles itself on first use (`cc -O3 -shared`), so a C compiler is needed.

## Sources and credit

See `notes/survey.md` for the full survey. In short:

- Solved test letters and several unsolved transcriptions come from **cyphersolver** (Daniel Bourdeau and
  contributors, <https://github.com/dbourdeau/cyphersolver>, MIT licence), pinned at commit `8510d647ed`.
  Each case names the people whose transcription and key it uses.
- Unsolved-letter transcriptions by **Satoshi Tomokiyo** (Cryptiana, <https://cryptiana.web.fc2.com/>).
- The list of ciphers and their metadata draws on **DECODE** (<https://de-crypt.org>), open records only.
- The method follows Lasry (2018) and Kopal (HistoCrypt 2019); the code is new.
- Language-model texts: Project Gutenberg, Internet Archive OCR of pre-1928 editions and The Latin Library,
  following the recipes in cyphersolver's corpus registry.
- Manuscript images on the site: Bibliothèque nationale de France via Gallica (Italien 1585 f. 33;
  Français 3251 f. 119). Gallica allows free non-commercial reuse with the credit
  "Source gallica.bnf.fr / BnF". They are not covered by this repository's licence.
- Transcriptions made only by Satoshi Tomokiyo (four candidates) are not redistributed here; see
  `data/unsolved/CANDIDATES.md`.
- Fonts: Alegreya and Alegreya Sans (SIL Open Font License, `site/fonts/OFL.txt`).

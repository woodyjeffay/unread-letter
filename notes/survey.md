# Stage 1 survey: who reads historical ciphers, and how

Written 23 December 2026. Sources were read on that date.

## Collections of ciphers

- **DECODE** (DECRYPT project, Stockholm/Uppsala and partners), <https://de-crypt.org/decrypt-web/RecordsList>.
  It holds 10,106 records from the 14th century to 1965: ciphertexts, keys, images and some transcriptions.
  Each record has a status (Decrypted, Partially decrypted, Non-decrypted). Many records are open; others say
  "Authentication required" and carry a note that the image is not in the public domain. This project used only
  open pages. Papers: Megyesi, Blomqvist & Pettersson, *The DECODE Database*, HistoCrypt 2019;
  Héder & Megyesi, *The DECODE Database of Historical Ciphers and Keys: Version 2*, HistoCrypt 2022;
  Megyesi et al., *Decryption of historical manuscripts: the DECRYPT project*, Cryptologia 44:6 (2020).
- **Cryptiana** (Satoshi Tomokiyo), <https://cryptiana.web.fc2.com/code/unsolved.htm>: the best-kept list of
  unsolved diplomatic ciphers, with careful transcriptions. Its notices of September–November 2026 show that a
  great many items were solved in autumn 2026, several of them by people working with language-model agents.
  It warns that listed items are "not necessarily ones that have never been deciphered".
- **Cyphersolver** (Daniel Bourdeau and contributors), <https://cyphersolver.com>, code and notes at
  <https://github.com/dbourdeau/cyphersolver> (MIT licence). It runs a catalogue of 8,125 open ciphers
  (as of 23 Dec 2026), a results ledger of about 1,500 attempts with their outcome, and a corpus registry. Its
  published rule for a reading is close to this project's: a key must pass a held-out test and beat matched
  controls. Its "Top 25 unsolved" page is a useful list of traps.
- **Klausis Krypto Kolumne / Cipherbrain** (Klaus Schmeh): unsolved cryptograms and the Encrypted Book List.
- **Elonka Dunin's list** of famous unsolved codes: the famous items (Voynich, Beale, Dorabella...) that this
  project avoids on purpose.

## Methods in the literature

- **Hill climbing and simulated annealing over keys, scored with character n-grams.** This is the standard method
  for simple and homophonic substitution. Lasry's thesis (*A Methodology for the Cryptanalysis of Classical
  Ciphers with Search Metaheuristics*, Kassel 2018) and Kopal (*Cryptanalysis of Homophonic Substitution Ciphers
  Using Simulated Annealing with Fixed Temperature*, HistoCrypt 2019) describe it. AZdecrypt (Jarl Van Eycke;
  FreeBASIC, <https://github.com/doranchak/azdecrypt>) and CrypTool 2 implement it, and AZdecrypt was used on Zodiac Z340.
- **Beam search with high-order n-gram models.** Nuhn, Schamper & Ney (ACL 2013) used a letter 6-gram model and
  beam search on Zodiac 408. Kambhatla, Mansouri Bigvand & Sarkar (EMNLP 2018) added a neural language model.
  Later work (Findings of EACL 2023) cracked several real historical homophonic ciphers.
- **Period language models.** A 2022 Gothenburg thesis and a HistoCrypt paper from Siegen asked whether models
  trained on historical text beat modern ones for period plaintext. Both found the period model helps on
  period text. This project uses period corpora for that reason (see `corpora/sources.json`).
- **Nomenclators and papal ciphers.** Lasry et al., *Deciphering papal ciphers from the 16th to the 18th
  Century*, Cryptologia (2020), cluster ciphertexts by key and solve fixed-length, variable-length and polyphonic
  homophonic systems. Lasry, Biermann & Tomokiyo, *Deciphering Mary Stuart's Lost Letters from 1578-1584*,
  Cryptologia (2023), is the best-known recent success, and it needed a hand-built nomenclator model.
- **Transcription.** The DECRYPT pipeline and Bourdeau's notes ("two transcription passes and six rounds of
  checking against the images") agree that transcription errors are the commonest cause of failure. Tomokiyo's
  note on the Malatesta letter is an example: 262 signs in one transcription against 309 in his own.

## What this project reuses, with credit

- **Corpus recipes** (Internet Archive identifiers, Gutenberg numbers, the Latin Library list) from
  cyphersolver's `lang/sources.json` (MIT). The texts themselves are public domain and are downloaded fresh by
  `tools/fetch_corpora.py`.
- **Solved test material**: transcriptions and keys of solved letters from cyphersolver targets (MIT), pinned to
  commit `8510d647ed`. The ground truth for each case rests on a key of the period or a clerk's decipherment, not
  on a modern solve (see `bench/README.md`).
- **Unsolved transcriptions** by Satoshi Tomokiyo (Cryptiana) and cyphersolver contributors, each credited in its
  `data/unsolved/<id>/meta.json`.
- **No solver code** is copied. The annealer in `solver/core.c` is a new implementation of the published method.

## Lessons taken into the design

1. Every reading needs controls. A homophonic solver with many symbols will make fluent-looking text out of noise
   (cyphersolver's note on Scorpion S5: "a solver returns fluent false text").
2. Short texts with many symbols are below unicity: many keys fit equally well. The ranking uses
   tokens-per-symbol.
3. Check the archives and the printed calendars before claiming anything. Many 2026 "solutions" turned out to
   have plaintext in print already.

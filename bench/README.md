# Benchmark: solved historical substitution ciphers

Fourteen cases of letter-substitution ciphers (simple or homophonic, some with a nomenclator) whose
plaintext is known from a source of the period, for scoring a solver blind. Each case keeps the ciphertext
(`ct.txt`) apart from the ground truth (`gold.tsv`, `key.tsv`, `plaintext.txt`). A solver must read only
`ct.txt` (and optionally `ct_words.txt`) and `meta.json` fields `language` and `system`. Every other file is
gold.

All transcriptions and keys come from the MIT-licensed repository
[dbourdeau/cyphersolver](https://github.com/dbourdeau/cyphersolver) (Daniel Bourdeau and contributors), pinned at
commit `8510d647ed703a6c658b5900052a164baa47a98e`. No manuscript images are included. Nearly all of the repo's
transcriptions were made by AI agents from archive images, and most were checked by no person (see "Doubts" below).

## Cases

| id | lang | date | tokens | letter tokens | distinct | system | ground truth rests on |
|---|---|---|---|---|---|---|---|
| birago1448 | it | 1448 | 513 | 504 | 22 | simple | Birago's own key sheet (ASMi, DECODE R5316), checked against the writer's clear duplicate of the letter |
| alessandrosforza1452 | it | 1452 | 777 | 680 | 68 | homophonic+nomenclator | Milanese chancery key of 1 Aug 1452 in the key register Albertoni 97 |
| lotti1485 | it | 1485 | 603 | 582 | 41 | homophonic+nomenclator | key from the contemporary decipherment of a sister letter (MAP LII no. 13) |
| nassau1525 | de | 1523, 1525 | 4189 | 4122 | 33 | simple | contemporary clear copies of both letters in the same files |
| ewsum1535 | nds | c. 1535 | 639 | 628 | 24 | simple | the writer's own key written at the head of the page |
| nassau1574 | fr | 1573-74 | 3335 | 2705 | 174 | homophonic+nomenclator | key rebuilt from contemporary glosses of sibling letters |
| prague1611 | de | 1611 | 1726 | 1693 | 41 | simple | decipherment of the time under every cipher block |
| haga1623_1628 | nl | 1623-28 | 7025 | 6953 | 45 | (simple letters) + nomenclator | Haga's key of 1620 (DECODE R2118); two units collated with contemporary Translaets |
| hofkriegsrat1629 | de | 1629 | 604 | 584 | 31 | homophonic | Kuefstein alphabet printed by Donath (1964), rebuilt from contemporary glossed letters |
| haga1632_la | la | 1632-33 | 624 | 498 | 106 | homophonic+nomenclator | period-derived key (Lasry's table checked on period decipherments) applied; no decipherment of these two letters |
| hesse1634 | de | 1633/34 | 4028 | 3944 | 103 | homophonic+nomenclator | the period decipherer's interlinear decipherment, collated position by position; period keys 23 and 92 |
| haga1632_it | it | 1638 | 1434 | 1402 | 84 | homophonic+nomenclator | contemporary full decipherments of both letters (views 855, 861) |
| nucheze1662 | fr | 1662 | 1167 | 1163 | 23 | simple | key read from the clerk's interlinear decipherment of 1662 of a sibling memoir |
| dumas1777 | fr | 1776-78 | 3318 | 3164 | 676 | homophonic | Dumas's own key text and counting rule (letter of 30 Apr 1776); Committee decipherer's glosses |

Languages: Italian 4, German 4 (plus Low Saxon 1), French 3, Dutch 1, Latin 1. Dates 1448-1778. No Spanish
and no English case survived the selection (see rejected list). `haga1632_it` and `haga1632_la` share one key;
score them as one correspondence if you need independent cases.

## Files per case (`cases/<id>/`)

- `ct.txt` - ciphertext only: tokens separated by single spaces, one manuscript line per text line where known. A line
  holding only `|` marks a run of clear text (or a gap between letters) that was dropped. Nothing else.
- `ct_words.txt` - only where the writer divides words (ewsum1535, hofkriegsrat1629, prague1611, birago1448,
  haga1632_la): the same tokens with the writer's word gaps as ` / `.
- `gold.tsv` - `i token value kind sure`, one row per ct token in order (i from 0, `|` lines skipped).
  kind is letter / syllable / word / null / unknown. Multi-letter signs of an alphabet (ch, sch, st, bb, ll ...) are
  kind letter with a multi-letter value. sure=0 marks a doubtful reading in the repo, a sign without a value, or a token
  where the key output disagrees with the repo's edited reading.
- `key.tsv` - `token value kind` for every token that occurs.
- `token_map.tsv` - where present, the repo's token name for each neutral token (s01, s02 ...). Tokens were relabelled
  when the repo named signs after their values (lotti1485, nassau1525, ewsum1535, haga1623_1628, birago1448).
- `plaintext.txt` - gold reading line by line, for humans (word spaces only where the writer has them; word codes
  spaced; `?` for unknown tokens).
- `meta.json` - provenance, counts, ledger section of the repo's results ledger, repo source paths, `agreement`
  (fraction of non-null tokens where key.tsv applied to the transcription matches the repo's own decryption file,
  or null with a reason) and, where computed, `reading_agreement` (against the repo's edited reading).

## Commands

    python3 bench/check_cases.py          # verify every case (exit 1 on failure)

Rebuild (data engineering only; no solver involved): fetch the files listed in each `meta.json` `source_paths` from
`https://raw.githubusercontent.com/dbourdeau/cyphersolver/8510d647ed703a6c658b5900052a164baa47a98e/<path>` into a
folder `$BENCH_RAW` (keeping the `targets/...` layout), then

    cd bench/build && for a in ad_*.py; do BENCH_RAW=/path/to/raw python3 -I $a; done

and regenerate `cases/INDEX.json`. The adapters only parse text and tables; none runs repo code.

Checker result at the time of writing: 14 cases, 0 failing.

## Candidates rejected

| candidate | reason |
|---|---|
| gonzaga1439 | part of the key comes from a modern annealing run (evidence "A"), and the transcription's sign names do not match the key's |
| fourquevaux1568 | key rebuilt by aligning a printed edition; only 66% of test words exact, so the gold would be noisy |
| ibarra1592doria | consonant signs carry vowel marks: syllabic in effect |
| ibarra1592, idiaquez1577, ferdinand1478, santacruz*, genes*, albornoz1648, olivares1626, eraso1552 | Spanish systems that are mainly syllabic (CV syllabaries) |
| puebla1506 | Spanish letter substitution, but the key is a 19th/20th-century reconstruction (Bergenroth, Tomokiyo), not a period key, and only ~370 signs |
| piccolomini1646 | transcription uses ambiguous class tokens (S, G) left unresolved in the decryption |
| camerarius1625 | only isolated words in cipher among clear Latin, and the key table is nineteenth-century |
| rupert1645 | key is a modern reconstruction (Lasry) of the King-Queen family; groups 81-98 open |
| boswell | alphabet is a modern ciphertext-only solve (Pitt 2026) |
| walsingham1585 | mostly clear English with a name code; very few cipher letters |
| gerlach1252 | key is Kohn's decipherment of 1889 (not of the period); very large and alchemical |
| delmonte1672 | short cipher runs, heavy in syllable and word signs; below the size wanted for letters |
| montefeltro1458, nicolobologna1472 | good (Albertoni / archive key sheets) but not processed for time; montefeltro's values were first built on modern ciphertext-only decodes |
| pentz1630 | key ("Vienna Table 1") recovered by a contributor, provenance not checked as period |
| paets1675_apr | indicator-switched alphabets; Dutch already covered by haga1623_1628 |
| French grand-chiffre style systems (croissy*, delahaye1665, conde1651, kirchmann1717, montcalm*, ...) | syllabic / word codes, not letter substitution |
| jefferson1793, likala1789, geertruidenberg, telegraph codes | codes or codebooks |
| figaro*, Zodiac, Beale and modern puzzles | out of scope by brief |

## Doubts about ground-truth quality

- Transcriptions are AI readings of archive images (often small, sometimes microfilm or a printed plate); two blind
  readers agreed on most signs, but no palaeographer checked most of them. Treat a solver score of ~97% as the ceiling.
- Where the plaintext is a key applied to the transcription, writer's slips and misread signs stay in the gold as the key
  gives them (sure=0 where the repo flags them).
- haga1632_la has no decipherment of its own; haga1623_1628 is transcribed directly as key letters, so its token
  identities assume the repo's sign-to-letter assignment is right; prague1611 is a weak reciprocal cipher.
- hesse1634 gold follows the period decipherer and the repo's editorial collation; where figures are certain but the
  gloss differs, the key letter is kept and sure=0.
- Code meanings (nomenclator words) are less secure than letters; several are unknown (kind unknown).

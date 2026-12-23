import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/birago1448/"
c = Case("birago1448")
dec = {}
for ln in read(T + "texts/f33_decryption.txt").splitlines():
    m = re.match(r"^(L\d+): (.*)$", ln)
    if m:
        dec[m.group(1)] = m.group(2)
started = False
for ln in read(T + "texts/f33_cipher.txt").splitlines():
    if ln.startswith("CLEAR:"):
        if started:
            c.add_break()
        continue
    m = re.match(r"^(L\d+): (.*)$", ln)
    if not m:
        continue
    started = True
    lid, body = m.groups()
    toks = []
    for t in body.split():
        if t == "|":
            if toks: toks[-1][4] = True
            continue
        sure = 1
        if t.endswith("?"):
            t = t[:-1]; sure = 0
        if t == "ET":
            v, k = "et", "word"
        elif t == "FP":
            v, k = "Francesco Piccinino", "word"
        else:
            assert re.fullmatch(r"[a-z]", t), (lid, t)
            v, k = t, "letter"
        c.key[t] = (v, k)
        toks.append([t, v, k, sure, False])
    c.add_line(toks, re.sub(r"\(\?\)|\[|\]", "", dec.get(lid, "")))

c.meta.update({
    "title": "Andrea da Birago (Pavia) to Francesco Sforza",
    "date": "28 Feb 1448",
    "sender": "Andrea da Birago",
    "recipient": "Francesco Sforza",
    "language": "it",
    "system": "simple",
    "provenance": "Birago's own key sheet in the Milan archive (ASMi Carteggio Sforzesco cart. 1597 no. 16, DECODE R5316), checked word by word against the writer's clear duplicate of the same letter mounted above the cipher (BnF italien 1585 f. 32).",
    "ledger_section": "deciph",
    "source_paths": [T + "texts/f33_cipher.txt", T + "texts/f33_decryption.txt", T + "texts/f32_clear.txt", T + "key_R5316.tsv", T + "NOTES.md"],
    "image_url": "https://gallica.bnf.fr (BnF italien 1585, f. 33)",
    "notes": "One sign per letter (21 letters) plus a sign for et and a code sign for Francesco Piccinino (kind word). The repo writes each sign as its key letter; tokens were relabelled. The scribe's word gaps ('|' in the repo, often small) are kept in ct_words.txt. Clear salutation, date and signature dropped. Signs marked '?' in the repo (two) are sure=0. Short case (about 510 tokens).",
})
write_case(c)

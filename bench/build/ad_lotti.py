import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/lotti1485/"
c = Case("lotti1485")
key = {}
for ln in read(T + "key.tsv").splitlines()[1:]:
    p = ln.split("\t")
    v = p[1]
    if v == "":
        key[p[0]] = (None, "unknown")   # code / one-off signs with no value
    elif v == "et":
        key[p[0]] = (v, "word")
    else:
        key[p[0]] = (v, default_kind(v))
key["DIV"] = ("", "null")
c.key = dict(key)

dec = {}
for ln in read(T + "decryption.txt").splitlines():
    m = re.match(r"^((?:d11|slip)\.L\d+): ?(.*)$", ln)
    if m:
        dec[m.group(1)] = m.group(2)

for ln in read(T + "transcription.txt").splitlines():
    m = re.match(r"^((?:d11|slip)\.L\d+): ?(.*)$", ln)
    if not m:
        continue
    lid, body = m.groups()
    segs = re.split(r'"[^"]*"', body)
    dsegs = re.split(r'«[^»]*»', dec.get(lid, ""))
    if len(dsegs) != len(segs):
        dsegs = [dec.get(lid, "")] * len(segs)
    for si, (s, ds) in enumerate(zip(segs, dsegs)):
        if si > 0:
            c.add_break()
        toks = []
        for t in s.split():
            if t == "|":
                t = "DIV"
            assert t in key, (lid, t)
            v, k = key[t]
            toks.append([t, v, k, 0 if k == "unknown" else 1])
        c.add_line(toks, re.sub(r"\[[A-Z0-9]+\]", "", ds))

c.meta = {
    "title": "Luigi di Andrea Lotti ('Loisius'), Rome, to Lorenzo de' Medici, letter and enclosed slip",
    "date": "31 July 1485",
    "sender": "Luigi di Andrea Lotti",
    "recipient": "Lorenzo de' Medici",
    "language": "it",
    "system": "homophonic+nomenclator",
    "provenance": "Key from the contemporary decipherment written under the cipher lines of the sister letter no. 13 (22 Aug 1485, ASF MAP LII), with four signs added from this letter; the writer's clear repeat of the letter (no. 12, 3 Aug 1485) confirms the content.",
    "ledger_section": "extpt",
    "source_paths": [T + "transcription.txt", T + "key.tsv", T + "decryption.txt", T + "NOTES.md"],
    "image_url": None,
    "notes": "Archivio di Stato di Firenze, Mediceo avanti il Principato LII no. 11 and slip '12 bis'. The writer's two-dot word divider (repo '|') is kept as a token with kind null. Clear text (repo \"quoted_words\") replaced by '|' lines. Signs C1, C2 (code signs) and SA, OO, QD, OD, RX (one-off signs) have no value in the key: kind unknown, sure 0. The repo reading counts 127 of 143 words exactly as the key gives them; remaining words carry marked letters (writer slips or doubtful signs not individually flagged here, so sure=1 rests on the key alone).",
}
write_case(c)

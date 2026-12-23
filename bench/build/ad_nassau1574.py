import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/nassau1574/"
c = Case("nassau1574")
key = {}
cert = {}
for ln in read(T + "key.tsv").splitlines()[1:]:
    p = ln.split("\t")
    v = p[1]
    cert[p[0]] = p[5]
    if v == "-":
        key[p[0]] = ("", "null")
    elif v == "?":
        key[p[0]] = (None, "unknown")
    elif len(v) == 1:
        key[p[0]] = (v, "letter")
    else:
        key[p[0]] = (v, "word")
c.key = dict(key)

for di, doc in enumerate(["4610", "4611", "4616"]):
    if di > 0:
        c.add_break()
    dec = {}
    for ln in read(T + "decryption_%s.txt" % doc).splitlines():
        m = re.match(r"^(p\d\.\d+) (.*)$", ln)
        if m:
            dec[m.group(1)] = m.group(2)
    for ln in read(T + "transcription_%s.txt" % doc).splitlines():
        m = re.match(r"^(p\d\.\d+) (.*)$", ln)
        if not m:
            continue
        lid, body = m.groups()
        segs = re.split(r"\{[^}]*\}", body)
        dsegs = re.split(r"\{[^}]*\}", dec.get(lid, ""))
        if len(dsegs) != len(segs):
            dsegs = [dec.get(lid, "")] * len(segs)
        for si, (s, ds) in enumerate(zip(segs, dsegs)):
            if si > 0:
                c.add_break()
            toks = []
            for t in s.split():
                if "?" in t:
                    toks.append([t, None, "unknown", 0]); continue
                v, k = key.get(t, (None, "unknown"))
                sure = 0 if (k == "unknown" or cert.get(t) != "fixed") else 1
                toks.append([t, v, k, sure])
            c.add_line(toks, re.sub(r"<[^>]*>", "", ds))
for t in set(r[0] for r in token_rows(c) if "?" in r[0]):
    c.key[t] = (None, "unknown")

c.meta.update({
    "title": "Louis of Nassau to William of Orange, three letters in number cipher (WVO 4610, 4611, 4616)",
    "date": "3 Jun 1573 - 12 Apr 1574",
    "sender": "Louis of Nassau",
    "recipient": "William of Orange",
    "language": "fr",
    "system": "homophonic+nomenclator",
    "provenance": "The brothers' number key rebuilt from other letters of theirs deciphered at the time (glosses in WVO 4497 and siblings, Koninklijk Huisarchief); 184 of 202 key values rest on those glosses, the rest on context or Groen van Prinsterer's print.",
    "ledger_section": "known",
    "source_paths": [T + "transcription_4610.txt", T + "transcription_4611.txt", T + "transcription_4616.txt", T + "key.tsv",
                     T + "decryption_4610.txt", T + "decryption_4611.txt", T + "decryption_4616.txt", T + "NOTES.md"],
    "image_url": None,
    "notes": "The Hague, Koninklijk Huisarchief A 11/XIV D/13a. Numbers 1-120 give letters in blocks of five consecutive numbers per letter (a strong structural regularity), 121-150 nulls, 151 and up names and words (kind word). Clear French between cipher runs replaced by '|' lines. Damaged or lost numbers keep the repo's '?' form (e.g. '1?', '??') and are kind unknown. Codes with certainty 'probable' (170, 175, 184) are sure=0; codes 204 and 205 have no value. Letters 4610, 4611, 4616 are separated by '|'.",
})
write_case(c)

import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/hofkriegsrat1629/"
c = Case("hofkriegsrat1629")
key = {}
for ln in read(T + "key.tsv").splitlines():
    if ln.startswith("#"):
        continue
    p = ln.split("\t")
    v = "" if p[1] == "-" else p[1]
    key[p[0]] = (v, "null" if v == "" else "letter")
for t in ("1", "f", "A°"):
    key[t] = (None, "unknown")
c.key = dict(key)

def bylabel(text):
    d = {}
    for ln in text.splitlines():
        m = re.match(r"^(L\d+):\s*(.*)$", ln)
        if m:
            d[m.group(1)] = m.group(2)
    return d

dec = bylabel(read(T + "decryption_p1461.txt"))
rd = bylabel(read(T + "reading_p1461.md"))
reads = []
for ln in read(T + "transcription_p1461.txt").splitlines():
    m = re.match(r"^(L\d+): (.*)$", ln)
    if not m:
        continue
    lid, body = m.groups()
    body = body.replace("[574]", "5 7 4")
    toks = []
    for t in body.split():
        if t in (",", ".", ";"):
            if toks: toks[-1][4] = True
            continue
        if t == "/":
            if toks: toks[-1][4] = True
            continue
        v, k = key.get(t, (None, "unknown"))
        assert t in key, (lid, t)
        toks.append([t, v, k, 0 if k == "unknown" else 1, False])
    if toks:
        toks[-1][4] = True
    c.add_line(toks, re.sub(r"\[[^\]]*\]", "", dec.get(lid, "")))
    reads.append(re.sub(r"\[\d+\]", "#", rd.get(lid, "")) if lid in rd else None)
mark_by_reading(c, reads)

c.meta.update({
    "title": "The Imperial War Council (Hofkriegsrat, Vienna) to Johann Ludwig von Kuefstein, imperial orator at Constantinople",
    "date": "27 Oct 1629",
    "sender": "Hofkriegsrat, Vienna",
    "recipient": "Johann Ludwig von Kuefstein",
    "language": "de",
    "system": "homophonic",
    "provenance": "Kuefstein's cipher alphabet as printed by Regina Donath (Magyar Könyvszemle 1964, p. 58), rebuilt from contemporary glossed (deciphered) letters of the same correspondence; frozen before this letter was decrypted, plus two nulls fixed from the plate.",
    "ledger_section": "known",
    "source_paths": [T + "transcription_p1461.txt", T + "key.tsv", T + "decryption_p1461.txt", T + "reading_p1461.md", T + "SIGN_CONVENTIONS.md", T + "NOTES.md"],
    "image_url": "Plate in Donath 1964, Magyar Könyvszemle 80/1 p. 57 (EPA, epa.oszk.hu, MKSZ_EPA00021_1964_80_01_047-073.pdf)",
    "notes": "ELTE University Library Budapest, G. 4 Fol. Tom. V p. 1461. Transcribed from a halftone plate of a printed article. Vowel homophones (a, e, i, o, u). The writer leaves gaps between words: ct_words.txt keeps them as ' / ' (punctuation written in clear is treated as a gap and dropped). The superscript insertion [574] is put in line where its mark points. The opening group (tokens 1, f, A°) has no value: kind unknown. Clear opening salutation is not in the transcription.",
})
write_case(c)

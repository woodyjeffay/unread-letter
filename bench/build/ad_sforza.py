import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/alessandrosforza1452/"
c = Case("alessandrosforza1452")
key = {}
for row in read(T + "key_albertoni97_alessandro1452.tsv").splitlines()[1:]:
    f = row.split("\t")
    pos, tok, val = f[0], f[1], f[2]
    if tok in ("-", "") or tok in key:
        continue
    if val == "NULL":
        key[tok] = ("", "null")
    elif val.startswith("NAME:"):
        key[tok] = (val[5:], "word")
    elif pos.startswith("D"):
        key[tok] = (val, "syllable")
    elif pos.startswith("B"):
        key[tok] = (val, "word")
    elif val == "et":
        key[tok] = (val, "word")
    elif val in ("con", "rum"):
        key[tok] = (val, "syllable")
    else:
        key[tok] = (val, default_kind(val))
key["oo-sigma"] = (None, "unknown")
key["dot"] = (None, "unknown")
c.key = dict(key)

def bylabel(text):
    d = {}
    for ln in text.splitlines():
        m = re.match(r"^(L\d+):\s*(.*)$", ln)
        if m:
            d[m.group(1)] = m.group(2)
    return d

dec = bylabel(read(T + "decryption_r5447.txt"))
rd = bylabel(read(T + "reading_r5447.md"))
reads = []
for ln in read(T + "transcription_r5447.txt").splitlines():
    m = re.match(r"^(L\d+):(.*)$", ln)
    if not m:
        continue
    lid, body = m.groups()
    body = re.sub(r"\{struck-start\}.*?\{struck-end\}", " ", body)
    segs = re.split(r"<clear>.*?</clear>", body)
    for si, s in enumerate(segs):
        if si > 0:
            c.add_break(); reads.append(None)
        toks = []
        for t in s.split():
            if t == "/":
                continue
            t = t.strip("{}")
            v, k = key.get(t, (None, "unknown"))
            toks.append([t, v, k, 0 if k == "unknown" else 1])
        if toks:
            c.add_line(toks, re.sub(r"<[^>]*>|\?", "", dec.get(lid, "")))
            reads.append(rd.get(lid))
# align reads with lines (add_break may skip a leading break)
r2 = []
it = iter(reads)
ri = [x for x in reads]
# rebuild alignment: one read per non-break line, in order
nonbreak = [x for x in ri if x is not None]
k = 0
for l in c.lines:
    if l == "|":
        r2.append(None)
    else:
        r2.append(nonbreak[k]); k += 1
mark_by_reading(c, r2)

c.meta.update({
    "title": "Alessandro Sforza to 'Signore' (presumably Francesco Sforza), cipher postscript signed 'Idem A. Sfortia'",
    "date": "after 1 Aug 1452 (undated)",
    "sender": "Alessandro Sforza",
    "recipient": "presumably Francesco Sforza",
    "language": "it",
    "system": "homophonic+nomenclator",
    "provenance": "The Milanese chancery's key of 1 Aug 1452 with Alessandro Sforza in the key register Biblioteca Statale di Cremona ms. Albertoni 97 (f. 42), applied to the letter; two sign values (per, a) were fixed by sense after a frozen test.",
    "ledger_section": "extkey",
    "source_paths": [T + "transcription_r5447.txt", T + "key_albertoni97_alessandro1452.tsv", T + "decryption_r5447.txt", T + "reading_r5447.md", T + "NOTES.md"],
    "image_url": "DECODE record R5447 (letter) and R2853 (key register); account required, no image kept",
    "notes": "Archivio di Stato di Milano, Carteggio Visconteo-Sforzesco cart. 1597 no. 140. Shape-named tokens from the repo (reader F). Homophonic alphabet, word signs (per, che, que, non, come, la Signoria vostra ...), syllable signs (ab..ox), name signs, nulls. Clear 'Post data' and closing clear text dropped; struck-through span dropped; the repo's ' / ' gap marks dropped (the scribe's gaps do not mark words reliably). {oo-sigma} (a sign neither reader matched) and {dot} kept as tokens oo-sigma and dot, kind unknown. 14 words rest on the two post-test value choices (ffx = per; 0 = a): those tokens are kept sure=1 as in the repo key. sure=0 where the key output disagrees with the repo reading.",
})
write_case(c)

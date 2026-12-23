import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/nucheze1662/"
c = Case("nucheze1662")
key = {}
for ln in read(T + "key.tsv").splitlines()[1:]:
    p = ln.split("\t")
    key[p[0]] = (p[1], p[2])
c.key = dict(key)

dec = {}
for ln in read(T + "decryption.txt").splitlines():
    m = re.match(r"^(\d{3}[rv]\.\d+): ?(.*)$", ln)
    if m:
        dec[m.group(1)] = m.group(2)

doubt = {("222r.12", 1), ("222r.14", 4), ("222v.16", 3), ("222v.03", 2), ("222v.03", 4), ("556r.31", 3), ("557r.12", 2)}

for ln in read(T + "transcription.txt").splitlines():
    m = re.match(r"^(\d{3}[rv]\.\d+): ?(.*)$", ln)
    if not m:
        continue
    lid, body = m.groups()
    segs = re.split(r'"[^"]*"', body)
    dsegs = re.split(r'"[^"]*"', dec.get(lid, ""))
    if len(dsegs) != len(segs):
        dsegs = [dec.get(lid, "")] * len(segs)
    pos = 0
    for si, (s, ds) in enumerate(zip(segs, dsegs)):
        if si > 0:
            c.add_break()
        toks = []
        for t in s.replace("¶", " ").split():
            if t in ("/", "-"):
                continue
            assert re.fullmatch(r"\d+", t), (lid, t)
            pos += 1
            v, k = key.get(t, (None, "unknown"))
            sure = 0 if (k == "unknown" or (lid, pos) in doubt) else 1
            toks.append([t, v, k, sure])
        c.add_line(toks, ds)

c.meta = {
    "title": "Commandeur François de Nuchèze to Jean-Baptiste Colbert: two memoirs (Alboran; questions to the Grand Master of Malta)",
    "date": "April-June 1662",
    "sender": "François de Nuchèze",
    "recipient": "Jean-Baptiste Colbert",
    "language": "fr",
    "system": "simple",
    "provenance": "Key read from the clerk's interlinear decipherment of 1662 of another memoir in the same cipher (BnF Mélanges de Colbert 109 ff. 559r-561r), agreeing with the clerk's letters under the letter of 23 April 1662; the two memoirs here have no decipherment of their own.",
    "ledger_section": "known",
    "source_paths": [T + "transcription.txt", T + "key.tsv", T + "decryption.txt", T + "NOTES.md"],
    "image_url": "https://gallica.bnf.fr/ark:/12148/btv1b10035507b ; https://gallica.bnf.fr/ark:/12148/btv1b10035493w",
    "notes": "Numbers 1-44 for letters (4 = i/j, 34 = u/v, given as i and u), 59 a null. The repo's supplied word divisions ' / ', line-end hyphens and paragraph marks were dropped; quoted clear text replaced by '|' lines; the writer divides no words. sure=0 on the seven numbers NOTES.md lists as transcription doubts (several are writer's slips: aurouest, cas, couillage, dhnmmes). Code names written in clear (manteaux, Sanson...) are in the dropped clear text.",
}
write_case(c)

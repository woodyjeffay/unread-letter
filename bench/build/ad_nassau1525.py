import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/nassau1525/"
c = Case("nassau1525")
key = {}
for ln in read(T + "key.tsv").splitlines()[1:]:
    p = ln.split("\t")
    if p[0] == "?":
        continue
    key[p[0]] = (p[1], "null" if p[1] == "" else default_kind(p[1]))
c.key = dict(key)

def bylabel(text, pat):
    d = {}
    for ln in text.splitlines():
        m = re.match(pat, ln)
        if m:
            d[m.group(1)] = m.group(2)
    return d

LAB = r"^((?:b\d+g?|s0\d\d)\.(?:L|M)\d+): ?(.*)$"
dec = bylabel(read(T + "decryption.txt"), LAB)
rd = {}
cur = None
for ln in read(T + "reading.md").splitlines():
    m = re.match(r"^## ((?:b\d+g?|s0\d\d)\.(?:L|M)\d+)\s*$", ln)
    if m:
        cur = m.group(1); continue
    if cur and "⟦" in ln:
        rd[cur] = " ".join(re.findall(r"⟦([^⟧]*)⟧", ln)); cur = None

reads = []
letter = 0
for ln in read(T + "transcription.txt").splitlines():
    if ln.startswith("# ===== Letter 2"):
        c.add_break()
    m = re.match(LAB, ln)
    if not m:
        continue
    lid, body = m.groups()
    toks = []
    for t in body.split():
        if t == "?":
            toks.append(["?", None, "unknown", 0]); continue
        v, k = key.get(t, (None, "unknown"))
        toks.append([t, v, k, 0 if k == "unknown" else 1])
    c.add_line(toks, re.sub(r"\[[^\]]*\]", "", dec.get(lid, "")))
    reads.append(rd.get(lid))
# '?' tokens: give them a neutral name so they are not confused with a sign class
for l in c.lines:
    if l != "|":
        for r in l:
            if r[0] == "?":
                r[0] = "UNREAD"
c.key["UNREAD"] = (None, "unknown")
reads2 = []
i = 0
for l in c.lines:
    if l == "|":
        reads2.append(None)
    else:
        reads2.append(reads[i]); i += 1
mark_by_reading(c, reads2)

c.meta.update({
    "title": "Heinrich III of Nassau-Breda to his brother Wilhelm of Nassau-Dillenburg, two letters in one key",
    "date": "20 Mar 1523 (Valladolid) and 28 Oct 1525 (Toledo)",
    "sender": "Heinrich III of Nassau-Breda",
    "recipient": "Wilhelm of Nassau-Dillenburg",
    "language": "de",
    "system": "simple",
    "provenance": "Contemporary clear copies of both letters in the same files (1525: ff. 128r-129r; 1523: glossed working sheet and clear copy), from which the key was rebuilt sign by sign.",
    "ledger_section": "deciph",
    "source_paths": [T + "transcription.txt", T + "key.tsv", T + "decryption.txt", T + "reading.md", T + "NOTES.md"],
    "image_url": "https://digitalisate-he.arcinsys.de (HHStAW Abt. 170 III Nr. 29 and Nr. 30)",
    "notes": "Early New High German, no word division. One sign per letter plus signs for ch, st, sch, sp (kind letter, multi-letter value); NW, NX, NB, NT and FLOUR are nulls; u/v share a sign, g also serves for j. Repo '?' (sign not read) became token UNREAD, kind unknown. PSI (1523, one occurrence) is not in the key: unknown. Letter 1 (1525) comes first, then '|', then letter 2 (1523). sure=0 where the key output disagrees with the repo's edited reading (letters the reading marks as not given by the key, writer's slips, unread stretches).",
})
write_case(c)

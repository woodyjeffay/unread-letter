import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/ewsum1535/"
c = Case("ewsum1535")
key = {}
for ln in read(T + "key.tsv").splitlines():
    if ln.startswith("#") or ln.startswith("token"):
        continue
    p = ln.split("\t")
    key[p[0]] = (p[1], "null" if p[1] == "" else "letter")
key["UNREAD"] = (None, "unknown")
c.key = dict(key)

def bylabel(text, sep):
    d = {}
    for ln in text.splitlines():
        m = re.match(r"^([LR]\d\d)" + sep + r"\s*(.*)$", ln)
        if m:
            d[m.group(1)] = m.group(2)
    return d

dec = bylabel(read(T + "decryption_ewsum.txt"), ":")
rd = {}
for ln in read(T + "reading_ewsum.md").splitlines():
    m = re.match(r"^\W*([LR]\d\d)\W+(.*)$", ln)
    if m and m.group(1) not in rd:
        x = re.sub(r"\{[^}/]*/[^}]*\}", "#", m.group(2))
        x = re.sub(r"\{\+[^}]*\}", "", x)
        x = re.sub(r"<struck>", "", x)
        rd[m.group(1)] = x
reads = []
for ln in read(T + "transcription_ewsum.txt").splitlines():
    m = re.match(r"^([LR]\d\d) (.*)$", ln)
    if not m:
        continue
    lid, body = m.groups()
    body = re.sub(r"\[del:[^\]]*\]", " ", body)
    body = re.sub(r"\[sup:([^\]]*)\]", r" \1 ", body)
    cont = body.rstrip().endswith("/")
    body = body.replace("/", " ")
    words = [w for w in re.split(r"\s+", body) if w]
    toks = []
    for w in words:
        w = re.sub(r"[,:\-]", "", w)
        if not w:
            continue
        for ch in w:
            if ch == "?":
                toks.append(["UNREAD", None, "unknown", 0, False])
            else:
                assert ch in key, (lid, ch, w)
                v, k = key[ch]
                toks.append([ch, v, k, 1, False])
        toks[-1][4] = True
    if toks and cont:
        toks[-1][4] = False
    c.add_line(toks, re.sub(r"<[^>]*>|\?", "", dec.get(lid, "")))
    reads.append(rd.get(lid))
mark_by_reading(c, reads)

c.meta.update({
    "title": "A letter and a note in Johan van Ewsum's register (truce of the Sticht cities; payment of soldiers)",
    "date": "undated, probably c. 1535",
    "sender": "unnamed writer (note B signed 'Hendricus')",
    "recipient": "Johan van Ewsum; note B to 'Heer Drost'",
    "language": "nds",
    "system": "simple",
    "provenance": "The writer's own key, written at the head of the same page (clear letter above each sign), with his clear note that the venus sign is a null.",
    "ledger_section": "known",
    "source_paths": [T + "transcription_ewsum.txt", T + "key.tsv", T + "decryption_ewsum.txt", T + "reading_ewsum.md", T + "SIGN_CONVENTIONS.md", T + "NOTES.md"],
    "image_url": "Groninger Archieven 696 (Familie van Ewsum) inv. 595, scan 193 (no image kept)",
    "notes": "Low Saxon / eastern Middle Dutch (ISO 639 'nds'; ISO 639-1 has no code). 22 letter signs and one null, shape codes from the repo. The writer divides words: ct_words.txt gives the same tokens with his word gaps as ' / '; ct.txt has no divisions. The writer's carry-over marks (/, //), commas, colons and dashes, and the struck groups [del:...] are dropped; the superscript group in R10 is kept in line. Repo '?' (blotted sign) became UNREAD, kind unknown. This case is short (about 600 signs).",
})
write_case(c)

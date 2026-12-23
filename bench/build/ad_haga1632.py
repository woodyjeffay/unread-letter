import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/haga1632/"
key = {}
for ln in read(T + "key.tsv").splitlines()[1:]:
    p = ln.split("\t")
    v = p[1]
    if v == "-":
        key[p[0]] = ("", "null")
    elif len(v) == 1:
        key[p[0]] = (v, "letter")
    else:
        key[p[0]] = (v, "word")
# neutral names for the three Latin-letter shape tokens whose names equal their value
REN = {"q": "S1", "X": "S2", "H": "S3", "c": "S4", "v": "S5"}
for a, b in REN.items():
    if a in key:
        key[b] = key.pop(a)


def build(cid, docs, meta):
    c = Case(cid)
    c.key = dict(key)
    for di, doc in enumerate(docs):
        if di > 0:
            c.add_break()
        dec = {}
        for ln in read(T + "decryption_%s.txt" % doc).splitlines():
            m = re.match(r"^(v\d+\.\d+) (.*)$", ln)
            if m:
                dec.setdefault(m.group(1), []).append(m.group(2))
        seen = {}
        for ln in read(T + "transcription_%s.txt" % doc).splitlines():
            m = re.match(r"^(v\d+\.\d+) (.*)$", ln)
            if not m:
                continue
            lid, body = m.groups()
            k_ = seen.get(lid, 0); seen[lid] = k_ + 1
            dl = dec.get(lid, [""])
            dline = dl[k_] if k_ < len(dl) else ""
            segs = re.split(r"\{[^}]*\}", body)
            dsegs = re.split(r"\{[^}]*\}", dline)
            if len(dsegs) != len(segs):
                dsegs = [dline] * len(segs)
            for si, (s, ds) in enumerate(zip(segs, dsegs)):
                if si > 0:
                    c.add_break()
                toks = []
                for t in s.split():
                    if t == "|":
                        if toks: toks[-1][4] = True
                        continue
                    sure = 1
                    if t.endswith("?"):
                        t = t[:-1]; sure = 0
                    t = t.split("^")[0]          # raised Latin ending over a code: dropped
                    t = REN.get(t, t)
                    v, k = key.get(t, (None, "unknown"))
                    if k == "unknown":
                        sure = 0
                    toks.append([t, v, k, sure, False])
                c.add_line(toks, re.sub(r"\([^)]*\?\)|<[^>]*>", "", ds))
    c.meta.update(meta)
    write_case(c)


common_prov = ("George Lasry's published letter table for this cipher family (rusdorff1625), checked and extended (signs, name codes, "
               "nulls, three corrected values) from the decipherments and glosses of the time in the same volume, Clm 10369.")
src = lambda docs: [T + "transcription_%s.txt" % d for d in docs] + [T + "decryption_%s.txt" % d for d in docs] + [T + "key.tsv", T + "signs.md", T + "NOTES.md"]
notes = ("Bayerische Staatsbibliothek Clm 10369 (Collectio Camerariana 19). Numbers 16-87 are letters (about three homophones, 24 apart), "
         "Greek-looking signs are further homophones, 2-15 and 88-99 nulls, three-digit numbers name codes (kind word, value the base form). "
         "Clear words stand among the cipher: each clear run is a '|' line. Repo shape tokens q, X, H, c, v were renamed S1..S5 because their names "
         "equal their values. Raised endings over codes (638^m) dropped. The clerk's word strokes '|' (mainly no. 316) are kept in ct_words.txt. "
         "Tokens marked '?' in the transcription have sure=0. Transcription by two AI readers from black-and-white film images; no person checked it.")

build("haga1632_it", ["350", "352"], {
    "title": "Cornelis Haga (Constantinople) to Ludwig Camerarius, two letters (nos. 350 and 352)",
    "date": "1638",
    "sender": "Cornelis Haga, Dutch ambassador at Constantinople",
    "recipient": "Ludwig Camerarius",
    "language": "it",
    "system": "homophonic+nomenclator",
    "provenance": common_prov + " Both letters were deciphered in full at the time by Camerarius's decipherer (views 855 and 861); the key, frozen before comparison, gave 181 of 203 words of no. 350 and 328 of 331 letters of no. 352.",
    "ledger_section": "known",
    "source_paths": src(["350", "352"]),
    "image_url": "https://www.digitale-sammlungen.de (MDZ bsb00116426, views 853-863)",
    "notes": notes + " No. 351 (a duplicate of no. 350) is left out so that no text is repeated. Shares its key with case haga1632_la.",
})
build("haga1632_la", ["316", "307"], {
    "title": "Cornelis Haga (Constantinople) to Ludwig Camerarius, two Latin letters (nos. 316 and 307)",
    "date": "1 Apr 1632 and 3 Sep 1633",
    "sender": "Cornelis Haga, Dutch ambassador at Constantinople",
    "recipient": "Ludwig Camerarius",
    "language": "la",
    "system": "homophonic+nomenclator",
    "provenance": common_prov + " These two Latin letters have no written-out decipherment of their own (eight words of no. 316 are glossed at the time); the gold is the period-derived key applied to them, so it is weaker than for haga1632_it.",
    "ledger_section": "known",
    "source_paths": src(["316", "307"]),
    "image_url": "https://www.digitale-sammlungen.de (MDZ bsb00116426, views 689-690, 721-724)",
    "notes": notes + " No. 307 is a duplicate copy with eight doubtful signs and four writer's slips (repo NOTES.md). Shares its key with case haga1632_it.",
})

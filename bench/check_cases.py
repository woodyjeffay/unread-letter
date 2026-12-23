#!/usr/bin/env python3
"""Check the benchmark cases in bench/cases/.

For every case folder listed in cases/INDEX.json:
  - ct.txt tokens (ignoring '|' lines) == gold.tsv rows, token by token, i counting from 0;
  - meta.json n_tokens, n_letter_tokens, n_distinct_tokens agree with gold.tsv;
  - kinds are valid, sure is 0/1, nulls have empty values, letter tokens have a value;
  - every gold token is in key.tsv;
  - ct.txt holds no plaintext: no run of 4+ consecutive tokens whose names spell their own gold values,
    no token that is a plaintext word of 4+ letters, and (warning only) plaintext words of 7+ letters that
    appear inside the ct.txt text with spaces removed;
  - ct_words.txt, if present, has the same tokens as ct.txt.
Exit status 1 if any case fails.  Usage: python3 bench/check_cases.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = os.path.join(HERE, "cases")
KINDS = {"letter", "syllable", "word", "null", "unknown"}
REQUIRED = ["id", "title", "date", "sender", "recipient", "language", "system", "n_tokens", "n_letter_tokens",
            "n_distinct_tokens", "provenance", "ledger_section", "source_paths", "source_commit", "licence",
            "image_url", "agreement", "notes"]


def ct_tokens(path):
    toks, lines = [], []
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.rstrip("\n")
            lines.append(ln)
            if ln == "|":
                continue
            toks.extend(ln.split(" "))
    return toks, lines


def check(cid):
    errs, warns = [], []
    d = os.path.join(CASES, cid)
    for fn in ("ct.txt", "gold.tsv", "key.tsv", "plaintext.txt", "meta.json"):
        if not os.path.exists(os.path.join(d, fn)):
            errs.append("missing " + fn)
    if errs:
        return errs, warns
    toks, lines = ct_tokens(os.path.join(d, "ct.txt"))
    if any(t == "" for t in toks):
        errs.append("empty token (double space or empty line) in ct.txt")
    if lines and (lines[0] == "|" or lines[-1] == "|"):
        warns.append("ct.txt starts or ends with '|'")
    if any(a == b == "|" for a, b in zip(lines, lines[1:])):
        errs.append("consecutive '|' lines")
    with open(os.path.join(d, "gold.tsv"), encoding="utf-8") as f:
        head = f.readline().rstrip("\n")
        if head != "i\ttoken\tvalue\tkind\tsure":
            errs.append("bad gold header: " + head)
        rows = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]
    if len(rows) != len(toks):
        errs.append("ct tokens %d != gold rows %d" % (len(toks), len(rows)))
    for n, (t, r) in enumerate(zip(toks, rows)):
        if len(r) != 5:
            errs.append("gold row %d has %d fields" % (n, len(r))); break
        if int(r[0]) != n:
            errs.append("gold row %d has i=%s" % (n, r[0])); break
        if r[1] != t:
            errs.append("token mismatch at %d: ct %r gold %r" % (n, t, r[1])); break
        if r[3] not in KINDS:
            errs.append("bad kind at %d: %r" % (n, r[3])); break
        if r[4] not in ("0", "1"):
            errs.append("bad sure at %d: %r" % (n, r[4])); break
        if r[3] == "null" and r[2] != "":
            errs.append("null with value at %d" % n); break
        if r[3] in ("letter", "syllable", "word") and r[2] == "":
            errs.append("%s without value at %d" % (r[3], n)); break
    meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    for k in REQUIRED:
        if k not in meta:
            errs.append("meta missing " + k)
    if meta.get("id") != cid:
        errs.append("meta id %r != folder" % meta.get("id"))
    if meta.get("n_tokens") != len(rows):
        errs.append("meta n_tokens %s != %d" % (meta.get("n_tokens"), len(rows)))
    nl = sum(1 for r in rows if r[3] == "letter")
    if meta.get("n_letter_tokens") != nl:
        errs.append("meta n_letter_tokens %s != %d" % (meta.get("n_letter_tokens"), nl))
    if meta.get("n_distinct_tokens") != len(set(toks)):
        errs.append("meta n_distinct_tokens mismatch")
    if nl < 150:
        errs.append("fewer than 150 letter tokens (%d)" % nl)
    keytoks = set()
    with open(os.path.join(d, "key.tsv"), encoding="utf-8") as f:
        f.readline()
        for ln in f:
            p = ln.rstrip("\n").split("\t")
            keytoks.add(p[0])
    missing = set(toks) - keytoks
    if missing:
        errs.append("tokens not in key.tsv: %s" % sorted(missing)[:5])
    # plaintext leak checks
    run = 0
    for t, r in zip(toks, rows):
        if r[2] and t.lower() == r[2].lower() and t.isalpha():
            run += 1
            if run >= 4:
                errs.append("token names spell their own values (run of 4+ near token %s)" % r[0]); break
        else:
            run = 0
    plain = open(os.path.join(d, "plaintext.txt"), encoding="utf-8").read().lower()
    words = set(w for w in re.findall(r"[a-zà-ÿ]+", plain) if len(w) >= 4)
    tokwords = [t for t in set(toks) if t.lower() in words]
    if tokwords:
        errs.append("ct tokens that are plaintext words: %s" % tokwords[:5])
    ctjoined = "".join(t for t in toks).lower()
    longw = [w for w in words if len(w) >= 7 and w in ctjoined]
    if longw:
        warns.append("plaintext words found inside joined ct text (check by eye): %s" % sorted(longw)[:8])
    if os.path.exists(os.path.join(d, "ct_words.txt")):
        wt, _ = ct_tokens(os.path.join(d, "ct_words.txt"))
        wt = [t for t in wt if t != "/"]
        if wt != toks:
            errs.append("ct_words.txt tokens differ from ct.txt")
    return errs, warns


def main():
    idx = json.load(open(os.path.join(CASES, "INDEX.json"), encoding="utf-8"))
    ids = idx["cases"] if isinstance(idx, dict) else idx
    dirs = sorted(x for x in os.listdir(CASES) if os.path.isdir(os.path.join(CASES, x)))
    bad = 0
    if sorted(ids) != dirs:
        print("INDEX.json and case folders differ:", sorted(set(ids) ^ set(dirs)))
        bad += 1
    for cid in ids:
        errs, warns = check(cid)
        status = "FAIL" if errs else "ok"
        print("%-22s %s" % (cid, status))
        for e in errs:
            print("    error:", e)
        for w in warns:
            print("    warning:", w)
        bad += bool(errs)
    print("%d cases, %d failing" % (len(ids), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

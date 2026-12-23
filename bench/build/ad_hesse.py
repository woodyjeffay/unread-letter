import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/hesse1634/"
c = Case("hesse1634")
k23 = {}
for ln in read(T + "keys/key23-alphabet.tsv").splitlines():
    if ln.startswith("#") or ln.startswith("letter"):
        continue
    l, nums = ln.split("\t")
    for n in nums.split():
        k23[n] = l
codes = {}
for ln in read(T + "keys/key92-selected-rows.tsv").splitlines()[1:]:
    p = ln.split("\t")
    codes[p[1]] = (p[2], p[3])
SHAPE = {"XX": "X-X", "B": "B-shaped", "D": "D-shaped", "hook": None}
clean = lambda t: re.fullmatch(r"\d+", t or "") is not None


def keyval(tok):
    if tok in k23:
        return k23[tok], "letter"
    if tok in codes:
        return codes[tok][0], "word"
    return None, "unknown"


def add_key(tok, v, k):
    if tok not in c.key or c.key[tok][1] == "unknown":
        c.key[tok] = (v, k)

# images 0003-0004: ct/a.txt with the clerk's glosses (earlier collation)
gl = {}
for ln in read(T + "ct/a-clerk.tsv").splitlines()[1:]:
    p = ln.split("\t")
    if p[0] == "earlier collation":
        gl.setdefault((p[1], p[2]), []).append(p[4])
for ln in read(T + "ct/a.txt").splitlines():
    m = re.match(r"^(000[34])\.(\d\d)\t(.*)$", ln)
    if not m:
        continue
    img, line, body = m.groups()
    g = gl.get((img, line), [])
    toks = []
    for i, t in enumerate(body.split()):
        first = t.split("|")[0]
        unsure = ("?" in t) or ("|" in t)
        tok = first.replace("?", "") if clean(first.replace("?", "")) and "?" not in first else ("UNREAD" if not clean(first) else first)
        if "?" in first:
            tok = "UNREAD"
        kv, kk = keyval(tok)
        gloss = g[i] if i < len(g) else ""
        gq = gloss.endswith("?")
        gloss_c = gloss.rstrip("?")
        if kk == "letter":
            gv = gloss_c.lower() if (len(gloss_c) == 1 and gloss_c.isalpha()) else None
            v = gv if (unsure and gv) else kv
            sure = int((not unsure) and (not gq) and gv == kv)
            k = "letter"
        elif kk == "word":
            v, k = kv, "word"
            sure = int(not unsure and codes[tok][1] == "high")
        else:
            if len(gloss_c) == 1 and gloss_c.isalpha():
                v, k = gloss_c.lower(), "letter"
            elif gloss_c:
                v, k = gloss_c, "word"
            else:
                v, k = None, "unknown"
            sure = 0
        if tok == "UNREAD":
            add_key(tok, None, "unknown")
        else:
            add_key(tok, kv, kk)
        toks.append([tok, v, k, sure])
    c.add_line(toks, None)

# images 0005-0023: the collation table (both readers, literal output and edited reading)
rows = {}
for ln in read(T + "verification/agreement.tsv").splitlines()[1:]:
    p = ln.split("\t")
    img, line, posn, first, second, lit, ed = int(p[0]), int(p[1]), int(p[2]), p[3], p[4], p[5], p[6]
    rows.setdefault((img, line), []).append((posn, first, second, lit, ed))
for (img, line) in sorted(rows):
    if (img, line) == (10, 1) or (img, line) == (15, 1):
        c.add_break()        # text II begins on 0010, text III on 0015
    toks = []
    for posn, first, second, lit, ed in sorted(rows[(img, line)]):
        if ed == "[del]":
            continue          # cancelled ink
        if clean(first):
            tok = first
        elif clean(second):
            tok = second
        else:
            tok = None
        agree = (first == second) and clean(first) and lit == ed
        m1 = re.fullmatch(r"<([^>]*)>", ed)
        if re.fullmatch(r"[a-z]", ed):
            v, k = ed, "letter"
        elif re.fullmatch(r"\[[a-z]\]", ed):
            v, k = ed[1], "letter"; agree = False
        elif m1:
            inner = m1.group(1).rstrip("?")
            if inner in codes:
                v, k = codes[inner][0], "word"
                if codes[inner][1] != "high":
                    agree = False
            elif inner in SHAPE:
                tok = inner
                cv = codes.get(SHAPE[inner]) if SHAPE[inner] else None
                v, k = (cv[0], "word") if cv else (None, "unknown")
                agree = False
            else:
                v, k = None, "unknown"; agree = False
            if m1.group(1).endswith("?"):
                agree = False
        elif ed in ("[‡]", "[+]"):
            v, k = "", "null"; agree = False; tok = tok or "MARK"
        elif re.fullmatch(r"\[\d+\]", ed):
            v, k = keyval(ed[1:-1]); agree = False; tok = tok or ed[1:-1]
        else:
            v, k = None, "unknown"; agree = False
        if tok is None:
            tok = "UNREAD"
        kv, kk = keyval(tok)
        if tok in SHAPE or tok in ("UNREAD", "MARK"):
            add_key(tok, v if tok in SHAPE else (None if tok == "UNREAD" else ""), k if tok in SHAPE else ("unknown" if tok == "UNREAD" else "null"))
        else:
            add_key(tok, kv, kk)
        if kk == "letter" and k == "letter" and kv != v:
            certain = (first == second) and clean(first)
            if certain:
                v = kv          # certain figure: keep the key letter (the edited form is a correction of the writer)
            agree = False
        toks.append([tok, v, k, int(bool(agree))])
    c.add_line(toks, None)

c.meta.update({
    "title": "Probably the Hesse-Kassel chancery (Wilhelm V) to an unidentified commander: three military orders (Paderborn, Ruden, Westerwald)",
    "date": "[1633/34] (wrapper: 1633; pencil 1634 (16. Febr.))",
    "sender": "probably Wilhelm V of Hesse-Kassel or his chancery",
    "recipient": "unidentified",
    "language": "de",
    "system": "homophonic+nomenclator",
    "provenance": "The period decipherer's interlinear decipherment over the cipher (the gold follows the repo's collation of it position by position), with the two-digit alphabet of the period key 23 (HStAM 4 d Nr. 1218 image 0091) and word codes identified from period key 92.",
    "ledger_section": "deciph",
    "source_paths": [T + "ct/a.txt", T + "ct/a-clerk.tsv", T + "verification/agreement.tsv", T + "keys/key23-alphabet.tsv", T + "keys/key92-selected-rows.tsv", T + "NOTES.md"],
    "image_url": "https://digitalisate-he.arcinsys.de (HStAM 4 d Nr. 1218, images 0003-0023; DECODE R4452-R4454)",
    "agreement": None,
    "agreement_reason": "Gold here is taken from the repo's position-by-position collation (edited reading over the period decipherment), not from key.tsv applied mechanically; key.tsv gives key 23 / key 92 values, and where the edited reading differs from them the token has sure=0.",
    "notes": "Hessisches Staatsarchiv Marburg, Best. 4 d Nr. 1218. Two-digit homophonic alphabet (16-104) and three/four-digit word codes (Compagnie, Regiment, Paderborn, Ruden ...; kind word). Where the two readers differ (repo 'A|B') the first reading is the token, the value follows the edited/period reading, and sure=0. Where the figure is certain but the period/edited letter differs from key 23, the key letter is kept and sure=0. Positions the edited reading supplies ([t]) or doubts (<240?>) are sure=0; drawn place-name signs (XX, B, D, hook) are tokens of their own; cancelled ink ([del]) is dropped; marks without a letter ([‡], [+]) are kind null. Images 0003-0004 use the clerk's gloss column (ct/a-clerk.tsv). Texts I, II and III are separated by '|'. In gold.tsv the value is the period/edited letter, which differs from key.tsv on the sure=0 tokens.",
})
write_case(c, relabel_policy="never")

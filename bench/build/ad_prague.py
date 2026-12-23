import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/prague1611/"
c = Case("prague1611")
key = {}
for ln in read(T + "key/key.tsv").splitlines():
    if ln.startswith("#") or ln.startswith("sign"):
        continue
    p = ln.split("\t")
    if p[0].startswith("code "):
        key["c" + p[0][5:]] = (p[1], "word")
    else:
        key[p[0]] = (p[1], default_kind(p[1]))
c.key = dict(key)

PUNCT = set(".,;:()=")
for ln in read(T + "transcriptions/cipher_settled.txt").splitlines():
    if ln.startswith("== Letter") and c.lines:
        c.add_break()
    m = re.match(r"^(\d\d): (.*)$", ln)
    if not m:
        continue
    body = m.group(2)
    body = re.sub(r"\{del:[^}]*\}", " ", body)
    body = re.sub(r"\^\([^)]*\)", "", body)          # superscripts (abbreviation endings) dropped
    parts = re.split(r"\[clear:[^\]]*\]", body)
    for pi, part in enumerate(parts):
        if pi > 0:
            c.add_break()
        toks = []
        for word in part.split():
            if word == "ꝛꝛ":
                toks.append(["cꝛꝛ", key.get("code ꝛꝛ", (None,))[0] if False else "Prag", "word", 1, True])
                c.key["cꝛꝛ"] = ("Prag", "word")
                continue
            i = 0
            start = len(toks)
            while i < len(word):
                ch = word[i]
                if ch.isdigit():
                    j = i
                    while j < len(word) and word[j].isdigit():
                        j += 1
                    num = word[i:j]
                    # '7o?(0)' style: a digit read doubtfully as a letter
                    tok = "c" + num
                    v, k = key.get(tok, (None, "unknown"))
                    toks.append([tok, v, k, 1 if v else 0, False]); c.key.setdefault(tok, (v, k))
                    i = j; continue
                if ch in PUNCT:
                    i += 1; continue
                if word.startswith("?(", i):
                    j = word.index(")", i)
                    if toks and len(toks) > start:
                        toks[-1][3] = 0
                    i = j + 1; continue
                # combining marks: attach to previous char
                if unicodedata.combining(ch):
                    if toks:
                        toks[-1][0] += ch
                        v, k = key.get(toks[-1][0], (None, "unknown"))
                        toks[-1][1], toks[-1][2] = v, k
                        if k == "unknown": toks[-1][3] = 0
                    i += 1; continue
                if ch == "#":
                    toks.append(["UNREAD", None, "unknown", 0, False]); c.key["UNREAD"] = (None, "unknown")
                    i += 1; continue
                v, k = key.get(ch, (None, "unknown"))
                if k == "unknown":
                    c.key[ch] = (None, "unknown")
                toks.append([ch, v, k, 0 if k == "unknown" else 1, False])
                i += 1
            if len(toks) > start:
                toks[-1][4] = True
        c.add_line(toks, None)

c.meta.update({
    "title": "Unnamed writer at Prague (probably Maximilian von Trauttmansdorff) to an archduke, three letters",
    "date": "1611",
    "sender": "unnamed writer at Prague",
    "recipient": "addressed as E. F. D. (Euer Fürstliche Durchlaucht)",
    "language": "de",
    "system": "simple",
    "provenance": "The decipherment of the time written under every cipher block (letters 1-2 also printed by Hurter 1853); the table was rebuilt from letter 1's decipherment alone and carried unchanged to letters 2-3.",
    "ledger_section": "deciph",
    "source_paths": [T + "transcriptions/cipher_settled.txt", T + "key/key.tsv", T + "decryption/letter1_decode.tsv", T + "NOTES.md"],
    "image_url": None,
    "agreement": None,
    "agreement_reason": "The repo decryption files are word lists, not line aligned; not compared.",
    "notes": "Reciprocal letter-swap alphabet (a/o b/w c/x d/p e/k ...), a weak cipher with word division kept: ct_words.txt has the writer's word spaces. Code numbers (3, 6, 7, 8, 9, 11, 15 and the doubled 2-shaped sign for Prague) are tokens c3, c6 ... kind word. A sign the transcriber marked x?(y) (read x, alternative y) is sure=0; '#' (sign not read) is UNREAD. Superscript abbreviation endings, struck text and punctuation dropped; clear Latin and German replaced by '|'. Token names are the cipher letters as written (they are cipher signs, not plaintext values). The 2-shaped r (ꝛ) and 5-shaped sign are second forms (l and z).",
})
write_case(c, relabel_policy="never")

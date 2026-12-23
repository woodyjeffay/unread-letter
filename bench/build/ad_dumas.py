import os
import re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/dumas1777/"
c = Case("dumas1777")
pos = json.loads(read(T + "key/key_positions.json"))["positions"]
key = {}
for n, ch in pos.items():
    base = unicodedata.normalize("NFD", ch)[0].lower()
    if "a" <= base <= "z":
        key[n] = (base, "letter")
    elif ch == "&":
        key[n] = ("et", "word")
    else:
        key[n] = ("", "null")      # punctuation of the key text (hyphen, comma, full stop, apostrophe, *, ?)
c.key = dict(key)
DOCS = ["1776-04-30", "1776-05-14", "1777-11-28", "1778-02-24", "1778-06-14"]
for di, d in enumerate(DOCS):
    if di > 0:
        c.add_break()
    for ln in read(T + "transcriptions/reconciled/%s.txt" % d).splitlines():
        m = re.match(r"^(L\d+): (.*)$", ln)
        if not m:
            continue
        segs = re.split(r"\{[^}]*\}", m.group(2))
        for si, s in enumerate(segs):
            if si > 0:
                c.add_break()
            toks = []
            for t in s.split():
                if t == "#":
                    toks.append(["LOST", None, "unknown", 0]); c.key["LOST"] = (None, "unknown"); continue
                sure = 1
                if t.endswith("*"):
                    t = t[:-1]; sure = 0
                assert t.isdigit(), (d, t)
                v, k = key.get(t, (None, "unknown"))
                toks.append([t, v, k, sure if k != "unknown" else 0])
            c.add_line(toks, None)

c.meta.update({
    "title": "C. W. F. Dumas (The Hague) to the Committee of Secret Correspondence / Congress, five letters in his key-text cipher",
    "date": "30 Apr 1776 - 14 Jun 1778",
    "sender": "Charles-Guillaume-Frédéric Dumas",
    "recipient": "Committee of Secret Correspondence (later Committee for Foreign Affairs), Continental Congress",
    "language": "fr",
    "system": "homophonic",
    "provenance": "Dumas's own key and counting rule, set out in his letter of 30 April 1776 (each number 1-682 is a character position in 13 printed lines of his 1775 Vattel preface); most passages also carry the Committee decipherer's interlined letters of 1776-1779.",
    "ledger_section": "known",
    "source_paths": [T + "transcriptions/reconciled/%s.txt" % d for d in DOCS] + [T + "key/key_positions.json", T + "key/KEY.md", T + "key/keytext_1775.txt", T + "NOTES.md"],
    "image_url": "NARA, Papers of the Continental Congress item 93 vol. 1 (catalog 502964761); M332 roll 2 (464815090)",
    "agreement": None,
    "agreement_reason": "The key is a fixed position table (key_positions.json) and the repo has no line-aligned mechanical decryption for these files; the gold is that table applied directly.",
    "notes": "Extremely homophonic: up to 682 numbers, e alone has 129. Accents dropped; k and w do not occur in the key text (Dumas used c and v/vv). Numbers pointing at punctuation of the key text (hyphen used as dash or abbreviation mark, comma, full stop, apostrophe, '*', '?') are given kind null; '&' is kind word 'et'. '#' (lost number) became LOST; numbers the repo marks 'N*' (kept as written, emended in the reading: writer's slips) are sure=0. Plain words inside runs replaced by '|'. Mostly French; the cipher runs here were chosen from the French letters. The 30 April 1776 letter opens with low numbers in near-sequence (Dumas's own demonstration of the system).",
})
write_case(c)

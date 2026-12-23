import os
import re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benchlib import *

T = "targets/haga1623_1628/"
c = Case("haga1623_1628")
codes = {}
import glob, os
for f in sorted(glob.glob(rp(T + "*_reading.txt"))):
    for ln in open(f, encoding="utf-8"):
        if re.match(r"^# *\(\d+\)", ln):
            for m in re.finditer(r"\((\d+)\) ([^,]+)", ln):
                codes[m.group(1)] = m.group(2).strip().rstrip(".")
UNITS = ["4523_unitA", "4544_27nov_partial", "4543", "4546"]
for ui, u in enumerate(UNITS):
    if ui > 0:
        c.add_break()
    for ln in read(T + u + "_transcription.txt").splitlines():
        if ln.startswith("#"):
            continue
        m = re.match(r"^([A-Z]?\d\d) ?(.*)$", ln)
        if not m:
            continue
        body = re.sub(r"\s{2,}#.*$", "", m.group(2))
        toks = []
        i = 0
        while i < len(body):
            ch = body[i]
            mm = re.match(r"\(([0-9?]+)\)", body[i:])
            if ch == "(" and mm:
                j = i + len(mm.group(0)) - 1
                num = body[i + 1:j]
                sure = 0 if "?" in num else 1
                num = num.replace("?", "")
                v = codes.get(num)
                toks.append(["C" + num, v, "word" if v else "unknown", sure if v else 0])
                c.key["C" + num] = (v, "word" if v else "unknown")
                i = j + 1; continue
            if ch == "[":
                j = body.index("]", i)
                toks.append(["S|L", None, "unknown", 0]); c.key["S|L"] = (None, "unknown")
                i = j + 1; continue
            if ch == "?":
                if toks: toks[-1][3] = 0
                i += 1; continue
            if ch == "#":
                toks.append(["NOVAL", None, "unknown", 0]); c.key["NOVAL"] = (None, "unknown")
                i += 1; continue
            if "a" <= ch <= "z":
                toks.append([ch, ch, "letter", 1]); c.key[ch] = (ch, "letter")
            i += 1
        c.add_line(toks, None)

c.meta.update({
    "title": "Cornelis Haga (Constantinople) to the States General, four cipher dispatches",
    "date": "19 Aug 1623 - 22 Jul 1628",
    "sender": "Cornelis Haga, Dutch ambassador at Constantinople",
    "recipient": "States General",
    "language": "nl",
    "system": "homophonic+nomenclator",
    "provenance": "Haga's own cipher key of 1620 (DECODE key record R2118) applied unchanged; two of the four units (5 Sep 1626, 27 Nov 1627) were collated with the contemporary Dutch decipherments ('Translaet') in the same volumes.",
    "ledger_section": "known",
    "source_paths": [T + u + "_transcription.txt" for u in UNITS] + [T + u + "_reading.txt" for u in UNITS] + [T + "NOTES.md"],
    "image_url": "Nationaal Archief, NL-HaNA 1.01.02 inv. 6897-6899 (no image kept)",
    "agreement": None,
    "agreement_reason": "The repo transcribes each sign directly as its plain letter under the R2118 key, so there is no separate decryption file to compare against: key and transcription are one step.",
    "notes": "Simple substitution (24 signs; v serves u/v; plain 2 = s and looped 2 = l are different signs) with a numeric nomenclator in parentheses. The repo writes each sign as its key letter; here each letter became one token and all tokens were relabelled, so the sign identities are as in the repo but the assumption 'one key letter = one sign' is the repo's. Code values from the reading headers (meanings of codes 4, 44, 52, 59, 63, 64, 69 not given there: unknown). '[s|l]' ambiguous signs and '#' (sign the key does not give) are unknown; a sign followed by '?' is sure=0. Line-end '=' marks, punctuation and transcriber's comments dropped; spaces in some units are not used. 'system' is homophonic+nomenclator only because of the nomenclator: the letters are a simple substitution. Units: 5 Sep 1626 (4523 unit A), 27 Nov 1627, 19 Aug 1623 (4543 witness A), 22 Jul 1628 (4546), separated by '|'.",
})
write_case(c)

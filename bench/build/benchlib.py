"""Common writer for benchmark cases. Adapters build a Case and call write_case()."""
import json, os, re, difflib, unicodedata

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cases")
RAW = os.environ.get("BENCH_RAW", "bench_raw")  # folder holding targets/<name>/... fetched from the pinned commit
COMMIT = "8510d647ed703a6c658b5900052a164baa47a98e"
LICENCE = ("MIT (cyphersolver, Daniel Bourdeau and contributors) for transcription and key; "
           "manuscript images not included")

DIGRAPHS = {"ch", "sch", "st", "ss", "ll", "ff", "tt", "bb", "qu", "sp", "rr", "mm", "nn", "ck",
            "cc", "pp", "gg", "dd", "zz", "ij", "th", "sc"}


def rp(path):
    return os.path.join(RAW, path)


def read(path):
    with open(rp(path), encoding="utf-8") as f:
        return f.read()


def norm_letters(s):
    """lowercase a-z only, accents stripped, u=v i=j folded."""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if "a" <= c <= "z")
    return s.replace("v", "u").replace("j", "i").replace("y", "i")


def default_kind(value):
    if value is None:
        return "unknown"
    if value == "":
        return "null"
    v = value.lower()
    if len(v) == 1:
        return "letter"
    if v in DIGRAPHS:
        return "letter"
    return "word"


class Case:
    def __init__(self, cid):
        self.id = cid
        self.lines = []        # each: list of [tok, value, kind, sure] or the string "|"
        self.key = {}          # tok -> (value, kind)
        self.dec_lines = []    # repo decryption, list of strings aligned 1:1 with self.lines (None for '|')
        self.meta = {}
        self.word_sep = False  # True if the cipher itself divides words and we keep "/" as info? (never in ct)

    def add_break(self):
        if self.lines and self.lines[-1] == "|":
            return
        if not self.lines:
            return  # leading break carries no information
        self.lines.append("|")
        self.dec_lines.append(None)

    def add_line(self, toks, dec=None):
        """toks: list of [tok, value, kind, sure]"""
        if not toks:
            return
        for t in toks:
            assert t[0] and not re.search(r"\s", t[0]), t
            assert t[0] != "|", t
        self.lines.append(toks)
        self.dec_lines.append(dec)


def token_rows(case):
    rows = []
    for ln in case.lines:
        if ln == "|":
            continue
        rows.extend(ln)
    return rows


def leak_score(case):
    rows = [r for r in token_rows(case) if r[2] == "letter" and r[1]]
    if not rows:
        return 0.0
    hit = sum(1 for r in rows if r[0].lower().startswith(r[1][0].lower()) and r[0][0].isalpha())
    return hit / len(rows)


def relabel(case):
    """Replace token names with neutral s01.. in order of first appearance. Numeric tokens kept."""
    mapping = {}
    n = 0
    for r in token_rows(case):
        if r[0] not in mapping:
            n += 1
            mapping[r[0]] = "s%02d" % n
    for ln in case.lines:
        if ln == "|":
            continue
        for r in ln:
            r[0] = mapping[r[0]]
    case.key = {mapping[k]: v for k, v in case.key.items() if k in mapping}
    return mapping


def agreement(case):
    """Token-level agreement of gold (key applied) with the repo decryption text, line by line.
    A non-null token agrees if every character of its folded value is matched by difflib in the
    folded repo decryption of the same line."""
    tot = ok = 0
    for ln, dec in zip(case.lines, case.dec_lines):
        if ln == "|" or dec is None:
            continue
        spans = []
        g = ""
        for r in ln:
            if r[2] == "null" or not r[1]:
                spans.append(None)
                continue
            v = norm_letters(r[1])
            spans.append((len(g), len(g) + len(v)))
            g += v
        d = norm_letters(dec)
        sm = difflib.SequenceMatcher(None, g, d, autojunk=False)
        matched = [False] * len(g)
        for a, b, size in sm.get_matching_blocks():
            for i in range(a, a + size):
                matched[i] = True
        for sp in spans:
            if sp is None:
                continue
            tot += 1
            if sp[1] > sp[0] and all(matched[sp[0]:sp[1]]):
                ok += 1
    return (ok / tot) if tot else None, ok, tot


def write_case(case, relabel_policy="auto"):
    d = os.path.join(OUT, case.id)
    os.makedirs(d, exist_ok=True)
    while case.lines and case.lines[-1] == "|":
        case.lines.pop(); case.dec_lines.pop()
    agr, ok, tot = agreement(case)
    mapping = None
    ls = leak_score(case)
    if relabel_policy == "always" or (relabel_policy == "auto" and ls > 0.2):
        mapping = relabel(case)
    rows = token_rows(case)
    # ct.txt
    with open(os.path.join(d, "ct.txt"), "w") as f:
        for ln in case.lines:
            if ln == "|":
                f.write("|\n")
            else:
                f.write(" ".join(r[0] for r in ln) + "\n")
    # ct_words.txt: same tokens, with the writer's own word divisions as " / " (only if the source divides words)
    if any(len(r) > 4 and r[4] for r in rows):
        with open(os.path.join(d, "ct_words.txt"), "w") as f:
            for ln in case.lines:
                if ln == "|":
                    f.write("|\n"); continue
                parts = []
                for r in ln:
                    parts.append(r[0])
                    if len(r) > 4 and r[4]:
                        parts.append("/")
                if parts and parts[-1] == "/":
                    parts.pop()
                f.write(" ".join(parts) + "\n")
    # gold.tsv
    with open(os.path.join(d, "gold.tsv"), "w") as f:
        f.write("i\ttoken\tvalue\tkind\tsure\n")
        for i, r in enumerate(rows):
            f.write("%d\t%s\t%s\t%s\t%d\n" % (i, r[0], r[1] or "", r[2], r[3]))
    # key.tsv (only tokens that occur, plus any extra key rows given)
    used = []
    seen = set()
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0]); used.append(r[0])
    with open(os.path.join(d, "key.tsv"), "w") as f:
        f.write("token\tvalue\tkind\n")
        for t in used:
            v, k = case.key.get(t, ("", "unknown"))
            f.write("%s\t%s\t%s\n" % (t, v or "", k))
    if mapping:
        with open(os.path.join(d, "token_map.tsv"), "w") as f:
            f.write("token\trepo_token\n")
            for k, v in mapping.items():
                f.write("%s\t%s\n" % (v, k))
    # plaintext.txt
    with open(os.path.join(d, "plaintext.txt"), "w") as f:
        for ln in case.lines:
            if ln == "|":
                f.write("|\n"); continue
            out = []
            for r in ln:
                if r[2] == "null":
                    if len(r) > 4 and r[4]:
                        out.append(" ")
                    continue
                if r[2] == "unknown" or r[1] is None:
                    out.append("?")
                    if len(r) > 4 and r[4]:
                        out.append(" ")
                    continue
                if r[2] == "word":
                    out.append(" " + r[1].lower() + " ")
                else:
                    out.append(r[1].lower())
                if len(r) > 4 and r[4]:
                    out.append(" ")
            f.write(re.sub(r" +", " ", "".join(out)).strip() + "\n")
    n_letter = sum(1 for r in rows if r[2] == "letter")
    meta = dict(case.meta)
    meta.update({
        "id": case.id,
        "n_tokens": len(rows),
        "n_letter_tokens": n_letter,
        "n_distinct_tokens": len(set(r[0] for r in rows)),
        "n_sure": sum(1 for r in rows if r[3] == 1),
        "kinds": {k: sum(1 for r in rows if r[2] == k) for k in ("letter", "syllable", "word", "null", "unknown")},
        "source_commit": COMMIT,
        "licence": LICENCE,
    })
    if "agreement" not in meta:
        meta["agreement"] = round(agr, 4) if agr is not None else None
        meta["agreement_counts"] = {"tokens_compared": tot, "tokens_matching": ok,
                                    "method": "key.tsv applied to the transcription vs the repo's own decryption file, line by line, letters folded (case, accents, u=v, i=j=y), difflib alignment; nulls excluded"}
    meta["relabelled_tokens"] = bool(mapping)
    if mapping:
        meta["notes"] = (meta.get("notes", "") + " Token names were relabelled to neutral s01, s02 ... (order of first "
                         "appearance) because the repo names encode the values; token_map.tsv gives the repo name.").strip()
    order = ["id", "title", "date", "sender", "recipient", "language", "system", "n_tokens", "n_letter_tokens",
             "n_distinct_tokens", "n_sure", "kinds", "provenance", "ledger_section", "source_paths", "source_commit",
             "licence", "image_url", "agreement", "agreement_counts", "relabelled_tokens", "notes"]
    m2 = {k: meta[k] for k in order if k in meta}
    for k in meta:
        if k not in m2:
            m2[k] = meta[k]
    with open(os.path.join(d, "meta.json"), "w") as f:
        json.dump(m2, f, ensure_ascii=False, indent=1)
    print("%-24s tokens=%5d letters=%5d distinct=%4d sure=%5d agree=%s leak=%.2f relabel=%s kinds=%s" % (
        case.id, len(rows), n_letter, m2["n_distinct_tokens"], m2["n_sure"], m2["agreement"], ls,
        bool(mapping), m2["kinds"]))
    return m2


def mark_by_reading(case, read_lines, strip_brackets=True):
    """read_lines: list aligned with case.lines (None to skip). Tokens whose key output is not matched by the
    repo's edited reading of the same line get sure=0. Bracketed letters in the reading (letters the key does not
    give, or [..] unread) are removed first. Returns (matched, compared)."""
    tot = ok = 0
    for ln, rd in zip(case.lines, read_lines):
        if ln == "|" or rd is None:
            continue
        if strip_brackets:
            rd = re.sub(r"\[[^\]]*\]", "#", rd)
        spans = []
        g = ""
        for r in ln:
            if r[2] in ("null", "unknown") or not r[1]:
                spans.append(None); continue
            v = norm_letters(r[1])
            spans.append((len(g), len(g) + len(v)))
            g += v
        d = "#".join(norm_letters(x) for x in rd.split("#"))
        sm = difflib.SequenceMatcher(None, g, d, autojunk=False)
        matched = [False] * len(g)
        for a, b, size in sm.get_matching_blocks():
            for i in range(a, a + size):
                matched[i] = True
        for r, sp in zip(ln, spans):
            if sp is None:
                continue
            tot += 1
            if sp[1] > sp[0] and all(matched[sp[0]:sp[1]]):
                ok += 1
            else:
                r[3] = 0
    case.meta["reading_agreement"] = {"fraction": round(ok / tot, 4) if tot else None, "tokens_compared": tot,
                                      "tokens_matching": ok,
                                      "method": "key output vs the repo's edited reading (letters the reading marks as not given by the key removed); non-matching tokens set sure=0"}
    return ok, tot

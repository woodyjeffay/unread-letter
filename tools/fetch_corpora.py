"""Fetch the period corpora listed in corpora/sources.json into corpora/raw/<lang>.txt.

Usage: python3 tools/fetch_corpora.py [lang ...]
Only public sources are used (Project Gutenberg, Internet Archive full text, The Latin Library mirror).
"""
import json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'unread-letter-corpus/0.1 (historical cipher research)'}
IT_WORDS = set('che di il per non con del della alla questo quello essere sono come piu anche hanno gli delli nelle sopra hora'.split())
FR_WORDS = set('les des est que qui une dans pour avec sont mais nous vous leur cette avoir estre ont aux'.split())
DE_WORDS = set('und der die das nicht ist ich zu den von mit sich des auf fur dem eine ein auch'.split())


def get(url):
    err = None
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read().decode('utf-8', 'replace')
        except Exception as e:  # network hiccups: retry with backoff
            err = e
            time.sleep(3 * (k + 1))
    raise RuntimeError(f'{url}: {err}')


def strip_gutenberg(t):
    a = re.search(r'\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n', t)
    b = re.search(r'\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG', t)
    return t[a.end() if a else 0:b.start() if b else len(t)]


def gutenberg(i):
    for url in (f'https://www.gutenberg.org/cache/epub/{i}/pg{i}.txt', f'https://www.gutenberg.org/files/{i}/{i}-0.txt'):
        try:
            return strip_gutenberg(get(url))
        except RuntimeError:
            continue
    raise RuntimeError(f'gutenberg {i} unavailable')


def ia(i):
    t = get(f'https://archive.org/download/{i}/{i}_djvu.txt')
    return re.sub(r'-\s*\n\s*(?=[a-zà-ü])', '', t)          # join words hyphenated across OCR lines


def keep_italian(t):
    out = []
    for line in t.split('\n'):
        w = re.findall(r'[a-zà-ü]+', line.lower())
        if len(w) >= 6 and sum(x in IT_WORDS for x in w) >= 2 and not any(x in DE_WORDS or x in FR_WORDS for x in w):
            out.append(line)
    return '\n'.join(out)


def main(langs):
    src = json.load(open(os.path.join(ROOT, 'corpora', 'sources.json')))
    os.makedirs(os.path.join(ROOT, 'corpora', 'raw'), exist_ok=True)
    for lang in langs or [k for k in src if not k.startswith('_')]:
        r = src[lang]
        parts, log = [], []
        for i in r.get('gutenberg', []):
            try:
                parts.append(gutenberg(i)); log.append(f'gutenberg {i} ok')
            except RuntimeError as e:
                log.append(f'gutenberg {i} FAILED {e}')
        for i in r.get('ia', []):
            try:
                t = ia(i)
                parts.append(keep_italian(t) if r.get('filter') == 'it' else t); log.append(f'ia {i} ok')
            except RuntimeError as e:
                log.append(f'ia {i} FAILED {e}')
        for u in r.get('url', []):
            try:
                parts.append(get(u)); log.append(f'url {u} ok')
            except RuntimeError as e:
                log.append(f'url {u} FAILED {e}')
        text = '\n'.join(parts)
        open(os.path.join(ROOT, 'corpora', 'raw', f'{lang}.txt'), 'w').write(text)
        print(lang, len(text), 'chars;', sum('ok' in x for x in log), 'ok,', sum('FAILED' in x for x in log), 'failed', flush=True)
        for x in log:
            if 'FAILED' in x:
                print('   ', x, flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])

"""Text normalization and per-clip scores: WER, formatted WER, number values, faithfulness checks.

Usage as a script:  python3 scoring/score.py "reference text" "app output"
"""
import re
import sys
import unicodedata


def edits(a, b):
    """Minimum number of substitutions + deletions + insertions turning token list a into b."""
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            cur = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
            prev = cur
    return d[len(b)]


# Indonesian scale words, so "5 juta" and "5.000.000" compare equal.
SCALE = {'triliun': 10**12, 'miliar': 10**9, 'juta': 10**6, 'ribu': 10**3}


def numnorm(s):
    """Unify how numbers are written: thousands separators removed, decimal comma -> point,
    ordinals and trailing periods stripped, Indonesian scale words expanded, 'Rp' dropped."""
    s = unicodedata.normalize('NFKC', s).replace('\u202f', ' ').replace('\u2019', "'")
    s = re.sub(r'(?i)\brp\.?\s?(?=\d)', '', s)
    for _ in range(4):
        s = re.sub(r'(\d)[., ](?=\d{3}\b)', r'\1', s)
    s = re.sub(r'(\d)-(?=\d)', r'\1', s)
    s = re.sub(r'(\d),(\d)', r'\1.\2', s)
    s = re.sub(r'(\d+)(st|nd|rd|th)\b', r'\1', s)
    s = re.sub(r'(\d)\.(?=\s|$)', r'\1', s)
    s = re.sub(r'(?i)\b(\d+(?:\.\d+)?)\s*(triliun|miliar|juta|ribu)\b',
               lambda m: str(int(float(m.group(1)) * SCALE[m.group(2).lower()])), s)
    return s


CURRENCY_WORDS = {'rupiah', 'rp', 'euro', 'euros', 'lira', 'tl', 'dollars', 'dollar'}


def wtoks(s):
    """Tokens for WER: lowercase, no punctuation (except inside numbers), no apostrophes,
    currency words dropped, a few unit spellings unified."""
    s = numnorm(s).lower().replace("'", '').replace('%', ' percent ')
    s = re.sub(r'\b(por ciento|pour cent|prozent)\b', 'percent', s)
    s = re.sub(r'\bp\.?\s?m\.?\b', 'pm', s)
    s = re.sub(r'\ba\.?\s?m\.?(?=\s|$)', 'am', s)
    s = re.sub(r'\bheures?\b', 'h', s)
    s = re.sub(r'[^\w\s.:]', ' ', s)
    s = re.sub(r'(?<!\d)[.:]|[.:](?!\d)', ' ', s)
    return [t for t in s.split() if t not in CURRENCY_WORDS and t != '\u20ac']


def ftoks(s):
    """Tokens for formatted WER: case kept; , ? ! ; are tokens of their own; a final period stays
    attached to its word; number separators unified by numnorm."""
    s = numnorm(s).replace("'", '')
    return re.findall(r"[\w.:]+|[,?!;]|(?<=\w)\.", s)


# Accepted spellings of 9 Indonesian religious phrases (clip ids containing 'religion').
RELIGION = [r'\ballah\b', r'\b(swt|subhanahu wa ?ta ?ala)\b', r'\binayah', r'\b(selawat|shalawat|salawat|sholawat)\b',
            r'\bnabi muhammad\b', r'\b(saw|shallallahu|sallallahu|salallahu)', r'\btabiin\b', r'\btabi(ut|it|at)? tabiin\b',
            r'\b(yaumul|yawmul) (kiamah|qiyamah|kiamat|qiamah)\b']
THANKS = r'terima kasih|thank you|thanks'


def number_found(value, hyp):
    """A number value counts when it appears, by value, in the normalized output.
    'tel:' values are phone numbers and may be written with any grouping."""
    hn = ' '.join(wtoks(hyp))
    if value.startswith('tel:'):
        return value[4:] in re.sub(r'(?<=\d)[\s-]+(?=\d)', '', hn)
    return bool(re.search(r'(?<![\d.])' + re.escape(value) + r'(?![\d])', hn))


def score_clip(clip, hyp):
    """clip: one entry of data/manifest.json. hyp: the app's text ('' if nothing was inserted).
    Returns error counts (err/n for WER, ferr/fn for formatted WER) and the optional checks."""
    hyp = hyp or ''
    cid = clip['id']
    o = {}
    rw, hw = wtoks(clip['reference_formatted']), wtoks(hyp)
    o['err'], o['n'] = edits(rw, hw), len(rw)
    rf, hf = ftoks(clip['reference_formatted']), ftoks(hyp)
    o['ferr'], o['fn'] = edits(rf, hf), len(rf)
    if clip.get('number_values'):
        o['num_ok'] = sum(number_found(v, hyp) for v in clip['number_values'])
        o['num_n'] = len(clip['number_values'])
    if 'religion' in cid:
        h = ' '.join(wtoks(hyp)).replace('-', ' ')
        o['rel_ok'] = sum(1 for p in RELIGION if re.search(p, h))
        o['rel_n'] = len(RELIGION)
    if clip.get('noise_only'):
        o['noise_words'] = len(wtoks(hyp))
    if cid.endswith('.ghost'):
        tk, rk = ' '.join(wtoks(hyp)), ' '.join(wtoks(clip['reference_formatted']))
        o['extra_thanks'] = len(re.findall(THANKS, tk)) - len(re.findall(THANKS, rk))
    return o


if __name__ == '__main__':
    ref, hyp = sys.argv[1], sys.argv[2]
    w = edits(wtoks(ref), wtoks(hyp)), len(wtoks(ref))
    f = edits(ftoks(ref), ftoks(hyp)), len(ftoks(ref))
    print(f'WER  {100 * w[0] / w[1]:.1f}%  ({w[0]} errors / {w[1]} words)')
    print(f'fWER {100 * f[0] / f[1]:.1f}%  ({f[0]} errors / {f[1]} tokens)')

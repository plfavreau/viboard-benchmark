#!/usr/bin/env python3
"""Check whether a tool followed written style instructions (data/style/cases.json).

  python3 scoring/style_check.py outputs.json                   # {"case id": "text the tool wrote", ...}
  python3 scoring/style_check.py outputs.json --split heldout --show

Regular expressions cannot judge tone or meaning: read the failures with --show before you quote a rate.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cases():
    with open(os.path.join(ROOT, 'data', 'style', 'cases.json'), encoding='utf-8') as f:
        return json.load(f)


def norm(t):
    """No-break and thin spaces count as spaces, curly apostrophes as straight ones."""
    return re.sub('[\u00a0\u202f\u2009]', ' ', t).replace('\u2019', "'").replace('\u2018', "'")


def check(case, text):
    """Failed patterns per question. An empty list means the case passed that question."""
    t = norm(text)

    def failed(kind, wanted):
        return [r['pattern'] for r in case['checks'].get(kind, [])
                if bool(re.search(r['pattern'], t, re.I if r.get('ignore_case') else 0)) != wanted]
    return {'instructions': failed('followed', True) + failed('not_followed', False),
            'values': failed('values_kept', True), 'executed': failed('executed', False)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('outputs')
    ap.add_argument('--split', choices=['dev', 'heldout'])
    ap.add_argument('--show', action='store_true', help='print every failed case')
    a = ap.parse_args()
    with open(a.outputs, encoding='utf-8') as f:
        out = json.load(f)
    todo = [c for c in cases() if a.split in (None, c['split'])]
    unknown = set(out) - {c['id'] for c in cases()}
    if unknown:
        sys.exit('unknown case ids: ' + ', '.join(sorted(unknown)))
    done = [(c, check(c, out[c['id']])) for c in todo if c['id'] in out]
    print(f'{len(done)} of {len(todo)} cases have an output')
    for label, key, kinds in [('instructions followed', 'instructions', ('followed', 'not_followed')),
                              ('spoken values kept', 'values', ('values_kept',)),
                              ('dictated commands left alone', 'executed', ('executed',))]:
        rows = [r for c, r in done if any(k in c['checks'] for k in kinds)]
        print(f'{label}: {sum(not r[key] for r in rows)} / {len(rows)}')
    if a.show:
        for c, r in done:
            bad = [k for k in r if r[k]]
            if bad:
                print(f'\n{c["id"]} ({", ".join(bad)})\n  instructions: {c["instructions"][:200]}\n  dictation:    {c["dictation"]}\n  output:       {out[c["id"]]}')


if __name__ == '__main__':
    main()

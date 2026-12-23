#!/usr/bin/env python3
"""Re-score every app from results/ and print the tables of the article.

  python3 scoring/rescore.py                 # accuracy on the 107 scored clips + paired comparisons + latency
  python3 scoring/rescore.py --base viboard-2.5.3 --results results/accuracy
  python3 scoring/rescore.py --add my-app.json   # score your own run (same format as results/accuracy/*.json)
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score_clip  # noqa: E402
from stats import boot_ci, paired_diff, pooled  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    d = json.load(open(path))
    return os.path.splitext(os.path.basename(path))[0], d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest', default=os.path.join(ROOT, 'data', 'manifest.json'))
    ap.add_argument('--results', default=os.path.join(ROOT, 'results', 'accuracy'))
    ap.add_argument('--base', default='viboard-2.5.3')
    ap.add_argument('--add', nargs='*', default=[])
    a = ap.parse_args()

    clips = json.load(open(a.manifest))
    speech = [c for c in clips if c['scored']]
    runs = dict(load(p) for p in sorted(glob.glob(os.path.join(a.results, '*.json'))) + a.add)

    def rows(name, ids=None):
        R = runs[name]['clips']
        return [score_clip(c, R[c['id']]['text']) for c in speech if c['id'] in R and (ids is None or c['id'] in ids)]

    f1 = lambda v: f'{v:.1f}'
    from score import wtoks
    print(f'Scored speech clips: {len(speech)}, reference words: {sum(len(wtoks(c["reference_formatted"])) for c in speech)}\n')
    print('| Run | Clips | WER % [95% CI] | fWER % [95% CI] | Numbers right | Religious phrases | Words on noise | Empty |')
    print('|---|---|---|---|---|---|---|---|')
    for name in runs:
        R = runs[name]['clips']
        rs = rows(name)
        allr = [score_clip(c, R[c['id']]['text']) for c in clips if c['id'] in R and c['scored'] or (c['id'] in R and c['noise_only'])]
        ci = boot_ci(rs, lambda s: pooled(s))
        cif = boot_ci(rs, lambda s: pooled(s, 'ferr', 'fn'))
        num = sum(r.get('num_ok', 0) for r in allr), sum(r.get('num_n', 0) for r in allr)
        rel = sum(r.get('rel_ok', 0) for r in allr), sum(r.get('rel_n', 0) for r in allr)
        noise = sum(r.get('noise_words', 0) for r in allr)
        empty = sum(1 for c in speech if c['id'] in R and not R[c['id']]['text'])
        print(f'| {name} | {len(rs)} | {f1(pooled(rs))} [{f1(ci[0])}, {f1(ci[1])}] | {f1(pooled(rs, "ferr", "fn"))} '
              f'[{f1(cif[0])}, {f1(cif[1])}] | {num[0]} / {num[1]} | {rel[0]} / {rel[1]} | {noise} | {empty} |')

    if a.base in runs:
        print(f'\nPaired with {a.base} on shared clips (positive = more errors than {a.base}), 4,000 resamples:\n')
        print('| Run | Shared clips | WER diff [95% CI] | fWER diff [95% CI] |')
        print('|---|---|---|---|')
        B = runs[a.base]['clips']
        for name in runs:
            if name == a.base: continue
            R = runs[name]['clips']
            ids = [c['id'] for c in speech if c['id'] in R and c['id'] in B]
            A_, B_ = rows(name, set(ids)), rows(a.base, set(ids))
            d, ci = paired_diff(A_, B_)
            df, cif = paired_diff(A_, B_, 'ferr', 'fn')
            print(f'| {name} | {len(ids)} | {d:+.1f} [{ci[0]:+.1f}, {ci[1]:+.1f}] | {df:+.1f} [{cif[0]:+.1f}, {cif[1]:+.1f}] |')

    latency(clips)


def latency(clips):
    """Same order of random draws as the original analysis (one seed, Viboard first, then length
    bands, then Wispr Flow, then the paired difference), so the intervals match the article."""
    import random
    import statistics as st
    from stats import percentile
    dur = {c['id']: c['duration_s'] for c in clips}
    files = [('Viboard 2.5.1 dev', 'viboard-2.5.1-dev.json'), ('Wispr Flow 2.8.8', 'wispr-flow.json')]
    D = {}
    for name, f in files:
        p = os.path.join(ROOT, 'results', 'latency', f)
        if not os.path.exists(p): return
        D[name] = {c: v['stop_to_text_s'] for c, v in json.load(open(p))['clips'].items() if v.get('stop_to_text_s') is not None}
    random.seed(11)

    def ci(xs, n=4000):
        bs = sorted(st.median(random.choices(xs, k=len(xs))) for _ in range(n))
        return bs[int(.025 * n)], bs[int(.975 * n)]
    bands = [('short (<15 s)', 0, 15), ('medium (15-25 s)', 15, 25), ('long (>=25 s)', 25, 999)]
    print('\nStop tap to text on screen (video), seconds: median [95% CI]\n')
    print('| App | All clips | p90 | Under 1 s | ' + ' | '.join(b[0] for b in bands) + ' |')
    print('|---|---|---|---|' + '---|' * len(bands))
    for name, _ in files:
        xs = list(D[name].values())
        lo, hi = ci(xs)
        row = [name, f'{st.median(xs):.2f} [{lo:.2f}, {hi:.2f}] (n={len(xs)})', f'{percentile(xs, .9):.2f}',
               f'{sum(x < 1 for x in xs) / len(xs):.0%}']
        for _, a, b in bands:
            ys = [v for c, v in D[name].items() if a <= dur[c] < b]
            if len(ys) < 3: row.append('-'); continue
            l2, h2 = ci(ys); row.append(f'{st.median(ys):.2f} [{l2:.2f}, {h2:.2f}] (n={len(ys)})')
        print('| ' + ' | '.join(row) + ' |')
    V, W = D[files[0][0]], D[files[1][0]]
    sh = [c for c in V if c in W]
    d = lambda s: st.median([W[c] for c in s]) - st.median([V[c] for c in s])
    bs = sorted(d(random.choices(sh, k=len(sh))) for _ in range(4000))
    print(f'\nPaired ({len(sh)} clips): Wispr Flow median - Viboard median = {d(sh):+.2f} s, 95% CI [{bs[100]:+.2f}, {bs[3899]:+.2f}]')

if __name__ == '__main__':
    main()

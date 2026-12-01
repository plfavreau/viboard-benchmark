"""Pooled rates, clip bootstrap confidence intervals and latency summaries."""
import random


def pooled(rows, k='err', n='n'):
    """Ratio of sums over clips, in %: 100 * sum(errors) / sum(reference tokens)."""
    t = sum(r[n] for r in rows)
    return 100 * sum(r[k] for r in rows) / t if t else None


def boot_ci(rows, f, reps=4000, seed=1):
    """95% percentile interval of statistic f over clips resampled with replacement."""
    random.seed(seed)
    bs = sorted(f([random.choice(rows) for _ in rows]) for _ in range(reps))
    return bs[int(.025 * reps)], bs[int(.975 * reps)]


def paired_diff(a_rows, b_rows, k='err', n='n', reps=4000, seed=1):
    """Paired difference in pooled rate, A minus B, on the same clips (same order in both lists),
    with its 95% paired clip bootstrap interval. Positive = A made more errors."""
    E = [(a[k], b[k], a[n]) for a, b in zip(a_rows, b_rows)]

    def d(sample):
        return 100 * (sum(x[0] for x in sample) - sum(x[1] for x in sample)) / sum(x[2] for x in sample)
    random.seed(seed)
    bs = sorted(d([random.choice(E) for _ in E]) for _ in range(reps))
    return d(E), (bs[int(.025 * reps)], bs[int(.975 * reps)])


def percentile(xs, p):
    """Linear interpolation between order statistics (numpy's default)."""
    xs = sorted(xs)
    h = (len(xs) - 1) * p
    k = int(h)
    return xs[k] if k + 1 >= len(xs) else xs[k] + (h - k) * (xs[k + 1] - xs[k])

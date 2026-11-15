"""Search the seed-42 NumPy streams for the three columns that replay.py does not reproduce.

For each column, and for every stream offset 0..(N - n), the rank (Spearman) correlation between the column
and the n consecutive draws from that offset is computed, on the standard-normal stream and on the
random_sample (uniform) stream of np.random.RandomState(42). Rank correlation is unchanged by any increasing
transformation of the draws, so a column that is a monotone function of a stream block would show |rho| near 1.
For comparison, the columns that replay.py does reproduce are searched too (Pearson, normal stream).
Run from the repo root:  python screen/stream_search.py > screen/stream_search_output.txt
"""
import csv
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(next(ROOT.glob('PLOS-One-*.csv')), encoding='utf-8')))
z = np.random.RandomState(42).standard_normal(6000)
u = np.random.RandomState(42).random_sample(6000)


def zs(x):
    return (x - x.mean()) / x.std()


def best(col, s, rank):
    n = len(col)
    c = zs(rankdata(col) if rank else col)
    top = (0.0, -1)
    for o in range(len(s) - n):
        w = s[o:o + n]
        r = (c * zs(rankdata(w) if rank else w)).mean()
        if abs(r) > abs(top[0]):
            top = (r, o)
    return top


for group, col, kind in [('Cases', 'HDL-C', 'not reproduced'), ('Cases', 'serum-vit D', 'not reproduced'),
                         ('Controls', 'serum-vit D', 'not reproduced'),
                         ('Cases', 'LDL-C', 'reproduced (control)'), ('Controls', 'LDL-C', 'reproduced (control)')]:
    x = np.array([float(r[col]) for r in rows if r['sheet'] == group])
    rho_z, o_z = best(x, z, True)
    rho_u, o_u = best(x, u, True)
    print(f'{group:9s} {col:12s} ({kind}): best rank correlation normal stream {rho_z:+.3f} at offset {o_z}; '
          f'uniform stream {rho_u:+.3f} at offset {o_u}')

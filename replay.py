"""Regenerate the values of S2 File (pone.0337523.s002.xlsx) that a seeded NumPy normal stream reproduces.

Uses NumPy only. Every column below is `a + b * z` (z = standard normal draws of
np.random.RandomState(42)), optionally clipped to [lo, hi] and printed rounded to `decimals`
(None = stored unrounded; 0 = whole numbers). Each column reads n consecutive draws from its own
stream position `offset`. Writes compare.csv; exits non-zero unless every claimed cell is reproduced.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV = HERE / 'PLOS-One-2025-PMC12633872-10.1371--journal.pone.0337523-vitamin-d-receptor-obesity.csv'

# group -> column -> (stream offset, a, b, lo, hi, decimals)
SPEC = {
    'Cases': {   # n = 124
        'Age':               (1488, 40.01, 13.02, 18.0, 65.0, 0),
        'Total cholesterol': (1612, 5.95, 1.06, None, None, None),
        'Triglyceride':      (1736, 1.41, 3.06, 0.01, None, None),
        'LDL-C':             (1860, 3.29, 0.68, None, None, None),
        'VDR':               (2108, 2.51, 0.36, None, None, None),
    },
    'Controls': {   # n = 126
        'Age':               (630, 38.0, 17.97, 18.0, 65.0, 0),
        'Total cholesterol': (756, 5.01, 0.92, None, None, 3),
        'Triglyceride':      (882, 1.09, 0.51, None, None, 3),
        'HDL-C':             (1008, 1.38, 0.41, None, None, 3),
        'LDL-C':             (1134, 2.85, 0.89, None, None, 3),
        'VDR':               (1386, 5.03, 0.46, None, None, 3),
    },
}
# Published cells that the recipe does not reproduce (listed in the README under "Not explained").
NOT_CLAIMED = {('Controls', 'CON52', 'Triglyceride'), ('Controls', 'CON96', 'Triglyceride')}
COLUMNS = ['Age', 'Total cholesterol', 'Triglyceride', 'HDL-C', 'LDL-C', 'VDR']
TOL_UNROUNDED = 1e-12

z = np.random.RandomState(42).standard_normal(2232)

rows = [r for r in csv.DictReader(open(CSV, encoding='utf-8'))]
out, tally, bad = [], {}, []
for group, cols in SPEC.items():
    grp = [r for r in rows if r['sheet'] == group]
    n = len(grp)
    for r_i, r in enumerate(grp):
        rec = {'sheet': group, 'row': r_i + 2, 'ID': r['ID']}
        for col in COLUMNS:
            if col not in cols:
                rec[f'{col}_published'] = rec[f'{col}_generated'] = rec[f'{col}_diff'] = ''
                continue
            off, a, b, lo, hi, dec = cols[col]
            raw = a + b * z[off + r_i]
            gen = raw
            if lo is not None:
                gen = max(gen, lo)
            if hi is not None:
                gen = min(gen, hi)
            pub = float(r[col])
            expect = gen if dec is None else float(np.round(gen, dec))
            ok = abs(pub - expect) <= (TOL_UNROUNDED if dec is None else 1e-9)
            claimed = (group, r['ID'], col) not in NOT_CLAIMED
            t = tally.setdefault((group, col), [0, 0, 0])
            t[1] += claimed
            t[0] += ok and claimed
            t[2] += gen != raw   # held at a clipping bound
            if claimed and not ok:
                bad.append((group, r['ID'], col, pub, gen))
            d = pub - gen
            rec[f'{col}_published'] = r[col]
            rec[f'{col}_generated'] = repr(float(gen))
            rec[f'{col}_diff'] = '0' if d == 0 else f'{d:.2e}'
        out.append(rec)
    assert n == (124 if group == 'Cases' else 126)

fields = ['sheet', 'row', 'ID'] + [f'{c}_{s}' for c in COLUMNS for s in ('published', 'generated', 'diff')]
with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fields)
    w.writeheader()
    w.writerows(out)

total_ok = total = 0
for (group, col), (k_ok, k_n, k_clip) in tally.items():
    print(f'{group:9s} {col:18s} {k_ok} of {k_n} claimed cells reproduced'
          + (f' ({k_clip} of them held at the clipping bound)' if k_clip else ''))
    total_ok += k_ok
    total += k_n
for g, i, c, p, gen in bad:
    print('MISMATCH', g, i, c, p, gen)
nc = len(NOT_CLAIMED)
print(f'\n{total_ok} of {total} claimed cells reproduced ({nc} further published cells listed as not reproduced; '
      f'3 columns not replayed: see README).')
sys.exit(0 if total_ok == total else 1)

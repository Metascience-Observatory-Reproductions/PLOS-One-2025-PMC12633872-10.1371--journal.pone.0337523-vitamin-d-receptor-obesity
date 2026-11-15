"""Consistency checks on S2 File that need no random number generator.

Reads the transcribed values (the repo's CSV) and compares them with what the article prints in Table 2 and
the Results text. Needs numpy and scipy.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
CSV = HERE / 'PLOS-One-2025-PMC12633872-10.1371--journal.pone.0337523-vitamin-d-receptor-obesity.csv'
COLS = ['Age', 'Total cholesterol', 'Triglyceride', 'HDL-C', 'LDL-C', 'serum-vit D', 'VDR']
rows = list(csv.DictReader(open(CSV, encoding='utf-8')))
D = {g: {c: np.array([float(r[c]) for r in rows if r['sheet'] == g]) for c in COLS} for g in ('Cases', 'Controls')}
RAW = {g: {c: [r[c] for r in rows if r['sheet'] == g] for c in COLS} for g in ('Cases', 'Controls')}
cs, ct = D['Cases'], D['Controls']

print('1. Table 2 / Results text (printed) vs recomputed from S2 File (n = %d cases, %d controls; Table 2: 124, 126)'
      % (len(cs['Age']), len(ct['Age'])))
printed = {   # (cases mean, cases SD, controls mean, controls SD, |t|) as printed in Table 2 or the Results text
    'Age': (40.16, 12.84, 36.83, 15.11, 1.88),
    'Total cholesterol': (6.16, 0.98, 5.15, 0.86, 8.68),
    'Triglyceride': (1.96, 0.19, 1.17, 0.46, 4.07),
    'HDL-C': (1.37, 0.44, 1.45, 0.41, 1.67),
    'LDL-C': (3.31, 0.71, 2.86, 0.95, 4.22),
    'serum-vit D': (14.40, 5.80, 32.44, 5.49, None),
    'VDR': (2.51, 0.35, 5.14, 0.45, None),
}
for c, p in printed.items():
    a, b = cs[c], ct[c]
    t = stats.ttest_ind(a, b).statistic
    mine = (a.mean(), a.std(ddof=1), b.mean(), b.std(ddof=1))
    names = ('cases mean', 'cases SD', 'controls mean', 'controls SD')
    diff = [n for n, m, q in zip(names, mine, p[:4]) if abs(m - q) > 0.0051]   # printed value is within rounding of the recomputed one
    print(f'   {c:18s} printed {p[0]:.2f}+-{p[1]:.2f} | {p[2]:.2f}+-{p[3]:.2f}   recomputed {mine[0]:.3f}+-{mine[1]:.3f} | '
          f'{mine[2]:.3f}+-{mine[3]:.3f}   |t| {abs(t):.2f}' + ('' if p[4] is None else f' (printed {p[4]})')
          + ('   all four equal at the printed precision' if not diff else '   differs: ' + ', '.join(diff)))

print('\n2. Cases Triglyceride: Table 2 prints "1.96 +- 0.19"; the sheet gives SD %.3f (mean %.3f). Controls SD %.3f.'
      % (cs['Triglyceride'].std(ddof=1), cs['Triglyceride'].mean(), ct['Triglyceride'].std(ddof=1)))
print('   Cases Triglyceride values equal to exactly 0.01: %d of %d (Controls: %d); smallest other Cases value %.3f'
      % ((cs['Triglyceride'] == 0.01).sum(), len(cs['Triglyceride']), (ct['Triglyceride'] == 0.01).sum(),
         cs['Triglyceride'][cs['Triglyceride'] > 0.01].min()))

print('\n3. Serum vitamin D categories (Table 2: cases 81 / 35 / 8, controls 6 / 16 / 104 for Deficient / Insufficient / Sufficient)')
v, w = cs['serum-vit D'], ct['serum-vit D']
count = lambda x, t1, t2: (int((x < t1).sum()), int(((x >= t1) & (x < t2)).sum()), int((x >= t2).sum()))
print('   cut-offs <20 / 20-<30 / >=30 ng/ml: cases %s, controls %s' % (count(v, 20, 30), count(w, 20, 30)))
grid = np.arange(5, 50.01, 0.25)
hits = [(t1, t2) for t1 in grid for t2 in grid if t2 >= t1 and count(v, t1, t2) == (81, 35, 8) and count(w, t1, t2) == (6, 16, 104)]
hc = [(t1, t2) for t1 in grid for t2 in grid if t2 >= t1 and count(v, t1, t2) == (81, 35, 8)]
hk = [(t1, t2) for t1 in grid for t2 in grid if t2 >= t1 and count(w, t1, t2) == (6, 16, 104)]
print('   cut-off pairs on a 0.25 ng/ml grid giving both printed rows: %d; cases row alone: %d; controls row alone: %d'
      % (len(hits), len(hc), len(hk)))
print('   Shapiro-Wilk p (the Methods say normality was tested): cases %.2g, controls %.2g'
      % (stats.shapiro(v).pvalue, stats.shapiro(w).pvalue))

print('\n4. Stored precision (decimal places in the workbook cell text)')
for g in ('Cases', 'Controls'):
    s = []
    for c in COLS:
        dec = [len(x.split('.')[1]) if '.' in x else 0 for x in RAW[g][c]]
        s.append(f'{c}: max {max(dec)}' + (' (all <= 3)' if max(dec) <= 3 else ''))
    print(f'   {g}: ' + '; '.join(s))

print('\n5. Age: inclusion criterion "aged between 18-65 years" (Methods)')
for g in ('Cases', 'Controls'):
    a = D[g]['Age']
    print(f'   {g}: min {a.min():.0f}, max {a.max():.0f}, equal to 18: {(a == 18).sum()}, equal to 65: {(a == 65).sum()}, whole numbers: {bool(np.all(a == np.round(a)))}')

print('\n6. Lipid panel rows (mmol/L)')
for g in ('Cases', 'Controls'):
    d = D[g]
    print(f'   {g}: LDL-C + HDL-C > Total cholesterol in {(d["LDL-C"] + d["HDL-C"] > d["Total cholesterol"]).sum()} of {len(d["Age"])} rows; '
          f'LDL-C > Total cholesterol in {(d["LDL-C"] > d["Total cholesterol"]).sum()}; '
          f'r(Total cholesterol, LDL-C) = {np.corrcoef(d["Total cholesterol"], d["LDL-C"])[0, 1]:.2f}')

print('\n7. Correlations between columns (Pearson, within each sheet)')
for g in ('Cases', 'Controls'):
    C = np.corrcoef(np.array([D[g][c] for c in COLS]))
    np.fill_diagonal(C, 0)
    i, j = np.unravel_index(np.abs(C).argmax(), C.shape)
    print(f'   {g}: largest |r| over the 21 pairs = {abs(C[i, j]):.2f} ({COLS[i]} vs {COLS[j]})')

print('\n8. Stream positions used by replay.py (offset, rows): each is a multiple of the group size')
OFF = {'Cases': (124, [1488, 1612, 1736, 1860, 2108]), 'Controls': (126, [630, 756, 882, 1008, 1134, 1386])}
for g, (n, offs) in OFF.items():
    print(f'   {g}: n = {n}; offsets {offs} = {[o / n for o in offs]} x n')
print('   Controls VDR covers draws 1386-1511 and Cases Age covers 1488-1611: %d draws are shared (Controls rows 103-126, Cases rows 1-24)'
      % (1512 - 1488))

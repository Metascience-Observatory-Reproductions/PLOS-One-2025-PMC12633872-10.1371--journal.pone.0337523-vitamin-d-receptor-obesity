"""Transcribe S2 File (Minimal data set, pone.0337523.s002.xlsx) into one CSV.

Needs openpyxl (not needed by replay.py or checks.py). Reads sources/pone.0337523.s002.xlsx and writes
PLOS-One-2025-PMC12633872-10.1371--journal.pone.0337523-vitamin-d-receptor-obesity.csv with the sheet name, the
participant ID and the seven columns under the paper's own column names. Values are written with repr(),
so floats keep every digit stored in the workbook.
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
OUT = HERE / 'PLOS-One-2025-PMC12633872-10.1371--journal.pone.0337523-vitamin-d-receptor-obesity.csv'
wb = openpyxl.load_workbook(HERE / 'sources' / 'pone.0337523.s002.xlsx', data_only=True)
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sheet', 'ID', 'Age', 'Total cholesterol', 'Triglyceride', 'HDL-C', 'LDL-C', 'serum-vit D', 'VDR'])
    for name in ('Cases', 'Controls'):
        rows = list(wb[name].iter_rows(values_only=True))
        assert rows[0][1:] == ('Age', 'Total cholesterol', 'Triglyceride', 'HDL-C', 'LDL-C', 'serum-vit D', 'VDR')
        for r in rows[1:]:
            w.writerow([name, r[0]] + [repr(v) for v in r[1:]])
print('wrote', OUT.name)

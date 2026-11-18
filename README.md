# Reproducing data in "Downregulation of serum vitamin D receptor level, serum 25-hydroxyvitamin D, and association of vitamin D receptor gene polymorphisms ApaI and TaqI with obesity in the Bangladeshi population" with a random number generator

**Summary**

- **1,374 cells** of the paper's supplementary spreadsheet (S2 File, "Minimal data set") equal the output of one seeded generator: Age, Total cholesterol, Triglyceride, LDL-C and VDR for the 124 participants with obesity (sheet `Cases`), and the same plus HDL-C for the 126 controls (sheet `Controls`).
- The recipe is NumPy's legacy generator, `np.random.RandomState(42)`, standard-normal draws. Each column is `a + b * z` over its own block of consecutive draws, clipped where the values sit at a bound (Age 18–65, Cases Triglyceride at 0.01) and rounded as stored (`Cases` values are stored unrounded, `Controls` lipids and VDR to 3 decimals).
- The paper presents S2 File as the "Minimal data set" behind Table 2 and reports the clinical and laboratory measurements as measured values. It does not say that any value was simulated.
- The summaries printed in Table 2 and the Results (means, SDs, t statistics) are equal to summaries of the sheet's values for most columns, including the reproduced ones (`checks.py`); the exceptions are listed below.
- Not reproduced: serum vitamin D (both sheets), Cases HDL-C, and 2 Controls triglyceride cells (see "Not explained").

## Paper

Annur Ferdous, Munira Jahan Raisa, Md Hijbullah, Nafiz Imtiaz Siam, Shatabdy Barua Trisha, Sadia Biswas Mumu, Md Aminul Haque, Javed Ibne Hasan, Muhammed Mahfuzur Rahman, Md Shaki Mostaid. "Downregulation of serum vitamin D receptor level, serum 25-hydroxyvitamin D, and association of vitamin D receptor gene polymorphisms ApaI and TaqI with obesity in the Bangladeshi population." *PLOS One* 20(11), 2025, e0337523.
DOI: [10.1371/journal.pone.0337523](https://doi.org/10.1371/journal.pone.0337523) · Europe PMC: [PMC12633872](https://europepmc.org/article/PMC/PMC12633872)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`pone.0337523.s002.xlsx` has two sheets, `Cases` (C1–C124) and `Controls` (CON1–CON126), with the columns Age, Total cholesterol, Triglyceride, HDL-C, LDL-C, serum-vit D and VDR. `PLOS-One-2025-PMC12633872-10.1371--journal.pone.0337523-vitamin-d-receptor-obesity.csv` is a transcription of both sheets (`transcribe.py`).

What the paper says about it:

- Supporting information: S2 File, "Minimal data set." Data availability: "All relevant data are within the manuscript and its Supporting Information files."
- Participants (Materials and methods, Study subjects): "This study comprised 250 unrelated individuals, 124 persons with obesity, and 126 healthy controls without obesity from Bangladesh." and "The subject inclusion criteria were the absence of acute and chronic diseases, and aged between 18–65 years."
- Serum vitamin D (Methods): "The levels of 25-hydroxyvitamin D from fasting blood samples were measured by Elecsys® (Cobas, Roche Diagnostics Limited, Switzerland) vitamin D total assay kits using the manufacturer’s protocol." VDR: "The VDR level in serum was quantified using a Human Vitamin D Receptor (VDR) ELISA kit".
- Table 2 ("Distribution of demographic and clinicopathological characteristics of people with obesity and control group") gives mean ± SD for age and the lipids; the Results give serum vitamin D and VDR.
- The only mention of randomness is quality control: "For quality control purposes, 10% of the samples were randomly selected and genotyped, and no discrepancies were found." The Methods name no simulation, random generation or seed.

## Finding

```python
import numpy as np

# One seeded stream: 2232 standard-normal draws, read in order (positions 0-2231).
# Each column below is a + b * z over its own block of consecutive draws.
z = np.random.RandomState(42).standard_normal(2232)

# Controls (n = 126): draws 0-629 are not used by any column; columns start at 630
age_ctrl = np.clip(np.round(38.00 + 17.97 * z[630:756]), 18, 65)    # Controls Age, held at 18-65
tc_ctrl  = np.round(5.01 + 0.92 * z[756:882], 3)                    # Controls Total cholesterol
tg_ctrl  = np.round(1.09 + 0.51 * z[882:1008], 3)                   # Controls Triglyceride (124 of 126 rows published)
hdl_ctrl = np.round(1.38 + 0.41 * z[1008:1134], 3)                  # Controls HDL-C
ldl_ctrl = np.round(2.85 + 0.89 * z[1134:1260], 3)                  # Controls LDL-C
# draws 1260-1385 would fit Controls serum-vit D, which these draws do not reproduce
vdr_ctrl = np.round(5.03 + 0.46 * z[1386:1512], 3)                  # Controls VDR

# Cases (n = 124): columns start at 1488 and are stored unrounded
age_case = np.clip(np.round(40.01 + 13.02 * z[1488:1612]), 18, 65)  # Cases Age, held at 18-65
tc_case  = 5.95 + 1.06 * z[1612:1736]                               # Cases Total cholesterol
tg_case  = np.maximum(1.41 + 3.06 * z[1736:1860], 0.01)             # Cases Triglyceride, held at 0.01
ldl_case = 3.29 + 0.68 * z[1860:1984]                               # Cases LDL-C
# draws 1984-2107 are not matched by any published column
vdr_case = 2.51 + 0.36 * z[2108:2232]                               # Cases VDR

for name, col in [('Controls Age', age_ctrl), ('Controls Total cholesterol', tc_ctrl),
                  ('Controls Triglyceride', tg_ctrl), ('Controls HDL-C', hdl_ctrl),
                  ('Controls LDL-C', ldl_ctrl), ('Controls VDR', vdr_ctrl),
                  ('Cases Age', age_case), ('Cases Total cholesterol', tc_case),
                  ('Cases Triglyceride', tg_case), ('Cases LDL-C', ldl_case),
                  ('Cases VDR', vdr_case)]:
    print(name, col[:3])                                            # first three rows of each column
```

- **Parameters.** `a` and `b` are the roundest values that reproduce every row of the column (as in `np.random.normal(a, b)`). Cases values agree with the draws to within 1e-15 (full double precision, 620 cells); Controls values agree after rounding to the stored 3 decimals.
- **Bounds.** Age is whole numbers 18–65 in both sheets, the same range as the stated inclusion criterion; 10 Cases and 33 Controls ages are draws outside 18–65 held at the bound. In `Cases`, 41 of 124 Triglyceride cells are exactly 0.01, each where the draw would have been below 0.01.
- **Stream positions.** Every block starts at a multiple of the group size (630 = 5 × 126, 1488 = 12 × 124, and so on). Within each group the columns follow the sheet's column order (Age, Total cholesterol, Triglyceride, HDL-C, LDL-C, serum-vit D, VDR), with the unmatched columns leaving gaps (see "Not explained").

Run `python replay.py`; it writes `compare.csv` and prints, last line:

```
1374 of 1374 claimed cells reproduced (2 further published cells listed as not reproduced; 3 columns not replayed: see README).
```

## Published vs generated values

Generated values are the recipe's output rounded as stored (`Cases`: 6 decimals shown of the unrounded value; `Controls`: 3 decimals; Age: whole numbers). `compare.csv` has the exact generated values and differences for all 250 rows. First three and last rows of each sheet; the two Controls rows containing a non-reproduced Triglyceride cell (CON52, CON96) are shown in the middle.

**Cases**

<table>
<tr><th rowspan="2">ID</th><th colspan="2">Age</th><th colspan="2">Total cholesterol</th><th colspan="2">Triglyceride</th><th colspan="2">LDL-C</th><th colspan="2">VDR</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>C1</td><td>20</td><td>20</td><td>6.886096</td><td>6.886096</td><td>0.010000</td><td>0.010000</td><td>3.198670</td><td>3.198670</td><td>2.391697</td><td>2.391697</td></tr>
<tr><td>C2</td><td>56</td><td>56</td><td>5.867493</td><td>5.867493</td><td>0.010000</td><td>0.010000</td><td>3.841350</td><td>3.841350</td><td>2.727147</td><td>2.727147</td></tr>
<tr><td>C3</td><td>33</td><td>33</td><td>5.758691</td><td>5.758691</td><td>4.317941</td><td>4.317941</td><td>3.829572</td><td>3.829572</td><td>2.314119</td><td>2.314119</td></tr>
<tr><td>C122</td><td>37</td><td>37</td><td>5.628629</td><td>5.628629</td><td>0.644858</td><td>0.644858</td><td>2.351860</td><td>2.351860</td><td>2.872705</td><td>2.872705</td></tr>
<tr><td>C123</td><td>36</td><td>36</td><td>6.797938</td><td>6.797938</td><td>2.293403</td><td>2.293403</td><td>2.863832</td><td>2.863832</td><td>2.263533</td><td>2.263533</td></tr>
<tr><td>C124</td><td>20</td><td>20</td><td>4.236711</td><td>4.236711</td><td>2.206585</td><td>2.206585</td><td>3.876428</td><td>3.876428</td><td>2.794625</td><td>2.794625</td></tr>
</table>

**Controls**

<table>
<tr><th rowspan="2">ID</th><th colspan="2">Age</th><th colspan="2">Total cholesterol</th><th colspan="2">Triglyceride</th><th colspan="2">HDL-C</th><th colspan="2">LDL-C</th><th colspan="2">VDR</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>CON1</td><td>18</td><td>18</td><td>5.464</td><td>5.464</td><td>0.840</td><td>0.840</td><td>1.810</td><td>1.810</td><td>2.633</td><td>2.633</td><td>5.629</td><td>5.629</td></tr>
<tr><td>CON2</td><td>65</td><td>65</td><td>5.180</td><td>5.180</td><td>1.623</td><td>1.623</td><td>1.161</td><td>1.161</td><td>3.708</td><td>3.708</td><td>5.748</td><td>5.748</td></tr>
<tr><td>CON3</td><td>35</td><td>35</td><td>4.220</td><td>4.220</td><td>1.438</td><td>1.438</td><td>1.920</td><td>1.920</td><td>3.909</td><td>3.909</td><td>5.045</td><td>5.045</td></tr>
<tr><td>CON52</td><td>18</td><td>18</td><td>4.570</td><td>4.570</td><td>0.051</td><td>-0.031</td><td>1.228</td><td>1.228</td><td>3.687</td><td>3.687</td><td>5.769</td><td>5.769</td></tr>
<tr><td>CON96</td><td>35</td><td>35</td><td>4.499</td><td>4.499</td><td>1.000</td><td>-0.146</td><td>1.323</td><td>1.323</td><td>4.817</td><td>4.817</td><td>4.858</td><td>4.858</td></tr>
<tr><td>CON125</td><td>21</td><td>21</td><td>7.335</td><td>7.335</td><td>1.547</td><td>1.547</td><td>2.042</td><td>2.042</td><td>2.223</td><td>2.223</td><td>4.505</td><td>4.505</td></tr>
<tr><td>CON126</td><td>65</td><td>65</td><td>4.522</td><td>4.522</td><td>1.414</td><td>1.414</td><td>1.566</td><td>1.566</td><td>2.800</td><td>2.800</td><td>4.941</td><td>4.941</td></tr>
</table>

## Supporting observations (`python checks.py`)

§ numbers are the numbered sections of its output.

1. **Table 2 is computed from these values** (output §1). Means, SDs and |t| recomputed from the sheets equal the printed Table 2 and Results values for age, total cholesterol, LDL-C, serum vitamin D (14.40 ± 5.80 and 32.44 ± 5.49) and VDR (2.51 ± 0.35 and 5.14 ± 0.45); controls triglyceride and HDL-C also agree. Sample sizes are 124 and 126 as in Table 2.
2. **Cases Triglyceride and HDL-C** (§2). Table 2 prints "1.96 ± 0.19" for Cases Triglyceride; the sheet gives mean 1.955 and SD 2.104, and the printed |t| = 4.07 uses that SD. Cases HDL-C is printed 1.37 ± 0.44; the sheet gives 1.364 ± 0.448. 41 of 124 Cases Triglyceride values are exactly 0.01 (Controls: 0).
3. **Stored precision** (§4). Cases cells have up to 15–17 decimals in every column except Age; Controls lipids and VDR have 3; Controls serum vitamin D has up to 14.
4. **Lipid panels and correlations** (§6, §7). LDL-C + HDL-C exceeds Total cholesterol in 11 of 124 Cases rows and 33 of 126 Controls rows; r(Total cholesterol, LDL-C) = −0.04 and −0.10. The largest |r| between any two columns is 0.22 (Cases) and 0.16 (Controls), consistent with columns drawn separately.
5. **Age** (§5). 6 Cases and 25 Controls are exactly 18, 5 and 10 exactly 65.
6. **Shared draws** (§8). Controls VDR (draws 1386–1511) and Cases Age (1488–1611) share 24 draws (Controls rows 103–126, Cases rows 1–24), so the two groups were not read from one continuous stream; each is consistent with its own seed-42 stream.

## Not explained

- **Serum vitamin D, both sheets (250 cells), and Cases HDL-C (124 cells)** do not match any block of the seed-42 stream, normal or uniform, under a linear or any monotone map (`screen/stream_search_output.txt`: best rank correlation 0.33–0.39 over every offset from 0 to about 5,880, against 1.000 for the reproduced columns). A default CPU `rngdetect screen` of each column against the main index found nothing (`screen/*.screen.json`); a deeper CPU run for Cases HDL-C did not finish. Serum vitamin D values are mostly tight around one level with a tail of outliers (Cases: mostly ≈ 11–14, up to 35.7; Controls: mostly ≈ 32–38, down to 15.8), a shape different from a single normal sample. The stream gaps `z[1260:1386]` (Controls) and `z[1984:2108]` (Cases) are each the length of one column; the Cases gap is one slot for two unmatched columns, and whether any of them was drawn there is untested.
- **Controls Triglyceride CON52 and CON96**: published 0.051 and 1.000, where the recipe gives −0.031 and −0.146. These are the only two Controls Triglyceride rows where the recipe gives a negative value. They are not claimed and `replay.py` lists them as not reproduced.
- **Draws before the first column:** 630 in Controls and 1,488 in Cases (5 and 12 column lengths). The sheets have no matching columns.
- **Table 2 differences:** Cases Triglyceride SD (0.19 vs 2.104) and Cases HDL-C mean and SD (§2); the cause is not known.
- **Serum vitamin D categories.** The Introduction states: "Vitamin D levels below 20 ng/ml are considered deficient, 21–29 ng/ml are regarded as insufficient, and 30–100 ng/ml are considered adequate [30]." The sheet gives 107 / 11 / 6 (Cases) and 8 / 17 / 101 (Controls) at <20, 20–<30, ≥30; Table 2 prints 81 / 35 / 8 and 6 / 16 / 104. No pair of cut-offs on a 0.25 ng/ml grid gives either printed row (`checks.py` §3).

## Open checks

- Whether an earlier version exists (preprint, thesis, conference abstract by the same authors) could not be searched in this session.
- Whether Fig 3A and 3B are plotted from these values.
- Genotype, BMI, sex and the other Table 2 variables are not in S2 File, so those could not be compared.
- No raw laboratory records (Elecsys or ELISA output) were available.

## Technical notes

- `numpy_legacy:normal:even`, seed 42: `RandomState(42).standard_normal(n)`; positions count single standard-normal draws from the start of the stream (`np.random.normal(a, b, n)` consumes the same draws). The screen's block positions start one draw later than `replay.py`'s offsets where the column's first cell is clipped (Controls Age is listed as 631–755 but starts at 630; Cases Triglyceride 1737–1859, starts at 1736), and it lists Controls Triglyceride as three blocks around the two unreproduced rows (882–932, 934–976, 978–1007).

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0337523.s002.xlsx [Cases], column 'Total cholesterol' | `np.random.seed(42)`, then `np.random.normal(5.95, 1.06, 1736)` | — | 1612–1735 | 124 of 124 |
| F1B2 | pone.0337523.s002.xlsx [Cases], column 'LDL-C' | `np.random.seed(42)`, then `np.random.normal(3.29, 0.68, 1984)` | — | 1860–1983 | 124 of 124 |
| F1B3 | pone.0337523.s002.xlsx [Cases], column 'VDR' | `np.random.seed(42)`, then `np.random.normal(2.51, 0.36, 2232)` | — | 2108–2231 | 124 of 124 |
| F1B4 | pone.0337523.s002.xlsx [Cases], column 'Age' | `np.random.seed(42)`, then `np.random.normal(40.01, 13.02, 1612)` | — | 1488–1611 | 114 of 114 |
| F1B5 | pone.0337523.s002.xlsx [Cases], column 'Triglyceride' | `np.random.seed(42)`, then `np.random.normal(1.41, 3.06, 1860)` | — | 1737–1859 | 53 of 53 |
| F2B1 | pone.0337523.s002.xlsx [Controls], column 'Total cholesterol' | `np.random.seed(42)`, then `np.random.normal(5.01, 0.92, 882)` | — | 756–881 | 126 of 126 |
| F2B2 | pone.0337523.s002.xlsx [Controls], column 'HDL-C' | `np.random.seed(42)`, then `np.random.normal(1.38, 0.41, 1134)` | — | 1008–1133 | 126 of 126 |
| F2B3 | pone.0337523.s002.xlsx [Controls], column 'LDL-C' | `np.random.seed(42)`, then `np.random.normal(2.85, 0.89, 1260)` | — | 1134–1259 | 126 of 126 |
| F2B4 | pone.0337523.s002.xlsx [Controls], column 'VDR' | `np.random.seed(42)`, then `np.random.normal(5.03, 0.46, 1512)` | — | 1386–1511 | 126 of 126 |
| F2B5 | pone.0337523.s002.xlsx [Controls], column 'Age' | `np.random.seed(42)`, then `np.random.normal(38, 17.97, 756)` | — | 631–755 | 75 of 75 |
| F2B6 | pone.0337523.s002.xlsx [Controls], column 'Triglyceride' | `np.random.seed(42)`, then `np.random.normal(1.09, 0.51, 933)` | — | 882–932 | 51 of 51 |
| F2B7 | pone.0337523.s002.xlsx [Controls], column 'Triglyceride' | `np.random.seed(42)`, then `np.random.normal(1.09, 0.51, 977)` | — | 934–976 | 43 of 43 |
| F2B8 | pone.0337523.s002.xlsx [Controls], column 'Triglyceride' | `np.random.seed(42)`, then `np.random.normal(1.09, 0.51, 1008)` | — | 978–1007 | 30 of 30 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PLOS-One-2025-PMC12633872-10.1371--journal.pone.0337523-vitamin-d-receptor-obesity.csv` | S2 File transcribed (both sheets, paper's column names) |
| `transcribe.py` | builds that CSV from `sources/pone.0337523.s002.xlsx` (needs openpyxl) |
| `replay.py` | NumPy-only regeneration of the 1,374 cells; writes `compare.csv`; exit code 0 only if all reproduce |
| `compare.csv` | published, generated and diff per cell |
| `checks.py` | summaries recomputed from the sheet, rounding and bound patterns |
| `screen/` | the three unmatched columns, their `rngdetect screen` output and the stream search |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | local copies of S2 File and the article XML (not committed) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "This study was funded by the North South University Conference Travel and Research Grant (CTRG-22-SHLS-08). The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."

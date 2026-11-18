# Reproducing data in "Roxadustat effectiveness versus ESAs in peritoneal dialysis patients during the COVID-19 pandemic: A retrospective study" with a random number generator

**Summary**

- The column "Transferrin saturation" of the paper's S1 Data ("Study data") holds 154 values, one per patient. **148 of the 154 are reproduced exactly** by R's `set.seed(123)` uniform stream, in two blocks.
- Recipe: `0.15 + 0.15 * runif` for patients 1-91 (draws 2482-2572) and `0.15 + 0.20 * runif` for patients 92-152 (draws 2330-2390). The values are stored to 15 digits and agree with the generator to its last stored digit.
- The paper presents these as laboratory measurements from a retrospective hospital study ("collected through an electronic medical record system"). It does not mention simulated or random values.
- The paper's Table 1 "Transferrin saturation (%)" row (23.2 ± 4.01 versus 23.8 ± 5.10, P = 0.503) is recomputed from the published column. Six cells differ from the generator; Table 1 matches the published values, which include those six cells, and not the generated ones.

## Paper

Liu J., Zhou K., Meng C., et al. "Roxadustat effectiveness versus ESAs in peritoneal dialysis patients during the COVID-19 pandemic: A retrospective study." *PLOS One* 2025; 20(3): e0320536, published 26 March 2025.
[doi:10.1371/journal.pone.0320536](https://doi.org/10.1371/journal.pone.0320536) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11940824).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

S1 Data (`pone.0320536.s003.xlsx`) is captioned "Study data." The Data Availability statement says "All relevant data are within the manuscript and its Supporting Information files."

The Abstract and Methods describe "a single-center, retrospective study during the COVID-19 outbreak in China, from December 7, 2022, to January 31, 2023" of 154 peritoneal-dialysis patients, 34 on roxadustat and 120 on ESAs. Under Data collection: "Basic patient information and laboratory test results were collected through an electronic medical record system at our hospital." The Methods also say that "transferrin saturation (TSAT) >20%" held for both groups "at the initial stage of this study". Table 1 ("Main baseline characteristics of patients included in the study") has the row "Transferrin saturation (%)". The Statistical analysis section says the analysis used "RStudio version 1.3".

`s1_data.csv` is the whole sheet (154 patients, sheet rows 3-156), transcribed with the workbook's cached values and unique column names. The sheet stores transferrin saturation as a fraction (0.268...), Table 1 as a percentage.

## Finding

The column is reproduced by R's default generator:

```r
set.seed(123)
u <- runif(2573)
tsat[1:91]   <- 0.15 + 0.15 * u[2483:2573]   # patients 1-91   (sheet rows 3-93),   runif(., 0.15, 0.30)
tsat[92:152] <- 0.15 + 0.20 * u[2331:2391]   # patients 92-152 (sheet rows 94-154), runif(., 0.15, 0.35)
```

- **Block 1, patients 1-91:** 91 of 91 cells. Draws 2482-2572 (0-based), in patient order, range 0.15-0.30. The block runs across the group boundary (patients 1-34 are Roxadustat, 35-91 are ESAs).
- **Block 2, patients 92-152 (sheet rows 94-154):** 57 of 61 cells. Draws 2330-2390, range 0.15-0.35, in patient order. The four cells that differ are listed below.
- **Six cells are not claimed** (sheet rows 101, 134, 146, 151, 155, 156); see "Not explained".
- Block 2 comes **earlier** in the stream than block 1, and 91 draws (2391-2481) lie between them. The paper does not say the values were simulated.
- The values are stored at 15 significant digits, and every claimed cell is within 1e-15 of the generated value.

`replay.py` implements R's seeding and Mersenne-Twister output in NumPy, so it needs neither R nor the detector. `replay.R` is the same recipe in base R. Both exit non-zero on any mismatch. `replay.py` prints:

    B1: sheet rows 3-93, draws 2482-2572, 0.15 + 0.15 * u: 91 of 91 claimed cells reproduced
    B2: sheet rows 94-154, draws 2330-2390, 0.15 + 0.20 * u: 57 of 57 claimed cells reproduced
    not claimed (see README, Not explained): rows 101, 134, 146, 151, 155, 156

    148 of 148 claimed cells of 'Transferrin saturation' reproduced (6 of 154 cells of the column are not claimed).

## Published vs generated values

First and last cells of each block and every cell that differs, built from `compare.csv`. `diff` is published minus generated; "draw" is the 0-based position in the stream. The other 138 cells are in `compare.csv`.

| Sheet row (Number) | Drug | draw | published | generated (15 decimals) | diff |
|---|---|---|---|---|---|
| 3 (1) | Roxadustat | 2482 | 0.26848649448948 | 0.26848649448948 | 1.67e-16 |
| 5 (3) | Roxadustat | 2484 | 0.288423528859857 | 0.288423528859857 | -4.44e-16 |
| 91 (89) | ESAs | 2570 | 0.22066608206369 | 0.22066608206369 | 1.94e-16 |
| 93 (91) | ESAs | 2572 | 0.209309314365964 | 0.209309314365964 | -3.61e-16 |
| 94 (92) | ESAs | 2330 | 0.154351958632469 | 0.154351958632469 | -1.67e-16 |
| 100 (98) | ESAs | 2336 | 0.169749674294144 | 0.169749674294144 | 1.11e-16 |
| 101 (99) | ESAs | 2337 | 0.239279112080112 | 0.339279112080112 | -1.00e-01 |
| 102 (100) | ESAs | 2338 | 0.336176681565121 | 0.336176681565121 | 1.67e-16 |
| 133 (131) | ESAs | 2369 | 0.26428719018586 | 0.26428719018586 | 2.22e-16 |
| 134 (132) | ESAs | 2370 | 0.315739015266299 | 0.325739015266299 | -1.00e-02 |
| 145 (143) | ESAs | 2381 | 0.151608307100832 | 0.151608307100832 | -4.44e-16 |
| 146 (144) | ESAs | 2382 | 0.33610490067862 | 0.34610490067862 | -1.00e-02 |
| 151 (149) | ESAs | 2387 | 0.29887203887105 | 0.30887203887105 | -1.00e-02 |
| 154 (152) | ESAs | 2390 | 0.263141604000702 | 0.263141604000702 | -4.44e-16 |
| 155 (153) | ESAs | - | 0.153253660220653 | - | - |
| 156 (154) | ESAs | - | 0.197529566111043 | - | - |

## Supporting observations (`python checks.py`)

1. **Table 1 is computed from the published column.** Times 100, the column gives Roxadustat 23.245 ± 4.012 and ESAs 23.806 ± 5.104, Welch p = 0.503. Table 1 prints 23.2 ± 4.01, 23.8 ± 5.10 and 0.503. The baseline ferritin and serum iron rows of Table 1 are also reproduced from the sheet (259 ± 252, 266 ± 266, P = 0.891; 10.4 ± 5.75, 12.4 ± 8.88, P = 0.128).
2. **Table 1 matches the published values, including the differing cells.** Replacing the four in-stream cells (rows 101, 134, 146, 151) by their generated values gives ESAs 23.91 ± 5.23 and p = 0.427, which Table 1 does not print. The four differences add up to -13.0 percentage points, all in the ESAs group. Rows 155 and 156 have no generated value, so they are left as published in both calculations.
3. **The differences are round numbers.** Published minus generated is -0.1 (row 101) and -0.01 (rows 134, 146, 151). Row 155 equals row 119 minus 0.01, and row 156 equals row 120 plus 0.04, to 1e-17.
4. **Precision.** All 154 values have 12 or more decimals (up to 15). The only other numeric columns with more than 4 decimals are three cost columns; every other numeric column has at most 2.
5. **Inclusion criteria.** The Methods say TSAT was above 20% in both groups "at the initial stage". In the column, 45 of 154 values are below 0.20 (Roxadustat 12, ESAs 33). Baseline ferritin is at or below 100 ng/ml in 32 of 154, against a stated criterion of above 100.
6. **Association with serum iron.** TSAT is serum iron divided by iron-binding capacity, so the two normally rise together. In the sheet, TSAT and baseline serum iron have Pearson r = -0.16 (p = 0.046); in ESAs -0.20, in Roxadustat +0.07. Iron-binding capacity is not given, so this is an observation, not a test.

## Not explained

- **Six cells.** Rows 101, 134, 146 and 151 lie inside block 2. Their published values are 0.1, 0.01, 0.01 and 0.01 lower than the draws at those positions, and the other 57 cells of the block reproduce. Rows 155 and 156 follow block 2: draws 2391 and 2392 give 0.1520... and 0.2014..., which are not the published values, but the published values are rows 119 and 120 shifted by -0.01 and +0.04. This documents the arithmetic. It does not show how or why the values changed.
- **Order and ranges.** Block 2 (range up to 0.35) precedes block 1 (range up to 0.30) in the stream, while block 1 fills the earlier rows. The screen matched no other column to draws 0-2329 or 2391-2481.
- **Other columns.** The screen tested 229 sequences of the sheet against 26,489 streams (`screen/run_meta.json`) and filed only this column. This does not exclude a generator or transformation that the index does not cover.

## Open checks

- Whether the authors or the hospital's electronic medical records hold the original transferrin saturation values. The raw data are not available here.
- Whether an earlier version of this work (a thesis, preprint or conference paper by the same authors) exists with the same column. None was searched for in this reproduction.
- The registry entry ChiCTR2400086902 was not consulted.
- The remaining rows of Table 1 and the figures were not recomputed from the sheet.

## Technical notes

- Draws are numbered from 0 (R's `u[1]` is draw 0). `runif` takes one 32-bit Mersenne-Twister word per draw, scaled by 2^-32.
- R's `set.seed(123)` scrambles the seed with 50 steps of `69069 * s + 1`, fills the 624-word state from the next 625 steps and sets the position to 624. `replay.py` does this and loads the state into NumPy's `RandomState`. It agrees with R's own output.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0320536.s003.xlsx [Sheet1], column 'Transferrin saturation' | — (R's generator) | R: `set.seed(123)`, then `runif(2573, 0.15, 0.3)` | 2482–2572 | 91 of 91 |
| F1B2 | pone.0320536.s003.xlsx [Sheet1], column 'Transferrin saturation' | — (R's generator) | R: `set.seed(123)`, then `runif(2370, 0.15, 0.35)` | 2338–2369 | 32 of 32 |
| F1B3 | pone.0320536.s003.xlsx [Sheet1], column 'Transferrin saturation' | — (R's generator) | R: `set.seed(123)`, then `runif(2382, 0.15, 0.35)` | 2371–2381 | 11 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py` and `replay.R`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `s1_data.csv` | S1 Data (`pone.0320536.s003.xlsx`) transcribed: 154 patients, all columns |
| `replay.py` | regenerates the column with NumPy only; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.R` | the same recipe in base R |
| `checks.py` | the supporting observations above |
| `compare.csv` | published, generated and diff for every cell of the column |
| `screen/run_meta.json` | the detector's run record for this paper (inputs, index size, finding count) |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the downloaded workbook; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.R`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
Rscript replay.R
cd rngdetect_replay_kit && python replay.py && Rscript replay.R
```

**Funding stated** (Funding statement). "This study was supported by funding from the Science and technology development fund of Affiliated Hospital of Xuzhou Medical University (XYFY202332); Xuzhou science and technology project (KC23212)."

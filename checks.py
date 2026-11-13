"""Consistency checks on S1 Data (PMC11940824) that need no generator, except where marked.

Run:  python checks.py        (needs numpy and scipy; reads s1_data.csv, compare.csv, replay.py)
"""

import csv
import re
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
COL = "Transferrin saturation"
rows = list(csv.DictReader(open(HERE / "s1_data.csv", encoding="utf-8")))
sheet_row = np.array([int(r["sheet_row"]) for r in rows])
drug = np.array([r["Drug"] for r in rows])
tsat = np.array([float(r[COL]) for r in rows])
rox, esa = drug == "Roxadustat", drug == "ESAs"
print(f"{len(rows)} patients in S1 Data: {rox.sum()} Roxadustat, {esa.sum()} ESAs "
      f"(sheet rows {sheet_row.min()}-{sheet_row.max()}; the paper reports 34 and 120)\n")


def col(name):
    return np.array([float(r[name]) for r in rows])


def summary(x):
    return x[rox].mean(), x[rox].std(ddof=1), x[esa].mean(), x[esa].std(ddof=1), \
        stats.ttest_ind(x[rox], x[esa], equal_var=False).pvalue


# generated values from compare.csv (written by replay.py)
cmp_rows = {int(r["sheet_row"]): r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
gen = {k: float(v[f"{COL}_generated"]) for k, v in cmp_rows.items() if v[f"{COL}_generated"]}

print("1. The column is the source of Table 1's transferrin saturation row")
m1, s1, m2, s2, p = summary(tsat * 100)
print(f"   S1 Data x 100: Roxadustat {m1:.3f} +- {s1:.3f}; ESAs {m2:.3f} +- {s2:.3f}; Welch t-test p = {p:.4f}")
print("   Table 1 prints: Roxadustat 23.2 +- 4.01; ESAs 23.8 +- 5.10; P = 0.503")
print("   (R's t.test is Welch's; 23.245 is printed 23.2 in Table 1, 23.806 as 23.8.)")
for name, tb in [("Ferritin (ng/ml),baseline", "259 +- 252 | 266 +- 266 | 0.891"),
                 ("Serum iron (umol/L) baseline", "10.4 +- 5.75 | 12.4 +- 8.88 | 0.128")]:
    x = col(name)
    a1, b1, a2, b2, pp = summary(x)
    print(f"   {name}: {a1:.3g} +- {b1:.3g} | {a2:.3g} +- {b2:.3g} | {pp:.3f}   (Table 1: {tb})")

print("\n2. Rows whose published value differs from the generated one (published - generated)")
for r in (101, 134, 146, 151):
    d = tsat[sheet_row == r][0] - gen[r]
    print(f"   sheet row {r} (patient {r - 2}): published {tsat[sheet_row == r][0]:.15g}, "
          f"generated {gen[r]:.15g}, difference {d:+.15f}")
    assert abs(d - round(d, 2)) < 1e-12
for r, src, off in ((155, 119, -0.01), (156, 120, +0.04)):
    v, v0 = tsat[sheet_row == r][0], tsat[sheet_row == src][0]
    print(f"   sheet row {r} (patient {r - 2}): published {v:.15g} = row {src} ({v0:.15g}) {off:+.2f}"
          f" (difference {v - v0 - off:+.1e})")
    assert abs(v - v0 - off) < 1e-12

print("\n3. Effect of those rows on Table 1's transferrin saturation row (x 100)")
alt = tsat.copy()
for r in (101, 134, 146, 151):
    alt[sheet_row == r] = gen[r]
for label, x in (("published values", tsat), ("rows 101, 134, 146, 151 replaced by the generated values", alt)):
    m1, s1, m2, s2, p = summary(x * 100)
    print(f"   {label}: Roxadustat {m1:.2f} +- {s1:.2f}; ESAs {m2:.2f} +- {s2:.2f}; Welch p = {p:.3f}")
print("   (rows 155 and 156 are left as published in both lines; they have no generated value)")
tot = sum(tsat[sheet_row == r][0] - gen[r] for r in (101, 134, 146, 151))
print(f"   the four differences add up to {100 * tot:+.1f} percentage points of transferrin saturation, all in the ESAs group")

print("\n4. Ranges")
b1, b2 = (sheet_row >= 3) & (sheet_row <= 93), (sheet_row >= 94) & (sheet_row <= 154)
print(f"   rows 3-93:   min {tsat[b1].min():.4f}, max {tsat[b1].max():.4f}  (generator range 0.15-0.30)")
print(f"   rows 94-154: min {tsat[b2].min():.4f}, max {tsat[b2].max():.4f}  (generator range 0.15-0.35)")
print(f"   the block boundary (row 93 / 94) falls inside the ESAs group; the group boundary is at row 36 / 37")
print(f"   values above 0.30 in rows 3-93: {(tsat[b1] > 0.30).sum()}; in rows 94-154: {(tsat[b2] > 0.30).sum()}")

print("\n5. Stored precision")
def decimals(s):
    return len(s.split(".")[1]) if "." in s else 0
dec = {}
for name in rows[0]:
    if name in ("sheet_row", "Number"):
        continue
    vals = [r[name] for r in rows if re.fullmatch(r"-?\d+(\.\d+)?", r[name] or "x")]
    if len(vals) >= 100:
        dec[name] = max(decimals(v) for v in vals)
many = {k: v for k, v in dec.items() if v > 4}
print(f"   numeric columns with more than 4 decimals: {many}")
print(f"   {COL}: {sum(decimals(r[COL]) >= 12 for r in rows)} of {len(rows)} values have 12 or more decimals; "
      f"all other numeric columns except the three cost columns have at most "
      f"{max(v for k, v in dec.items() if k not in many)} decimals")
print("   (the cost columns hold values such as 164.897959183673; they are not analysed here)")

print("\n6. Inclusion criteria stated in the Methods: ferritin > 100 ng/ml and TSAT > 20% 'at the initial stage'")
fer = col("Ferritin (ng/ml),baseline")
print(f"   TSAT < 20% (column < 0.20): {(tsat < 0.20).sum()} of {len(tsat)} patients "
      f"(Roxadustat {(tsat[rox] < 0.20).sum()}, ESAs {(tsat[esa] < 0.20).sum()})")
print(f"   baseline ferritin <= 100 ng/ml: {(fer <= 100).sum()} of {len(fer)} patients")

print("\n7. Association between transferrin saturation and serum iron at baseline")
si = col("Serum iron (umol/L) baseline")
r_all = stats.pearsonr(tsat, si)
print(f"   Pearson r (all 154) = {r_all[0]:+.3f}, p = {r_all[1]:.3f}; "
      f"ESAs {stats.pearsonr(tsat[esa], si[esa])[0]:+.3f}; Roxadustat {stats.pearsonr(tsat[rox], si[rox])[0]:+.3f}")
print("   TSAT is serum iron divided by total iron-binding capacity, so the two are expected to rise together;"
      " TIBC is not in the sheet, so this is an observation, not a test.")

print("\n8. Other columns of the sheet")
run_meta = HERE / "screen" / "run_meta.json"
if run_meta.exists():
    import json
    rm = json.load(open(run_meta))
    s3 = [i for i in rm["inputs"] if i["file"].endswith("s003.xlsx")][0]
    print(f"   the screen tested {s3['n_tested']} sequences (columns and row blocks) of the sheet against "
          f"{rm['index']['n_streams']} streams and filed {rm['n_findings']} finding (this column)")

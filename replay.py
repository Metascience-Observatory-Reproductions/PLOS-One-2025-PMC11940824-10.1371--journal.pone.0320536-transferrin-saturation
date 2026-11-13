"""Regenerate the 'Transferrin saturation' column of S1 Data of PMC11940824 from R's set.seed(123).

Paper: "Roxadustat effectiveness versus ESAs in peritoneal dialysis patients during the COVID-19
pandemic: A retrospective study", PLOS One 2025, e0320536. https://doi.org/10.1371/journal.pone.0320536

S1 Data (pone.0320536.s003.xlsx, transcribed in s1_data.csv) has 154 patients, one per row
(sheet rows 3-156). The column 'Transferrin saturation' is reproduced, row by row, by two blocks of
the uniform stream that R's runif() emits after set.seed(123):

    set.seed(123); u <- runif(2573)
    rows   3-93  (91 values): u[2483:2573]  mapped as runif(., 0.15, 0.30)   i.e. 0.15 + 0.15 * u
    rows  94-154 (61 values): u[2331:2391]  mapped as runif(., 0.15, 0.35)   i.e. 0.15 + 0.20 * u
                              (R index = 0-based draw + 1; draws below are 0-based)

Six cells of the column are not reproduced; they are listed in NOT_CLAIMED and explained in the
README ("Not explained"). This script implements R's Mersenne-Twister seeding in plain NumPy, so it
needs neither R nor the detector. It writes compare.csv and exits non-zero unless every claimed
cell equals the generated value (to one unit of the 15th decimal, the precision the sheet stores).

Run:  python replay.py
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COLUMN = "Transferrin saturation"
TOL = 1e-15          # the sheet stores 15 significant digits; values here lie in [0.15, 0.35)
SEED = 123

# (first sheet row, last sheet row, first 0-based draw, min, max): value = min + (max - min) * u
BLOCKS = [
    ("B1", 3, 93, 2482, 0.15, 0.30),
    ("B2", 94, 154, 2330, 0.15, 0.35),
]
# Cells that are not claimed. Rows 101, 134, 146, 151 sit inside block B2 but hold a different
# value from the one the stream gives there; rows 155 and 156 follow the end of the draws that
# fit (draws 2391 and 2392 give 0.1520... and 0.2014..., not the published values).
NOT_CLAIMED = {101: "in block B2, published value differs from the draw",
               134: "in block B2, published value differs from the draw",
               146: "in block B2, published value differs from the draw",
               151: "in block B2, published value differs from the draw",
               155: "after block B2, no draw fits",
               156: "after block B2, no draw fits"}


def r_runif(seed, n):
    """R's set.seed(seed); runif(n): Mersenne Twister, R's seed scrambling, one 32-bit word per draw."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):                                   # Randomize(): initial scrambling
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(625):                                  # i_seed[0] is mti, then the 624-word state
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    rs = np.random.RandomState()
    rs.set_state(("MT19937", np.array(words[1:], dtype=np.uint32), 624))   # FixupSeeds(): mti = 624
    u = rs.randint(0, 2 ** 32, size=n, dtype=np.uint32).astype(np.float64) * 2.3283064365386963e-10
    eps = 0.5 * 2.328306437080797e-10                     # R's fixup keeps u strictly inside (0, 1)
    return np.where(u <= 0.0, eps, np.where(1.0 - u <= 0.0, 1.0 - eps, u))


def main():
    rows = list(csv.DictReader(open(HERE / "s1_data.csv", encoding="utf-8")))
    by_row = {int(r["sheet_row"]): r for r in rows}
    u = r_runif(SEED, 2600)

    generated, draw_of, block_of = {}, {}, {}
    for name, r0, r1, d0, lo, hi in BLOCKS:
        for r in range(r0, r1 + 1):
            d = d0 + (r - r0)
            generated[r] = lo + (hi - lo) * u[d]
            draw_of[r], block_of[r] = d, name

    out, tally = [], {}
    for r in sorted(by_row):
        pub = float(by_row[r][COLUMN])
        g = generated.get(r)
        diff = "" if g is None else ("0" if pub == g else f"{pub - g:.2e}")
        out.append({"sheet_row": r, "Number": by_row[r]["Number"], "Drug": by_row[r]["Drug"],
                    "block": block_of.get(r, ""), "draw": draw_of.get(r, ""),
                    f"{COLUMN}_published": repr(pub),
                    f"{COLUMN}_generated": "" if g is None else repr(float(g)),
                    f"{COLUMN}_diff": diff})
        if r in NOT_CLAIMED:
            if g is not None and abs(pub - g) <= TOL:       # the list must stay honest
                sys.exit(f"row {r} is listed as not claimed but it reproduces")
            continue
        if g is None:
            sys.exit(f"row {r} has no generated value and is not in NOT_CLAIMED")
        k = tally.setdefault(block_of[r], [0, 0])
        k[1] += 1
        k[0] += abs(pub - g) <= TOL

    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)

    ok = n = 0
    for name, r0, r1, d0, lo, hi in BLOCKS:
        k_ok, k_n = tally[name]
        print(f"{name}: sheet rows {r0}-{r1}, draws {d0}-{d0 + r1 - r0}, {lo} + {hi - lo:.2f} * u: "
              f"{k_ok} of {k_n} claimed cells reproduced")
        ok += k_ok
        n += k_n
    print(f"not claimed (see README, Not explained): rows {', '.join(map(str, sorted(NOT_CLAIMED)))}")
    print(f"\n{ok} of {n} claimed cells of '{COLUMN}' reproduced "
          f"({len(NOT_CLAIMED)} of {len(out)} cells of the column are not claimed).")
    sys.exit(0 if ok == n and n > 0 else 1)


if __name__ == "__main__":
    main()

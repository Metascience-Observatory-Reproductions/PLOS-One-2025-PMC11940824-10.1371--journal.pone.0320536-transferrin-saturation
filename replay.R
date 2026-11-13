# Regenerate the 'Transferrin saturation' column of S1 Data (PMC11940824) in base R.
# The paper says the analysis used RStudio, so this is the recipe in the language the authors probably used.
# Run:  Rscript replay.R     (reads s1_data.csv; exits non-zero unless every claimed cell reproduces)

d <- read.csv("s1_data.csv", check.names = FALSE, stringsAsFactors = FALSE, encoding = "UTF-8")
pub <- setNames(d[["Transferrin saturation"]], d$sheet_row)

set.seed(123)
u <- runif(2600)                                   # R index = 0-based draw + 1
gen <- rep(NA_real_, length(pub)); names(gen) <- names(pub)
gen[as.character(3:93)]   <- 0.15 + (0.30 - 0.15) * u[2483:2573]     # rows 3-93,   draws 2482-2572
gen[as.character(94:154)] <- 0.15 + (0.35 - 0.15) * u[2331:2391]     # rows 94-154, draws 2330-2390
# not claimed (see README, Not explained): 101, 134, 146, 151 (value differs from the draw), 155, 156 (no draw fits)
not_claimed <- c(101, 134, 146, 151, 155, 156)

rows <- setdiff(3:154, not_claimed)
hit <- abs(pub[as.character(rows)] - gen[as.character(rows)]) <= 1e-15
cat(sprintf("rows 3-93:   %d of %d claimed cells reproduced\n",
            sum(hit[rows <= 93]), sum(rows <= 93)))
cat(sprintf("rows 94-154: %d of %d claimed cells reproduced\n",
            sum(hit[rows >= 94]), sum(rows >= 94)))
bad <- not_claimed[!is.na(gen[as.character(not_claimed)]) &
                   abs(pub[as.character(not_claimed)] - gen[as.character(not_claimed)]) <= 1e-15]
if (length(bad) > 0) stop("rows listed as not claimed but reproduced: ", paste(bad, collapse = ", "))
cat(sprintf("\n%d of %d claimed cells of 'Transferrin saturation' reproduced in R (%d of %d cells not claimed).\n",
            sum(hit), length(hit), length(not_claimed), length(pub)))
quit(status = if (all(hit)) 0 else 1)

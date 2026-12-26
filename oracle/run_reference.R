# Run the scripts of chapters 13 and 15 and record their results in oracle/expected.json.
#
#   Rscript oracle/run_reference.R <checkout of JimDuggan/explore_or> [R library folder]
#
# The scripts are executed expression by expression from the checkout. Only expressions that load ggpubr or draw
# plots are skipped. Needs lpSolve, deSolve, dplyr, purrr and jsonlite.

args <- commandArgs(trailingOnly = TRUE)
checkout <- args[1]
if (length(args) > 1) .libPaths(c(args[2], .libPaths()))
file_arg <- grep("^--file=", commandArgs(), value = TRUE)
here <- dirname(normalizePath(sub("^--file=", "", file_arg)))

run_script <- function(path) {
  env <- new.env(parent = globalenv())
  for (e in parse(file.path(checkout, path), keep.source = FALSE)) {
    code <- paste(deparse(e), collapse = "\n")
    if (grepl("ggpubr|ggplot|ggarrange|^p[0-9]$", code)) next
    suppressMessages(eval(e, env))
  }
  env
}

lp_path <- "Part III/13 Linear Programming/Chapter13.R"
sd_path <- "Part III/15 System Dynamics/Chapter15.R"

lp <- run_script(lp_path)
sd <- run_script(sd_path)

base <- as.data.frame(sd$run_scenario()) # default arguments of the script
last <- nrow(base)
days <- c(10, 25, 50, 75)
quantiles <- as.data.frame(sd$time_h)[match(days, sd$time_h$time), ]

# 50 x 50 matrix: one row per vaccination rate, one column per alpha
peaks <- matrix(sd$max_h$MH, nrow = 50, byrow = TRUE)
stopifnot(all(sd$max_h$RunID == seq_len(2500)), sd$max_h$Alpha[2] == sd$alpha_vals[2])

expected <- list(
  "models/part_3/chapter_13_linear_programming.py" = list(
    source = lp_path, kind = "executed",
    expected = list(objective = lp$opt$objval, x = lp$opt$solution)
  ),
  "models/part_3/chapter_15_system_dynamics.py" = list(
    source = sd_path, kind = "executed",
    note = "run_scenario() of the script with its default arguments",
    expected = list(
      final = as.list(base[last, c("S", "I", "H", "R", "M")]),
      peak_infected = max(base$I), peak_hospital = max(base$H),
      total_infections = sum(base$Infections[-last]) * 0.25
    )
  ),
  "models/part_3/chapter_15_policy_analysis.py" = list(
    source = sd_path, kind = "executed",
    expected = list(
      peak_hospital = peaks, objective = max(peaks),
      mean_hospital = quantiles$MeanH, q05_hospital = quantiles$Q05, q95_hospital = quantiles$Q95
    )
  )
)
jsonlite::write_json(expected, file.path(here, "expected.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)

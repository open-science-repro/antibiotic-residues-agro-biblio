# Pemeriksaan silang SPC dengan mpaR
suppressMessages({library(mpaR); library(igraph)})
h <- file.path(dirname(dirname(normalizePath(sub("--file=", "", grep("--file=", commandArgs(), value = TRUE))))), "hasil")
e <- read.csv(file.path(h, "spc_tautan.csv"), colClasses = "character"); g <- graph_from_data_frame(e[, 1:2])
m <- mpa(g, type = "global", weight = "SPC"); p <- if (inherits(m, "igraph")) m else m$path %||% m$graph %||% m
if (inherits(p, "igraph")) print(V(p)$name) else str(m, max.level = 1)

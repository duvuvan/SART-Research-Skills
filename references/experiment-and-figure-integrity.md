# Experiment, Reproducibility, Figure, and Table Integrity

## Experiment Declaration

Every project declares either `no_experiments_declared` or lists experiments in `05_Integrity/experiment_manifest.json`. Each experiment records ID, question, planned-versus-executed deviations, command, random seeds, data/code/output files, negative results and known limitations.

Use `experiment_reproducibility.py lock` after a stable run and `verify` before submission. SHA-256 locks detect drift; they do not prove the method or result is correct.

## Figure/Table Manifest

Each artifact records ID, type, file, caption, interpretation, source data, source code and claim IDs. Use `verify_figure_table_fidelity.py` to check existence, hashes and graph linkage. Inspect rendered figures/tables separately for truncation, axis/legend errors, transformed scales, rounding, image manipulation and disagreement between caption, data and prose.

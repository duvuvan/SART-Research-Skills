# Systematic Review, PRISMA, Risk of Bias, and Meta-analysis

## Required Artifacts

- protocol and amendment/deviation log;
- full search strategies by information source;
- raw database exports and deduplication record;
- title/abstract and full-text screening decisions;
- excluded full texts with reasons;
- extraction form and study table;
- named risk-of-bias instrument with domain judgments;
- synthesis decision and, when applicable, effect-size dataset and analysis output.

Use `scripts/systematic_review.py` to audit screening accounting, summarize domain judgments and compute a transparent fixed/random-effects summary from declared `effect` and `se` values. The script does not derive effect sizes from raw outcomes and does not decide whether pooling is scientifically valid.

Before synthesis, run `scripts/deep_research_engine.py validate-protocol`. A systematic-review research gate fails when protocol sections are missing, search rows are incomplete, IDs/stages are invalid, excluded records lack reasons, or declared search totals do not reconcile to row-level records. Run its `deduplicate` command before screening and retain every removal decision.

## PRISMA Gate

The protocol must define eligibility, sources, complete searches, selection process, collection process, data items, bias assessment, effect measure, synthesis method, reporting-bias assessment and certainty approach. Deviations must be dated and justified. Flow counts must reconcile with row-level screening records.

## Risk-of-Bias Gate

Choose an instrument appropriate to study design. Preserve domain-level judgments and support text. `low`, `some_concerns/unclear`, and `high` are assessment labels, not numeric weights unless a prespecified method justifies weighting.

## Meta-analysis Gate

Before pooling, confirm common estimand, compatible effect scale, independence, direction, variance calculation and unit of analysis. Report model, confidence interval, Q, I2, tau2, subgroup/sensitivity decisions and limitations. For complex designs, robust variance, multilevel models, rare events, diagnostic accuracy, network meta-analysis or Bayesian models, use validated specialist software and retain code/output in `01_Data/code` and `01_Data/outputs`.

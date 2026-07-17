# Deep Research v2

Deep Research v2 adds deterministic calculation and validation around declared expert inputs.

Supported effect-size derivation:

- independent parallel-group mean difference;
- independent parallel-group Hedges g;
- parallel-group log risk ratio;
- parallel-group log odds ratio;
- parallel-group risk difference.

Unsupported designs include paired, clustered, crossover, survival, diagnostic-accuracy, multilevel, network, and Bayesian synthesis. Use validated specialist software for those designs.

The meta-analysis engine pools only rows sharing the same declared `analysis_id`, `outcome_id`, and `measure`. It reports inverse-variance fixed effect, DerSimonian-Laird random effects, Q, I2, tau2, prediction interval when possible, leave-one-out results, exclusion of high/serious/critical RoB rows, funnel data, and Egger regression for at least ten studies. These diagnostics do not determine scientific appropriateness and do not prove publication bias.

RoB 2 and ROBINS-I use long-format fields: study_id, tool, domain, judgment, rationale, locator, source_id. Every required domain needs a valid judgment, rationale, and locator. Overall risk is derived mechanically; the engine does not create domain judgments. For RoB 2, multiple `some_concerns` domains raise an assessor flag rather than automatically becoming `high`, because the overall decision depends on whether confidence is substantially lowered.

GRADE input records user/expert downgrade and upgrade levels. The engine applies them mechanically and records certainty by outcome. It does not infer GRADE judgments.

Typical commands:

    python "<skill>\scripts\deep_research_v2.py" effect-size --input "<project>\03_Stage1_Research\systematic_review\v2\raw_effects.csv" --out "<project>\03_Stage1_Research\systematic_review\v2\effects.json"
    python "<skill>\scripts\deep_research_v2.py" meta-analyze --effects "<project>\03_Stage1_Research\systematic_review\v2\effects.json" --out "<project>\03_Stage1_Research\systematic_review\v2\meta_analysis.json"
    python "<skill>\scripts\deep_research_v2.py" risk-of-bias --input "<project>\03_Stage1_Research\systematic_review\v2\risk_of_bias_long.csv" --out "<project>\03_Stage1_Research\systematic_review\v2\risk_of_bias.json"
    python "<skill>\scripts\deep_research_v2.py" grade --input "<project>\03_Stage1_Research\systematic_review\v2\grade_outcomes.csv" --out "<project>\03_Stage1_Research\systematic_review\v2\grade.json"
    python "<skill>\scripts\deep_research_v2.py" bundle --effect-report "<project>\03_Stage1_Research\systematic_review\v2\effects.json" --meta-report "<project>\03_Stage1_Research\systematic_review\v2\meta_analysis.json" --rob-report "<project>\03_Stage1_Research\systematic_review\v2\risk_of_bias.json" --grade-report "<project>\03_Stage1_Research\systematic_review\v2\grade.json" --out "<project>\03_Stage1_Research\systematic_review\v2\deep_research_audit.json"

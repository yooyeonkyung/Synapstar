# Phase 4 — Simulated learner evaluation

**Status:** Not started

## Goal
Reproducible, quantitative evaluation of the diagnostic agent against baselines.

## Tasks
- [ ] Persona spec: hidden knowledge mask, misconceptions, guess/slip noise, over/underconfidence
- [ ] LLM simulated learner that answers according to its mask
- [ ] Headless runner: invokes the agent graph directly (no UI), fixed seeds
- [ ] Baselines: random order, fixed order, BKT without KST propagation
- [ ] Judge calibration: human-graded golden answer set; agreement between LLM-as-judge and human grades
- [ ] Step-level evaluation from traces: LLM-judge scores for question generation and follow-up decisions; failure analysis by step
- [ ] Metrics: gap precision/recall/F1, illusion-star detection accuracy, questions to convergence, Brier score
- [ ] Output: `eval/results/` CSVs + markdown report with charts (matplotlib); optional upload to S3

## Done when
One command reproduces the metric tables and charts.

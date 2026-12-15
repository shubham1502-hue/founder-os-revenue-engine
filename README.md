# Founder OS Revenue Engine

Independent commercial analysis of a synthetic lead-to-demo-to-sale funnel. The objective is to compare the modeled revenue opportunity of improving individual stages, not to equate the largest drop-off with the highest-value intervention.

## Decision method

Use unique leads with nested booking, attendance and conversion events. Compute conditional rates and observed revenue per conversion. For each stage, change only its rate to the configured target (if above the observed rate), hold other rates and revenue per conversion constant, and compare modeled gross revenue against the observed cohort. Compare equal +1, +5 and +10 percentage-point sensitivities separately. Do not add independent scenarios.

The targets (60%, 50%, 20%) are illustrative generator assumptions, not industry benchmarks. No intervention costs, contribution margins or causal estimates are provided. Investigate root causes and test feasibility before spending.

## Run

```sh
python -m pip install pandas numpy pytest
python analysis/revenue_leak.py
python analysis/revenue_leak.py --targets 0.65 0.55 0.25 --output /tmp/scenario.md
python -m pytest tests
```

Use the checked-in synthetic cohort for the published example. The optional generator uses its own random sequence; regenerate the memo after replacing the input. Never commit private CRM exports to public repositories.

## Evidence

- [Sample decision memo](outputs/founder_action_memo.md): observed rates, independent scenarios, sensitivity and investigation priority.
- [Case interpretation](case/founder_case.md): decision and limits.
- [Source](analysis/revenue_leak.py) and [tests](tests/): model and validation.
- [Workflow Automation ROI](https://github.com/shubham1502-hue/founder-ai-workflow-roi-os): complementary resource-allocation analysis.

The task and communication scripts provide illustrative follow-up language. They do not constitute investor reporting or a validated execution plan.

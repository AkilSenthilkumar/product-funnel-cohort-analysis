# Product Funnel & Cohort Analysis

**Business question:** Where do new users drop off, do cohorts retain better over time, and did the new onboarding experiment actually work?

> Synthetic event data only — ~18,000 users over 6 months, generated deterministically in `src/generate_events.py`. No real product data.

## What this demonstrates
- Event-level funnel analysis with step conversion and drop-off quantification
- Weekly cohort retention (D1/D7/D30) as a heatmap + table
- A/B test readout: conversion lift, two-proportion z-test, confidence interval, and a ship / no-ship recommendation with guardrails
- Segmentation by platform and acquisition channel to avoid Simpson's-paradox conclusions
- Notebook (`notebooks/funnel_cohort.ipynb`) mirroring the scripted analysis

## Run it
```bash
pip install pandas matplotlib   # if needed
python3 src/run_analysis.py     # writes outputs/ CSVs, charts, insights.md
python3 -m unittest discover -s tests -v
```

## Key findings (synthetic data — see `outputs/insights.md` after running)
- Signup loses the most users in absolute terms; activation (profile_complete -> first_action, ~57% step conversion) is the weakest step rate — onboarding, not pricing, is the bottleneck.
- Later cohorts retain better at D7 than early cohorts, consistent with onboarding improvements; D30 remains the weak point.
- The onboarding experiment shows a positive activation lift; the readout reports effect size with a 95% CI and checks a guardrail metric before recommending ship.

## Structure
```
src/generate_events.py   deterministic synthetic events
src/analysis.py          funnel, cohort, A/B functions (tested)
src/run_analysis.py      end-to-end runner -> outputs/
notebooks/               exploratory notebook
tests/                   unit tests for metric logic
outputs/                 generated CSVs, charts, insights.md
```
## Limitations
Synthetic behaviour is simplified (no seasonality shocks, no bots). Retention is calendar-day based; a production version would use warehouse SQL + a stats library and pre-registered experiment metrics.

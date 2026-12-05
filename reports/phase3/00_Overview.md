# Phase 3 | Sampling, estimation, and statistical inference

Dietary supplement use and usual sleep among U.S. adults ages 20 and older. NHANES August 2021-August 2023.

## Results at a glance

| Outcome | Survey-weighted result | Interpretation |
|---|---|---|
| Weekday sleep duration | +6.57 minutes, users minus nonusers | The adjusted interval spans -1.32 to +14.45 minutes. |
| Weekend sleep duration | -0.03 minutes, users minus nonusers | The adjusted interval spans -7.59 to +7.53 minutes. |
| Weekday sleep below 7 hours | 17.57% of users and 25.04% of nonusers | The secondary contrast is -7.47 percentage points, with a 95% interval from -10.41 to -4.52. |

The sleep-duration tests form the primary family. Both Bonferroni-adjusted intervals include zero. The secondary short-sleep contrast describes an unadjusted association between supplement use and sleep in the eligible response domain.

## Where each requirement is addressed

| Course item | Evidence in this report | Page |
|---|---|---:|
| 3.1 and A1 | Population parameters, weighted estimators, and NHANES design | 2-3 |
| 3.2 and 3.3 | Sampling distribution, standard errors, and a 95% confidence interval | 3 |
| 3.4, 3.5, and A2 | Two-group contrasts, hypotheses, multiplicity, and test results | 4 |
| 3.6 and 3.9 | Interpretation of p-values and practical effect sizes | 5 |
| 3.7 | Survey bootstrap and Taylor intervals for the prevalence ratio | 6 |
| 3.8 and A3 | Survey Wald F test and Bonferroni pairwise contrasts | 7 |
| 3.8 classroom comparison | Classical one-way ANOVA and residual diagnostics | 8 |

## Reproduce the analysis

From the repository root, run `python src/phase3_analysis.py` and `python src/build_phase3_pdf.py`. Use the source XPT files listed in `data/README.md`. The notebook `notebooks/03_phase3_inference.ipynb` runs the analysis and displays the aggregate tables and five figures.

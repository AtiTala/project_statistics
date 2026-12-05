# Phase 3.8 and A3. Comparing mean weekday sleep across age groups

The project used age bands 20-39, 40-59, and 60+ in Phase 2. Compare the weighted mean of exact weekday duration across those groups, pooling both supplement statuses among adults with known status. This exploratory comparison addresses whether usual weekday sleep differs across age groups. It is not a test of whether the supplement association varies by age.

Test the null of three equal population means against the alternative that at least one differs, at the 5% level. This is the survey-design analogue of a one-way ANOVA. A Wald F test uses the covariance of two contrasts relative to ages 20-39. The design-based covariance allows different spreads in the three groups and accounts for shared PSUs. Classical ordinary one-way ANOVA would assume independently sampled errors and equal within-group variances. The plots and observed standard deviations (1.45, 1.41, 1.47 hours) show similar spreads, half-hour rounding, and some values in the tails. The survey test uses the approximate sampling distribution of the estimated contrasts and does not assume that individual hours are normally distributed. Every age band appears in all 30 PSUs, the age categories are disjoint, and the contrast covariance is nonsingular.

![Figure 4. Observed sleep distributions by age and survey-weighted means with pointwise 95% intervals.](../../figures/phase3/03_weekday_sleep_by_age.png)

| Age group | n | Weighted mean (hours) | 95% pointwise interval |
|---|---:|---:|---:|
| 20-39 | 1,102 | 7.736 | 7.649 to 7.823 |
| 40-59 | 1,300 | 7.491 | 7.406 to 7.576 |
| 60+ | 2,297 | 7.790 | 7.726 to 7.853 |

The omnibus result is **F(2, 15) = 28.05**, **p = 0.00000854**. It supports a difference somewhere among the three means. The three follow-up contrasts locate the differences with Bonferroni adjustment and individual 98.33% intervals.

| Age contrast | Difference (minutes) | Adjusted interval (minutes) | Adjusted p |
|---|---:|---:|---:|
| 40-59 minus 20-39 | -14.69 | -20.66 to -8.72 | 0.000024 |
| 60+ minus 20-39 | +3.23 | -5.88 to +12.33 | 1.00000 |
| 60+ minus 40-59 | +17.91 | +8.94 to +26.89 | 0.000231 |

The 40-59 group has lower mean weekday duration than the other two groups in these comparisons. The 60+ versus 20-39 interval includes zero. These contrasts do not establish an effect of aging and do not adjust for other differences between age groups.

# Phase 3.8 | Classical one-way ANOVA

This classroom comparison uses the same 4,699 exact weekday durations as the survey age analysis. Age band is the single factor. The null hypothesis states that the three means are equal under the classical model. The alternative states that at least one mean differs. The nominal significance level is 0.05.

| Age band (years) | n | Unweighted mean (hours) | Unweighted SD (hours) |
|---|---:|---:|---:|
| 20-39 | 1,102 | 7.723 | 1.447 |
| 40-59 | 1,300 | 7.524 | 1.408 |
| 60+ | 2,297 | 7.805 | 1.473 |

The classical calculation gives **F(2, 4696) = 15.67**. Its nominal p-value under independent, common-variance errors is approximately **0.000000165**. Age band accounts for **0.66% of the unweighted sample variation** in weekday sleep (eta squared = 0.00663). The widest observed difference between raw means is 16.9 minutes, between the 40-59 and 60+ groups. The preceding page gives the survey confidence intervals for population mean differences.

## Assumptions checked against the data

![Figure 5. Q-Q plot of residuals from the classical age-group model.](../../figures/phase3/05_age_anova_residuals.png)

- **Spread.** The within-group SDs range from 1.41 to 1.47 hours. The largest is about 1.05 times the smallest. The age-group boxplots on page 7 show broadly similar spread.
- **Residual shape.** The Q-Q plot is approximately linear through the middle. It shows steps from the half-hour response scale and departures in both tails.
- **Independence.** Each respondent contributes once. Respondents can share a sampled PSU, and selection probabilities can differ. The classical F reference distribution assumes independent sampling and omits the design weights.

The unweighted means show the same ordering as the survey estimates, with ages 40-59 lowest. Population inference uses the weighted Wald F test and its pairwise contrasts on page 7. The small fraction of unweighted variation explained by age band helps put the omnibus test statistic in context.

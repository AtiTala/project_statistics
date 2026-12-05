# Phase 3.4, 3.5, and A2. Two groups and hypothesis tests

## Hypotheses, assumptions, and decision rule

For each of the two duration outcomes, define the contrast as the weighted mean in supplement users minus the weighted mean in nonusers. Test the null of zero difference against a two-sided alternative of a nonzero difference. Control the familywise error rate at 5% across weekday and weekend using Bonferroni. Each raw p-value is compared with 0.025, or its adjusted p-value with 0.05. Each displayed **97.5% interval** gives simultaneous family coverage of at least 95% by the Bonferroni bound, subject to the design approximation.

Users and nonusers are separate groups. A person cannot be in both groups. Weekday and weekend responses can come from the same person, so the two tests may be related. Bonferroni does not require independence between tests. Respondents may share a PSU. The survey contrast incorporates that clustering and the covariance of the group estimates across PSUs. The t approximation relies on stable estimates from the masked sampling units and uses 15 design degrees of freedom. Exact-response rules for duration were carried forward from earlier phases.

The under-7-hour prevalence difference is a separate secondary comparison, based on the threshold introduced in Phase 2. Its null is a zero population prevalence difference, against a two-sided nonzero difference. Report its nominal 95% interval and nominal two-sided p-value separately from the duration family.

## Results

| Outcome | Users n and weighted estimate | Nonusers n and weighted estimate | Difference and interval | Raw p | Adjusted p |
|---|---|---|---|---:|---:|
| Weekday duration | 3,051, 7.714 h | 1,648, 7.605 h | +6.57 min (-1.32 to +14.45) | 0.05568 | 0.11136 |
| Weekend duration | 3,047, 8.294 h | 1,643, 8.294 h | -0.03 min (-7.59 to +7.53) | 0.99251 | 1.00000 |
| Weekday sleep below 7 hours | 3,068, 17.57% | 1,669, 25.04% | -7.47 pp (-10.41 to -4.52) | 0.000073 | N/A (secondary) |

![Figure 2. Survey-weighted duration differences with Bonferroni intervals.](../../figures/phase3/02_sleep_duration_contrasts.png)

Neither duration contrast passes the familywise 5% decision rule. In the secondary comparison, the estimated short-sleep prevalence is lower among users. The estimates are unadjusted for differences in age or other participant characteristics.

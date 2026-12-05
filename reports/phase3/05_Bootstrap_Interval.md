# Phase 3.7. Bootstrap interval for the short-sleep prevalence ratio

The parameter is the weekday short-sleep prevalence among supplement users divided by the prevalence among nonusers. The ratio is a nonlinear function of two estimates from the same complex sample. It has a lower bound of zero and its uncertainty need not be symmetric on the ratio scale. The effect estimate is **0.702** (17.57% divided by 25.04%, using unrounded proportions). The estimated prevalence in users was about **30% lower in relative terms** in this comparison.

Use the same 10,000 stratified PSU draws described in Task 3.2. Each replicate uses the same PSU selections for both groups, preserving their survey covariance. Divide the weighted user prevalence by the weighted nonuser prevalence for each replicate. Use the 2.5th and 97.5th percentiles of the ratios for the bootstrap interval. For the standard comparison, linearize the log ratio, build a t interval with 15 degrees of freedom on the log scale, and exponentiate the limits.

| Interval method | 95% limits for prevalence ratio |
|---|---:|
| Survey bootstrap percentile interval | 0.613 to 0.799 |
| Taylor log-ratio interval | 0.607 to 0.812 |

![Figure 3. Replicate prevalence ratios and the survey bootstrap percentile interval.](../../figures/phase3/04_prevalence_ratio_bootstrap.png)

Both intervals are below 1. The bootstrap interval is somewhat narrower in this sample. The methods differ in how they approximate tails, and resampling cannot create additional sampled PSUs. The estimates and intervals describe an unadjusted prevalence association under each method's sampling assumptions.

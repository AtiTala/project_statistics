# Phase 3.2 and 3.3. Sampling variability and a confidence interval

The weighted prevalence would vary if NHANES selected a different sample. To illustrate that variability, generate 10,000 independent bootstrap replicates using a fixed seed (20261205). In each replicate, select one of the two masked PSUs from each stratum with equal probability and double its original contribution. Recompute the weighted prevalence on the resulting sample of PSUs. This is the paired-PSU case of a rescaled survey bootstrap. Participants inside the selected PSU move together. The original complete-response domain definition is applied to every replicate.

![Figure 1. Bootstrap sampling distribution of the estimated prevalence of weekday sleep below 7 hours.](../../figures/phase3/01_sampling_distribution.png)

The **bootstrap standard error is 0.60 percentage points**, the standard deviation of the replicate prevalence estimates. The Taylor standard error is also **0.60 percentage points** after rounding. This describes the precision of the estimated prevalence across samples. Individual durations have a different scale and distribution.

| Weighted population quantity within its response domain | n | Estimate | Taylor SE | 95% Taylor t interval |
|---|---:|---:|---:|---:|
| Weekday sleep below 7 hours | 4,737 | 20.54% | 0.60 pp | 19.26% to 21.82% |
| Mean exact weekday sleep duration | 4,699 | 7.671 h | 0.025 h | 7.618 to 7.723 h |

The 95% interval uses the estimate plus or minus the t critical value with 15 design degrees of freedom times the Taylor standard error. Under repeated sampling and the design approximation, about 95% of intervals constructed this way would cover the fixed target parameter. The interval of 19.26% to 21.82% is the result for this sample. Its coverage statement concerns the procedure over repeated samples. It does not account for measurement error or incomplete response bias.

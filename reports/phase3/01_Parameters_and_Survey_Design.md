# Phase 3.1 and A1. Parameters, estimators, and NHANES survey design

The project compares usual sleep between adults ages 20 and older who reported supplement use during the past 30 days and those who did not. One row represents one participant. The target is the eligible U.S. civilian, noninstitutionalized adult population represented by NHANES August 2021-August 2023. Estimates use the observed responses in the Day 1 dietary component. Residual selection from missing responses can limit generalization.

## Parameters and sample estimators

| Parameter in the target population | Estimator from the survey |
|---|---|
| Proportion with usual weekday sleep under 7 hours | Day 1 weighted mean of the indicator of weekday sleep below 7 hours |
| Mean weekday and weekend sleep duration within each supplement group | Day 1 weighted mean of exact duration codes in each group and day type |
| Difference in mean sleep duration between supplement users and nonusers | Difference of weighted group means, computed separately for weekday and weekend sleep |

## Data and eligibility

Start with all **6,754** participants with a positive, finite dietary Day 1 weight, `WTDRD1`. Link `DSQTOT_L` to `DEMO_L` and `SLQ_L` by `SEQN`, retaining all positive-weight rows for the variance calculation. Of 4,798 adults aged 20 or older, 4,775 had valid yes/no supplement status (`DSD010`). Separate outcome domains contain **4,737** adults with classifiable weekday short sleep, **4,699** with exact weekday duration, and **4,690** with exact weekend duration. A missing weekday answer is not grounds for exclusion from the weekend analysis.

Weekday/workday duration is `SLD012`; weekend/non-workday duration is `SLD013`. Exact durations range from 3 to 13.5 hours in half-hour steps. For the binary endpoint, code 2 (less than 3 hours) counts as short and code 14 (14 hours or more) counts as at least 7 hours. Both codes are omitted when computing numerical duration means. The duration estimates therefore apply to the exact-response domains.

## Weight and variance

Use `WTDRD1` because the 30-day supplement questionnaire followed the first dietary recall for this cycle. For a domain of interest, divide the weighted sum of its outcome by the sum of its weights. Taylor linearization uses the weighted residual for each respondent, divided by the domain weight total. Respondents outside the domain contribute zero. Sum residual contributions by the masked PSU within each masked stratum. With two PSUs per stratum, the variance is the sum of squared within-stratum differences of those PSU totals. For group contrasts, subtract the groups' linearized contributions before estimating the variance.

There are **15 strata** (`SDMVSTRA`) and **30 nested PSUs** (`SDMVPSU`). Every reported analysis domain is represented in all 30 PSUs. The survey tests and t intervals therefore use **15 design degrees of freedom**. The design variables approximate first-stage sampling with replacement. Observational responses can reflect group composition and reporting differences. The comparisons are descriptive of associations, with survey-based uncertainty.

Methods and codebooks: [NHANES variance estimation tutorial](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx), [30-day supplement analytic notes](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/DSQTOT_L.htm), [sleep questionnaire](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/SLQ_L.htm).

"""Phase 3: design-based inference for NHANES supplement use and sleep."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

from phase2_analysis import read_xpt, require_unique_seqn

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "reports" / "phase3" / "tables"
FIGURES = ROOT / "figures" / "phase3"
DESIGN = ["SDMVSTRA", "SDMVPSU"]
ALPHA = 0.05
REPLICATES = 10_000
SEED = 20261205


def load_design() -> pd.DataFrame:
    """Keep the full positive-weight frame for analysis of adult domains."""
    columns = {
        "DEMO_L": ["SEQN", "RIDAGEYR", *DESIGN],
        "SLQ_L": ["SEQN", "SLD012", "SLD013"],
        "DSQTOT_L": ["SEQN", "WTDRD1", "DSD010"],
    }
    demo, sleep, supp = (read_xpt(name)[fields] for name, fields in columns.items())
    for name, frame in zip(columns, (demo, sleep, supp)):
        require_unique_seqn(frame, name)

    weighted = supp.loc[supp["WTDRD1"].gt(0) & np.isfinite(supp["WTDRD1"])]
    data = weighted.merge(demo, on="SEQN", how="left", validate="one_to_one")
    data = data.merge(sleep, on="SEQN", how="left", validate="one_to_one")
    if data[["RIDAGEYR", *DESIGN]].isna().any().any():
        raise ValueError("A positive-weight participant is missing demographics or design codes.")
    data["adult_valid_use"] = data["RIDAGEYR"].ge(20) & data["DSD010"].isin([1, 2])
    data["age_band"] = pd.cut(data["RIDAGEYR"], [20, 40, 60, np.inf], right=False,
                              labels=["20-39", "40-59", "60+"])
    for column in ("SLD012", "SLD013"):
        values = data[column].dropna()
        valid_codes = values.isin([2, 14]) | (values.between(3, 13.5) & (2 * values).mod(1).eq(0))
        if not valid_codes.all():
            raise ValueError(f"Unexpected sleep codes in {column}")
    data["weekday"] = data["SLD012"].where(data["SLD012"].between(3, 13.5))
    data["weekend"] = data["SLD013"].where(data["SLD013"].between(3, 13.5))
    data["short"] = data["SLD012"].lt(7).astype(float).where(data["SLD012"].notna())
    return data


class SurveyDesign:
    """Taylor variance and paired-PSU resampling for this NHANES cycle."""

    def __init__(self, data: pd.DataFrame):
        self.data = data
        strata_psu = data[DESIGN].drop_duplicates().sort_values(DESIGN)
        psus_per_stratum = strata_psu.groupby(DESIGN[0]).size()
        if not psus_per_stratum.eq(2).all():
            raise ValueError("The paired-PSU formulas require two PSUs per stratum.")
        self.n_strata = len(psus_per_stratum)
        self.n_psus = len(strata_psu)
        self.psu_index = pd.MultiIndex.from_frame(strata_psu)
        self.weights = data["WTDRD1"].to_numpy(dtype=float)

    def totals(self, values: np.ndarray) -> np.ndarray:
        frame = self.data[DESIGN].copy()
        frame["total"] = values
        return frame.groupby(DESIGN)["total"].sum().reindex(self.psu_index).to_numpy()

    def estimate(self, outcome: str, domain: pd.Series) -> dict:
        y = self.data[outcome].to_numpy(dtype=float)
        selected = domain.to_numpy(dtype=bool) & np.isfinite(y)
        weights = np.where(selected, self.weights, 0)
        observed = np.where(selected, y, 0)
        numerator = self.totals(weights * observed)
        denominator = self.totals(weights)
        if denominator.sum() <= 0:
            raise ValueError(f"Empty analysis domain for {outcome}")
        point = float(numerator.sum() / denominator.sum())
        influence = (numerator - point * denominator) / denominator.sum()
        return {
            "n": int(selected.sum()),
            "events": int(observed.sum()) if outcome == "short" else None,
            "estimate": point,
            "influence": influence,
            "numerator": numerator,
            "denominator": denominator,
        }

    def summarize(self, point: float, influence: np.ndarray, represented: np.ndarray,
                  alpha: float = ALPHA) -> dict:
        df = self.domain_df(represented)
        se = float(np.sqrt(np.sum(self.psu_differences(influence) ** 2)))
        if se <= 0:
            raise ValueError("The estimated standard error is zero.")
        critical = stats.t.ppf(1 - alpha / 2, df)
        return {"estimate": point, "se": se, "df": df,
                "lower": point - critical * se, "upper": point + critical * se,
                "t": point / se, "p": float(2 * stats.t.sf(abs(point / se), df))}

    @staticmethod
    def domain_df(represented: np.ndarray) -> int:
        represented = np.asarray(represented, dtype=bool)
        df = int(represented.sum() - represented.reshape(-1, 2).any(axis=1).sum())
        if df < 1:
            raise ValueError("Insufficient design degrees of freedom in the analysis domain.")
        return df

    @staticmethod
    def psu_differences(values: np.ndarray) -> np.ndarray:
        return values[::2] - values[1::2]

    def bootstrap(self, estimates: list[dict]) -> np.ndarray:
        # Draw one of the two masked PSUs in each stratum per replicate.
        # Double its contribution. This is the n_h=2 Rao-Wu rescaling case.
        rng = np.random.default_rng(SEED)
        indices = 2 * np.arange(self.n_strata) + rng.integers(
            0, 2, size=(REPLICATES, self.n_strata))
        ratios = []
        for result in estimates:
            numerators = result["numerator"][indices].sum(axis=1)
            denominators = result["denominator"][indices].sum(axis=1)
            if np.any(denominators <= 0):
                raise ValueError("A bootstrap replicate contained an empty domain.")
            ratios.append(numerators / denominators)
        return np.asarray(ratios)


def point_interval(design: SurveyDesign, result: dict) -> dict:
    summary = design.summarize(result["estimate"], result["influence"], result["denominator"] > 0)
    return {key: summary[key] for key in ("estimate", "se", "df", "lower", "upper")}


def difference(design: SurveyDesign, first: dict, second: dict, alpha: float = ALPHA) -> dict:
    return design.summarize(
        first["estimate"] - second["estimate"],
        first["influence"] - second["influence"],
        (first["denominator"] > 0) | (second["denominator"] > 0),
        alpha=alpha,
    )


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    data = load_design()
    design = SurveyDesign(data)
    valid = data["adult_valid_use"]
    users = valid & data["DSD010"].eq(1)
    nonusers = valid & data["DSD010"].eq(2)
    flow = {
        "Positive-weight dietary component records": len(data),
        "Positive-weight adults age 20+": int(data["RIDAGEYR"].ge(20).sum()),
        "Adults with valid yes/no supplement status": int(valid.sum()),
        "Adults with classifiable weekday short sleep": int((valid & data["short"].notna()).sum()),
        "Adults with exact weekday duration": int((valid & data["weekday"].notna()).sum()),
        "Adults with exact weekend duration": int((valid & data["weekend"].notna()).sum()),
        "Masked strata": design.n_strata, "Masked PSUs": design.n_psus,
    }
    pd.Series(flow, name="n").rename_axis("stage").to_csv(TABLES / "sample_flow.csv")

    comparison_rows = []
    for outcome, units in (("weekday", "hours"), ("weekend", "hours"), ("short", "proportion")):
        yes, no = design.estimate(outcome, users), design.estimate(outcome, nonusers)
        row = difference(design, yes, no, alpha=ALPHA / 2 if outcome != "short" else ALPHA)
        comparison_rows.append({"outcome": outcome, "unit": units, "users_n": yes["n"],
                                "nonusers_n": no["n"], "users_estimate": yes["estimate"],
                                "nonusers_estimate": no["estimate"],
                                "ci_level": 0.975 if outcome != "short" else 0.95, **row})
    comparisons = pd.DataFrame(comparison_rows)
    comparisons["adjusted_p"] = np.nan
    # Two main duration contrasts form one family. Bonferroni matches their
    # individual 97.5% intervals and controls familywise error at 5%.
    comparisons.loc[:1, "adjusted_p"] = (2 * comparisons.loc[:1, "p"]).clip(upper=1)
    comparisons.to_csv(TABLES / "supplement_group_tests.csv", index=False)

    short_all, short_yes, short_no = (design.estimate("short", domain)
                                      for domain in (valid, users, nonusers))
    weekday_all = design.estimate("weekday", valid)
    estimates = pd.DataFrame([
        {"parameter": "Weekday short-sleep prevalence", "n": short_all["n"],
         "events": short_all["events"], **point_interval(design, short_all)},
        {"parameter": "Mean weekday exact duration (hours)", "n": weekday_all["n"],
         "events": None, **point_interval(design, weekday_all)},
    ])
    estimates.to_csv(TABLES / "population_intervals.csv", index=False)

    p_all, p_yes, p_no = design.bootstrap([short_all, short_yes, short_no])
    if np.any((p_no <= 0) | (p_yes <= 0)):
        raise ValueError("Short-sleep risk ratio requires positive risks in every replicate.")
    rr = short_yes["estimate"] / short_no["estimate"]
    log_rr = design.summarize(
        float(np.log(rr)),
        short_yes["influence"] / short_yes["estimate"] - short_no["influence"] / short_no["estimate"],
        (short_yes["denominator"] > 0) | (short_no["denominator"] > 0),
    )
    rr_draws = p_yes / p_no
    boot_rows = []
    for label, point, draws, analytical in (
        ("Short-sleep prevalence", short_all["estimate"], p_all, estimates.iloc[0]),
        ("Users/nonusers short-sleep prevalence ratio", rr, rr_draws,
         {"se": log_rr["se"], "lower": np.exp(log_rr["lower"]), "upper": np.exp(log_rr["upper"])}),
    ):
        low, high = np.quantile(draws, [ALPHA / 2, 1 - ALPHA / 2])
        boot_rows.append({"statistic": label, "estimate": point, "replicates": REPLICATES, "seed": SEED,
                          "bootstrap_se": draws.std(ddof=1), "bootstrap_lower": low, "bootstrap_upper": high,
                          "taylor_se": analytical["se"], "taylor_se_scale": "log ratio" if draws is rr_draws else "proportion",
                          "taylor_lower": analytical["lower"], "taylor_upper": analytical["upper"]})
    pd.DataFrame(boot_rows).to_csv(TABLES / "bootstrap_intervals.csv", index=False)

    age_labels = ["20-39", "40-59", "60+"]
    age_results = [design.estimate("weekday", valid & data["age_band"].eq(label)) for label in age_labels]
    age_rows = []
    age_samples = [
        data.loc[valid & data["age_band"].eq(label), "weekday"].dropna().to_numpy(dtype=float)
        for label in age_labels
    ]
    for label, result, values in zip(age_labels, age_results, age_samples):
        q1, median, q3 = np.quantile(values, [0.25, 0.5, 0.75])
        age_rows.append({"age_band": label, "n": result["n"], **point_interval(design, result),
                         "raw_mean": values.mean(), "raw_sd": values.std(ddof=1), "raw_q1": q1, "raw_median": median, "raw_q3": q3})
    pd.DataFrame(age_rows).to_csv(TABLES / "age_group_means.csv", index=False)
    first, second, third = age_results
    contrasts = np.array([second["estimate"] - first["estimate"], third["estimate"] - first["estimate"]])
    contrast_psus = np.array([
        design.psu_differences(second["influence"] - first["influence"]),
        design.psu_differences(third["influence"] - first["influence"]),
    ])
    covariance = contrast_psus @ contrast_psus.T
    present = np.any([r["denominator"] > 0 for r in age_results], axis=0)
    df = design.domain_df(present)
    f_stat = float(contrasts @ np.linalg.solve(covariance, contrasts) / 2)
    p_age = float(stats.f.sf(f_stat, 2, df))
    pd.DataFrame([{"test": "Age-group survey Wald F", "F": f_stat, "df1": 2, "df2": df, "p": p_age}]).to_csv(
        TABLES / "age_omnibus_test.csv", index=False)
    age_pairs = []
    for i, j in ((1, 0), (2, 0), (2, 1)):
        row = difference(design, age_results[i], age_results[j], alpha=ALPHA / 3)
        age_pairs.append({"contrast": f"{age_labels[i]} minus {age_labels[j]}", **row,
                          "adjusted_p": min(1.0, 3 * row["p"]), "ci_level": 1 - ALPHA / 3})
    pd.DataFrame(age_pairs).to_csv(TABLES / "age_pairwise_tests.csv", index=False)

    classical_age_anova(age_samples)
    make_figures(comparisons, p_all, short_all["estimate"], rr_draws, rr, age_rows, age_samples)
    print(estimates.to_string(index=False))
    print(comparisons.to_string(index=False))
    print(f"Age Wald test: F(2, {df}) = {f_stat:.4f}, p = {p_age:.6g}")
    print(f"Results saved to {TABLES} and {FIGURES}")


def classical_age_anova(groups: list[np.ndarray]) -> None:
    """Compare the survey result with the textbook one-way ANOVA calculation."""
    f_stat, nominal_p = stats.f_oneway(*groups)
    combined = np.concatenate(groups)
    residuals = np.concatenate([group - group.mean() for group in groups])
    total_ss = float(np.sum((combined - combined.mean()) ** 2))
    within_ss = float(np.sum(residuals ** 2))
    pd.DataFrame([{
        "test": "Unweighted textbook ANOVA (classroom comparison)",
        "n": len(combined), "F": float(f_stat), "df1": len(groups) - 1,
        "df2": len(combined) - len(groups), "nominal_p_assuming_iid": float(nominal_p),
        "eta_squared": (total_ss - within_ss) / total_ss,
    }]).to_csv(TABLES / "age_classical_anova.csv", index=False)

    (theoretical, ordered), fit = stats.probplot(residuals, dist="norm", fit=True)
    quantiles = np.asarray(theoretical, dtype=np.float64)
    coefficients = np.asarray(fit[:2], dtype=np.float64)
    reference_line = np.polyval(coefficients, quantiles)
    fig, ax = plt.subplots(figsize=(7.4, 3.1), layout="constrained")
    ax.scatter(quantiles, ordered, s=6, alpha=0.25, color="#28778e")
    ax.plot(quantiles, reference_line, color="#a63726", lw=1.5)
    ax.set(title="Normal Q-Q plot of unweighted age-group residuals",
           xlabel="Theoretical standard normal quantile", ylabel="Ordered residual (hours)")
    fig.savefig(FIGURES / "05_age_anova_residuals.png", dpi=170)
    plt.close(fig)


def make_figures(comparisons, bootstrap_proportions, observed_proportion,
                 bootstrap_ratios, observed_ratio, age_rows, age_samples) -> None:
    fig, ax = plt.subplots(figsize=(7.4, 3.35), layout="constrained")
    ax.hist(100 * bootstrap_proportions, bins=32, color="#28778e", edgecolor="white", linewidth=0.4)
    ax.axvline(100 * observed_proportion, color="#a63726", lw=2, label="Observed weighted estimate")
    ax.set(title="Sampling variability of weekday short-sleep prevalence",
           xlabel="Weighted short-sleep prevalence (%)", ylabel="Bootstrap replicates")
    ax.legend(frameon=False)
    fig.savefig(FIGURES / "01_sampling_distribution.png", dpi=170)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.4, 3.1), layout="constrained")
    ax.hist(bootstrap_ratios, bins=32, color="#28778e", edgecolor="white", linewidth=0.4)
    low, high = np.quantile(bootstrap_ratios, [ALPHA / 2, 1 - ALPHA / 2])
    ax.axvspan(low, high, color="#f0ad55", alpha=0.22, label="95% percentile interval")
    ax.axvline(observed_ratio, color="#a63726", lw=2, label="Observed prevalence ratio")
    ax.set(title="Bootstrap distribution of the short-sleep prevalence ratio",
           xlabel="Short-sleep prevalence ratio: users / nonusers", ylabel="Bootstrap replicates")
    ax.legend(frameon=False)
    fig.savefig(FIGURES / "04_prevalence_ratio_bootstrap.png", dpi=170)
    plt.close(fig)

    means = comparisons.iloc[:2]
    estimate = 60 * means["estimate"].to_numpy()
    errors = 60 * np.vstack((means["estimate"] - means["lower"], means["upper"] - means["estimate"]))
    fig, ax = plt.subplots(figsize=(7.4, 2.45), layout="constrained")
    ax.axvline(0, color="#5a6670", lw=1, ls="--")
    ax.errorbar(estimate, [1, 0], xerr=errors, fmt="o", capsize=4, color="#21596d")
    ax.set(yticks=[1, 0], yticklabels=["Weekday", "Weekend"], ylim=(-0.55, 1.55),
           xlabel="Mean difference: users minus nonusers (minutes)",
           title="Sleep duration contrasts with Bonferroni intervals")
    fig.savefig(FIGURES / "02_sleep_duration_contrasts.png", dpi=170)
    plt.close(fig)

    labels = [r["age_band"] for r in age_rows]
    estimate = np.array([r["estimate"] for r in age_rows])
    errors = np.array([[r["estimate"] - r["lower"] for r in age_rows],
                       [r["upper"] - r["estimate"] for r in age_rows]])
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.4, 3.1), layout="constrained")
    left.boxplot(age_samples, tick_labels=labels, widths=0.52, flierprops={"markersize": 2, "alpha": 0.35})
    left.set(title="Unweighted observed durations", xlabel="Age band (years)", ylabel="Weekday sleep (hours)")
    right.errorbar(range(3), estimate, yerr=errors, fmt="o", capsize=4, color="#21596d")
    right.set(xticks=range(3), xticklabels=labels, title="Weighted means and 95% CIs",
              xlabel="Age band (years)", ylabel="Mean weekday sleep (hours)")
    fig.savefig(FIGURES / "03_weekday_sleep_by_age.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    main()

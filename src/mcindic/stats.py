"""Statistics: degradation curves, collapse rates, language x generation interaction,
Spearman with bootstrap CI (RQ4) and the safe real-data fraction (RQ5).

Input everywhere is a long DataFrame with one row per (run, generation) and one column
per metric, plus the run keys in RUN_KEYS.
"""
from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy import stats as sps

from .metrics import METRICS, change

RUN_KEYS = ["setting", "lang", "regime", "mix_f", "vocab", "temperature", "top_p", "filter",
            "prompt_words", "budget", "max_new_tokens", "accumulate_mode", "seed"]
CONFIG_KEYS = [k for k in RUN_KEYS if k != "seed"]
ABLATION_KEYS = ["temperature", "top_p", "filter", "prompt_words", "budget", "max_new_tokens", "vocab"]
DEFAULTS = {"temperature": 1.0, "top_p": 0.95, "filter": "none", "prompt_words": 16, "budget": 2_000_000,
            "max_new_tokens": 128}


def main_runs(df: pd.DataFrame) -> pd.DataFrame:
    """Rows of the main protocol: within each setting, every ablation key at its most common
    value (the main runs far outnumber any single ablation). Missing values count as main."""
    keep = pd.Series(True, index=df.index)
    for setting, g in df.groupby("setting"):
        for k in ABLATION_KEYS:
            if k not in g or g[k].isna().all():
                continue
            mode = g[k].dropna().mode().iloc[0]
            bad = g[k].notna() & (g[k] != mode)
            keep.loc[bad[bad].index] = False
    return df[keep]


def _run_id(df: pd.DataFrame) -> pd.Series:
    return pd.Series(["|".join(str(v) for v in row) for row in df[RUN_KEYS].itertuples(index=False)],
                     index=df.index)


def add_degradation(df: pd.DataFrame, metrics: list[str] | None = None) -> pd.DataFrame:
    """Add deg_<metric> columns: signed change vs the same run's generation 0."""
    metrics = metrics or [m for m in METRICS if m in df.columns]
    df = df.copy()
    for k in RUN_KEYS:  # older result files may lack newer keys
        if k not in df:
            df[k] = float("nan")
    df["run_id"] = _run_id(df)
    for m in metrics:
        g0 = df[df.gen == 0].set_index("run_id")[m]
        df[f"deg_{m}"] = [change(m, v, g0.get(r, float("nan"))) for v, r in zip(df[m], df.run_id)]
    return df


def subtract_control(df: pd.DataFrame, metric: str, control_regime: str = "fresh") -> pd.DataFrame:
    """deg_<metric>_vs_fresh = degradation minus the fresh-data control at the same
    (setting, lang, gen), averaged over control seeds. Issue 6: part of 'tail loss'
    is just a model trained on different real text not reproducing D0's rare words."""
    df = df.copy()
    col = f"deg_{metric}"
    ctrl = (df[df.regime == control_regime].groupby(["setting", "lang", "gen"])[col].mean()
            .rename("ctrl"))
    df = df.join(ctrl, on=["setting", "lang", "gen"])
    df[f"{col}_vs_fresh"] = df[col] - df["ctrl"]
    return df.drop(columns="ctrl")


def collapse_rates(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Per run: OLS slope of degradation vs generation (= collapse rate per generation)."""
    col = f"deg_{metric}"
    rows = []
    for rid, g in df.groupby("run_id"):
        g = g[["gen", col]].dropna()
        slope = np.polyfit(g.gen, g[col], 1)[0] if len(g) >= 2 and g.gen.nunique() >= 2 else np.nan
        first = df[df.run_id == rid].iloc[0]
        rows.append({**{k: first[k] for k in RUN_KEYS}, "run_id": rid, "metric": metric,
                     "collapse_rate": slope})
    return pd.DataFrame(rows)


def summarize_rates(rates: pd.DataFrame, by=tuple(CONFIG_KEYS)) -> pd.DataFrame:
    """Mean collapse rate over seeds with a t-based 95% CI (wide with 2 seeds)."""
    def agg(g):
        x = g.collapse_rate.dropna().to_numpy()
        n = len(x)
        mean = x.mean() if n else np.nan
        if n >= 2:
            half = sps.t.ppf(0.975, n - 1) * x.std(ddof=1) / math.sqrt(n)
        else:
            half = np.nan
        return pd.Series({"rate_mean": mean, "ci_lo": mean - half, "ci_hi": mean + half, "n_seeds": n})
    return rates.groupby(list(by), dropna=False).apply(agg, include_groups=False).reset_index()


def interaction_test(df: pd.DataFrame, metric: str, regime: str, setting: str = "A") -> pd.DataFrame:
    """deg ~ gen * C(lang, Treatment('en')) with standard errors clustered by run.

    The gen:lang coefficients are the extra degradation per generation relative to
    English. With 2 seeds x 4 languages there are only 8 clusters: treat p-values as
    indicative and report the seed-level rates next to them.
    """
    import statsmodels.formula.api as smf

    col = f"deg_{metric}"
    d = main_runs(df)
    d = d[(d.regime == regime) & (d.setting == setting)][["gen", "lang", "run_id", col]].dropna()
    if d.lang.nunique() < 2 or "en" not in set(d.lang):
        return pd.DataFrame()
    d = d.rename(columns={col: "y"})
    groups = pd.factorize(d.run_id)[0]
    model = smf.ols("y ~ gen * C(lang, Treatment('en'))", data=d)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = model.fit(cov_type="cluster", cov_kwds={"groups": groups})
    rows = []
    for name in fit.params.index:
        if name.startswith("gen:"):
            lang = name.split("[T.")[-1].rstrip("]")
            rows.append({"metric": metric, "regime": regime, "lang_vs_en": lang,
                         "extra_slope": fit.params[name], "se": fit.bse[name],
                         "p": fit.pvalues[name], "n_clusters": len(set(groups))})
    rows.append({"metric": metric, "regime": regime, "lang_vs_en": "en (baseline slope)",
                 "extra_slope": fit.params.get("gen", np.nan), "se": fit.bse.get("gen", np.nan),
                 "p": fit.pvalues.get("gen", np.nan), "n_clusters": len(set(groups))})
    return pd.DataFrame(rows)


def spearman_ci(x, y, n_boot: int = 2000, seed: int = 0) -> dict:
    """Spearman rho with a percentile bootstrap CI over (x, y) pairs (RQ4, n ~ 10)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y))
    x, y = x[ok], y[ok]
    n = len(x)
    if n < 3:
        return {"rho": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "p": np.nan, "n": n}
    rho, p = sps.spearmanr(x, y)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(set(x[idx])) < 2 or len(set(y[idx])) < 2:
            continue
        boots.append(sps.spearmanr(x[idx], y[idx])[0])
    lo, hi = (np.quantile(boots, [0.025, 0.975]) if boots else (np.nan, np.nan))
    return {"rho": rho, "ci_lo": lo, "ci_hi": hi, "p": p, "n": n}


def safe_fraction(df: pd.DataFrame, metrics: list[str], gen: int, rel_tol: float = 0.05,
                  abs_tol: float = 0.01) -> pd.DataFrame:
    """RQ5: smallest real fraction f whose every metric at `gen` stays within tolerance
    of generation 0 (only degradation counts; improvements are fine).
    rel metrics: degradation <= rel_tol (5%); abs metrics: degradation <= abs_tol."""
    d = main_runs(df)
    d = d[(d.regime == "mix") & (d.gen == gen)]
    rows = []
    for (setting, lang), g in d.groupby(["setting", "lang"]):
        per_f = {}
        for f, gf in g.groupby("mix_f"):
            ok = True
            worst = {}
            for m in metrics:
                col = f"deg_{m}"
                if col not in gf or gf[col].isna().all():
                    continue
                v = gf[col].mean()
                tol = rel_tol if METRICS[m][0] == "rel" else abs_tol
                worst[m] = v
                ok &= v <= tol
            per_f[float(f)] = (ok, worst)
        safe = [f for f, (ok, _) in sorted(per_f.items()) if ok]
        rows.append({"setting": setting, "lang": lang,
                     "safe_f": min(safe) if safe else np.nan,
                     "tested_f": sorted(per_f),
                     "failing_metrics_at_smallest_f": (
                         [m for m, v in per_f[min(per_f)][1].items()
                          if v > (rel_tol if METRICS[m][0] == "rel" else abs_tol)] if per_f else [])})
    return pd.DataFrame(rows)

"""Collect every finished run and produce tables + figures.

  python scripts/analyze.py --runs runs --out results
  python scripts/analyze.py --runs runs_toy --out results_toy --setting toy

Rebuild every table and figure from the saved results in this repository (no runs/ folder,
no GPU needed):
  python scripts/analyze.py --from-results results --out results --setting A
  python scripts/analyze.py --from-results results --out results_B --setting B

Outputs (in --out):
  results_long.csv          one row per (run, generation), all metrics + degradation
  table_gen0.csv            gen-0 metrics per language, with the real-data ceiling rows
  table_collapse_rates.csv  collapse rate (slope of degradation) per run and averaged
  table_interaction.csv     language x generation interaction vs English (cluster-robust)
  table_tail_vs_fresh.csv   tail retention minus the fresh-data control (RQ2 headline)
  table_safe_fraction.csv   RQ5 smallest safe real fraction
  table_fertility.csv       RQ4 Spearman fertility vs collapse rate
  table_compute.csv         measured time per unit (fills the GPU-hours formula)
  fig_*.png, summary.md
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from mcindic import plots  # noqa: E402
from mcindic import stats as S  # noqa: E402
from mcindic.metrics import HEADLINE, METRICS  # noqa: E402

RATE_METRICS = ["bpc_eval", "bpc_heldout", "distinct_1", "distinct_2", "unigram_jsd", "ret_rare_lexeme",
                "ret_rare_inflection", "ret_rare_conjunct", "ret_rare_char_bigram", "wordlen_jsd",
                "script_purity", "latin_word_rate", "lid_target_rate"]
SAFE_METRICS = ["bpc_eval", "bpc_heldout", "distinct_1", "distinct_2", "ret_rare_lexeme",  # brief: RQ1 + RQ2
                "ret_rare_inflection", "ret_rare_char_bigram", "wordlen_jsd"]
TAIL = ["ret_rare_lexeme", "ret_rare_inflection", "ret_rare_conjunct", "ret_rare_char_bigram",
        "ret_count_2", "ret_count_3_5", "ret_count_6_10"]


def collect(runs: Path) -> pd.DataFrame:
    rows = []
    for p in runs.rglob("metrics.jsonl"):
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            for k in list(r):
                if isinstance(r[k], list):  # CI tuples
                    r[k + "_lo"], r[k + "_hi"] = r[k]
                    del r[k]
            rows.append(r)
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    for k in S.RUN_KEYS:
        if k not in df:
            df[k] = float("nan")
    for k, v in S.DEFAULTS.items():  # rows written by older code lack newer keys: they used the default
        df[k] = df[k].fillna(v)
    df = df.drop_duplicates(subset=S.RUN_KEYS + ["gen"], keep="last")
    return df.sort_values(S.RUN_KEYS + ["gen"]).reset_index(drop=True)


def ceilings(runs: Path) -> pd.DataFrame:
    rows = []
    for p in runs.rglob("real_ceiling_*.json"):
        lang = p.parents[1].name
        setting = p.parents[2].name
        rows.append({"setting": setting, "lang": lang, "row": "real-data ceiling",
                     **json.loads(p.read_text(encoding="utf-8"))})
    return pd.DataFrame(rows)


def fertilities(runs: Path) -> pd.DataFrame:
    rows = []
    for p in runs.rglob("fertility.json"):
        shared = p.parents[1].name  # shared_v16000_b2000000 / shared_base_b2000000
        rows.append({"setting": p.parents[3].name, "lang": p.parents[2].name,
                     "model_key": shared.replace("shared_", "").split("_b")[0], "seed": p.parent.name,
                     **{k: v for k, v in json.loads(p.read_text()).items() if k != "reference"}})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--from-results", default=None,
                    help="folder with a saved results_wide.csv, table_gen0.csv and table_fertility_raw.csv; "
                         "used instead of --runs to rebuild all tables and figures without the raw runs")
    ap.add_argument("--out", default="results")
    ap.add_argument("--setting", default="A", help="setting used for the main figures")
    ap.add_argument("--final-gen", type=int, default=5, help="generation for RQ5 safe fraction")
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.from_results:
        src = Path(a.from_results)
        df = pd.read_csv(src / "results_wide.csv")
        df = df[[c for c in df.columns if not c.startswith("deg_") and c != "run_id"]]  # recomputed below
        g0_saved = pd.read_csv(src / "table_gen0.csv")
        ceil_saved = g0_saved[g0_saved["row"] == "real-data ceiling"].reset_index(drop=True)
        fert_saved = pd.read_csv(src / "table_fertility_raw.csv")
    else:
        df = collect(runs)
        ceil_saved = fert_saved = None
    if df.empty:
        raise SystemExit(f"no finished runs under {runs}")
    df = S.add_degradation(df)
    for m in TAIL:
        if f"deg_{m}" in df and (df.regime == "fresh").any():
            df = S.subtract_control(df, m)
    df.to_csv(out / "results_wide.csv", index=False)
    # brief's results table: setting, language, regime, fraction, generation, seed, metric, value
    value_cols = [c for c in df.columns if c in METRICS or c.startswith("deg_")
                  or c.endswith("_ci_lo") or c.endswith("_ci_hi")]
    long = df.rename(columns={"lang": "language", "mix_f": "fraction", "gen": "generation"}).melt(
        id_vars=["setting", "language", "regime", "fraction", "generation", "seed", "vocab", "temperature",
                 "top_p", "filter", "prompt_words", "budget", "max_new_tokens", "accumulate_mode"],
        value_vars=value_cols, var_name="metric", value_name="value")
    long.to_csv(out / "results_long.csv", index=False)
    md = ["# Results summary", "", f"Runs: {df.run_id.nunique()} | rows: {len(df)}", ""]

    # gen-0 table + ceiling
    metric_cols = [m for m in METRICS if m in df]
    g0 = df[df.gen == 0].groupby(["setting", "lang"])[metric_cols].mean().reset_index()
    g0.insert(2, "row", "gen 0 model")
    ceil = ceil_saved if ceil_saved is not None else ceilings(runs)
    t0 = pd.concat([g0, ceil[[c for c in ceil.columns if c in g0.columns]]], ignore_index=True)
    t0.to_csv(out / "table_gen0.csv", index=False)
    md += ["## Generation 0 vs real-data ceiling", "", t0.round(4).to_markdown(index=False), ""]

    # collapse rates
    rates = pd.concat([S.collapse_rates(df, m) for m in RATE_METRICS if f"deg_{m}" in df],
                      ignore_index=True)
    rates.to_csv(out / "table_collapse_rates_per_run.csv", index=False)
    summ = pd.concat([S.summarize_rates(rates[rates.metric == m]).assign(metric=m)
                      for m in rates.metric.unique()], ignore_index=True)
    summ.to_csv(out / "table_collapse_rates.csv", index=False)
    head = summ[summ.metric == HEADLINE]
    head_main = S.main_runs(head)
    md += [f"## Collapse rate of {HEADLINE} (degradation per generation)", "",
           head.round(4).to_markdown(index=False), "",
           "(one row per run configuration; ablation rows are separate from the main protocol)", ""]

    # interaction tests (RQ1)
    inter = []
    for setting in df.setting.unique():
        for reg in ("replace", "accumulate"):
            for m in ("bpc_eval", "distinct_2", "unigram_jsd"):
                t = S.interaction_test(df, m, reg, setting)
                if not t.empty:
                    inter.append(t.assign(setting=setting))
    if inter:
        it = pd.concat(inter, ignore_index=True)
        it.to_csv(out / "table_interaction.csv", index=False)
        md += ["## Language x generation interaction (vs English, cluster-robust SE)", "",
               it.round(4).to_markdown(index=False), ""]

    # tail vs fresh (RQ2)
    cols = [f"deg_{m}_vs_fresh" for m in TAIL if f"deg_{m}_vs_fresh" in df]
    if cols:
        tv = (S.main_runs(df)[S.main_runs(df).regime.isin(["replace", "accumulate"])]
              .groupby(["setting", "lang", "regime", "gen"])[cols].mean().reset_index())
        tv.to_csv(out / "table_tail_vs_fresh.csv", index=False)
        md += ["## Tail loss minus fresh-data control (positive = lost beyond resampling)", "",
               tv.round(4).to_markdown(index=False), ""]

    # safe fraction (RQ5)
    if (df.regime == "mix").any():
        final = int(df[df.regime == "mix"].gen.max()) if a.final_gen not in set(df.gen) else a.final_gen
        sf = S.safe_fraction(df, [m for m in SAFE_METRICS if f"deg_{m}" in df], final)
        sf.to_csv(out / "table_safe_fraction.csv", index=False)
        md += [f"## RQ5 safe real-data fraction (gen {final})", "", sf.to_markdown(index=False), ""]

    # fertility (RQ4): Setting B only (each language at 16k, plus the vocabulary sweep). Mixing in
    # Setting A points would correlate the two settings, not fertility with collapse.
    fert = fert_saved if fert_saved is not None else fertilities(runs)
    if not fert.empty:
        fert.to_csv(out / "table_fertility_raw.csv", index=False)
        fm = fert.groupby(["setting", "lang", "model_key"]).fertility.mean().reset_index()
        rb = rates[(rates.metric == HEADLINE) & (rates.setting == "B") & (rates.regime == "replace")]
        for k, v in S.DEFAULTS.items():
            if k in rb:
                rb = rb[rb[k] == v]
        if not rb.empty:
            rb = rb.assign(model_key=rb.vocab.map(lambda v: f"v{int(v)}" if pd.notna(v) else "base"))
            pts = (rb.groupby(["setting", "lang", "vocab", "model_key"]).collapse_rate.mean().reset_index()
                   .merge(fm, on=["setting", "lang", "model_key"]).rename(columns={"collapse_rate": "rate_mean"}))
            pts.to_csv(out / "table_fertility.csv", index=False)
            swept = pts.groupby("lang").vocab.nunique()
            sweep = pts[pts.lang.isin(swept[swept > 1].index)]
            res = {"all Setting B points": S.spearman_ci(pts.fertility, pts.rate_mean),
                   "vocabulary sweep only": S.spearman_ci(sweep.fertility, sweep.rate_mean)}
            md += ["## RQ4 fertility vs collapse rate (Setting B)", "",
                   pd.DataFrame(res).T.round(4).to_markdown(), ""]
            plots.fertility_vs_rate(pts, out / "fig_fertility_vs_rate.png", res["vocabulary sweep only"])

    # compute
    comp = (df.groupby(["setting", "lang", "regime"])[["time_train_s", "time_generate_s", "train_steps",
                                                       "train_tokens", "words_per_continuation",
                                                       "share_hit_limit"]].mean().reset_index())
    comp.to_csv(out / "table_compute.csv", index=False)
    md += ["## Compute and generation logs (means)", "", comp.round(3).to_markdown(index=False), ""]

    # length collapse: words per continuation per generation (main protocol)
    mr = S.main_runs(df)
    if "words_per_continuation" in mr:
        lt = (mr[mr.regime.isin(["replace", "accumulate"])]
              .pivot_table(index=["setting", "lang", "regime"], columns="gen",
                           values="words_per_continuation", aggfunc="mean"))
        lt.to_csv(out / "table_words_per_continuation.csv")
        md += ["## Words per generated continuation, by generation (main protocol)", "",
               lt.round(1).to_markdown(), ""]
        plots.length_collapse(df, out / "fig_length_collapse.png", setting=a.setting)
        allw = (df[df.regime == "replace"].groupby(["setting", "lang", "vocab", "temperature", "filter",
                                                    "prompt_words", "budget", "max_new_tokens", "gen"],
                                                   dropna=False)["words_per_continuation"].mean()
                .unstack("gen"))
        allw.to_csv(out / "table_words_per_continuation_all_replace_runs.csv")

    # ablations vs the main protocol (same language, seed 0, Replace)
    ab_cols = ["temperature", "filter", "prompt_words", "budget", "max_new_tokens", "vocab"]
    rr = rates[(rates.metric == HEADLINE) & (rates.regime == "replace") & (rates.seed == 0)]
    if not rr.empty:
        ab = rr[["setting", "lang"] + [c for c in ab_cols if c in rr] + ["collapse_rate"]]
        ab.sort_values(["setting", "lang"]).to_csv(out / "table_ablations.csv", index=False)
        md += [f"## Ablations: collapse rate of {HEADLINE}, Replace, seed 0", "",
               ab.sort_values(["setting", "lang"]).round(4).to_markdown(index=False), ""]

    # figures
    for m in ("bpc_eval", "distinct_2", "unigram_jsd"):
        plots.collapse_curves(df, m, out / f"fig_collapse_{m}.png", setting=a.setting)
    plots.tail_retention(df, out / "fig_tail_retention.png", setting=a.setting)
    plots.script_drift(df, out / "fig_script_drift.png", setting=a.setting)
    (out / "summary.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[:40]))
    print(f"\nwrote tables and figures to {out}/")


if __name__ == "__main__":
    main()

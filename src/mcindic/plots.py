"""Paper figures. All take the long results DataFrame (after stats.add_degradation)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

LANG_STYLE = {"en": ("#4C72B0", "o"), "hi": ("#DD8452", "s"), "mr": ("#55A868", "^"), "te": ("#C44E52", "D")}
LANG_NAME = {"en": "English", "hi": "Hindi", "mr": "Marathi", "te": "Telugu"}


def _line(ax, g, col, lang, label=True):
    color, marker = LANG_STYLE.get(lang, ("gray", "o"))
    s = g.groupby("gen")[col].agg(["mean", "min", "max"]).dropna()
    if s.empty:
        return
    ax.plot(s.index, s["mean"], color=color, marker=marker, label=LANG_NAME.get(lang, lang) if label else None)
    ax.fill_between(s.index, s["min"], s["max"], color=color, alpha=0.15, linewidth=0)


def collapse_curves(df: pd.DataFrame, metric: str, out: Path, setting: str = "A",
                    regimes=("replace", "accumulate")) -> Path | None:
    from .stats import main_runs
    col = f"deg_{metric}"
    df = main_runs(df)
    d = df[(df.setting == setting) & df.regime.isin(regimes)]
    if d.empty or col not in d:
        return None
    fig, axes = plt.subplots(1, len(regimes), figsize=(4.2 * len(regimes), 3.4), sharey=True, squeeze=False)
    for ax, reg in zip(axes[0], regimes):
        for lang, g in d[d.regime == reg].groupby("lang"):
            _line(ax, g, col, lang)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_title(reg.capitalize())
        ax.set_xlabel("Generation")
    axes[0][0].set_ylabel(f"Degradation of {metric}\n(vs gen 0; up = worse)")
    axes[0][0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def tail_retention(df: pd.DataFrame, out: Path, setting: str = "A", regime: str = "replace") -> Path | None:
    cols = [("ret_rare_lexeme", "Rare words"), ("ret_rare_inflection", "Rare word forms"),
            ("ret_rare_char_bigram", "Rare character bigrams"), ("ret_rare_conjunct", "Rare conjuncts")]
    from .stats import main_runs
    df = main_runs(df)
    d = df[(df.setting == setting) & (df.regime == regime)]
    if d.empty:
        return None
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.4), sharey=True)
    for ax, (c, title) in zip(axes, cols):
        drawn = False
        for lang, g in d.groupby("lang"):
            if c in g and not g[c].isna().all():
                _line(ax, g, c, lang)
                drawn = True
        if not drawn:
            ax.text(0.5, 0.5, "no rare types of this kind in D0", ha="center", va="center",
                    transform=ax.transAxes, fontsize=8, color="gray")
        fresh = df[(df.setting == setting) & (df.regime == "fresh")]
        for lang, g in fresh.groupby("lang"):
            if c in g and not g[c].isna().all():
                s = g.groupby("gen")[c].mean()
                ax.plot(s.index, s.values, ls="--", color=LANG_STYLE.get(lang, ("gray",))[0], alpha=0.7)
        ax.set_title(title)
        ax.set_xlabel("Generation")
    axes[0].set_ylabel("Share of D0 rare types still produced")
    axes[0].legend(frameon=False, fontsize=8)
    fig.text(0.99, 0.01, "dashed = fresh real-data control", ha="right", fontsize=7)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def script_drift(df: pd.DataFrame, out: Path, setting: str = "A", regime: str = "replace") -> Path | None:
    from .stats import main_runs
    df = main_runs(df)
    d = df[(df.setting == setting) & (df.regime == regime) & (df.lang != "en")]
    if d.empty:
        return None
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.4))
    for ax, (c, title) in zip(axes, [("script_purity", "Script purity"),
                                     ("latin_word_rate", "Latin-word rate"),
                                     ("lid_target_rate", "LID = target language")]):
        for lang, g in d.groupby("lang"):
            if c in g and not g[c].isna().all():
                _line(ax, g, c, lang)
        ax.set_title(title)
        ax.set_xlabel("Generation")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def fertility_vs_rate(points: pd.DataFrame, out: Path, rho: dict | None = None) -> Path | None:
    """points: columns lang, vocab, fertility, rate_mean."""
    if points.empty:
        return None
    fig, ax = plt.subplots(figsize=(4.6, 3.6))
    for _, r in points.iterrows():
        color, marker = LANG_STYLE.get(r.lang, ("gray", "o"))
        ax.scatter(r.fertility, r.rate_mean, color=color, marker=marker)
        ax.annotate(f"{r.lang}-{int(r.vocab) // 1000}k" if pd.notna(r.vocab) else r.lang,
                    (r.fertility, r.rate_mean), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set_xlabel("Tokenizer fertility (tokens per word)")
    ax.set_ylabel("Collapse rate (degradation / gen)")
    if rho:
        ax.set_title(f"Spearman ρ = {rho['rho']:.2f} [{rho['ci_lo']:.2f}, {rho['ci_hi']:.2f}], n={rho['n']}",
                     fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def length_collapse(df: pd.DataFrame, out: Path, setting: str = "A",
                    regimes=("replace", "accumulate")) -> Path | None:
    """Words per generated continuation and share hitting the token limit, per generation."""
    from .stats import main_runs
    d = main_runs(df)
    d = d[(d.setting == setting) & d.regime.isin(regimes)]
    if d.empty or "words_per_continuation" not in d:
        return None
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    for ax, reg in zip(axes, regimes):
        for lang, g in d[d.regime == reg].groupby("lang"):
            _line(ax, g, "words_per_continuation", lang)
        ax.set_title(f"{reg.capitalize()}: words per continuation")
        ax.set_xlabel("Generation (model that generated)")
        ax.set_yscale("log")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out

"""Paper figures 1-5 from the saved results.

  python scripts/make_paper_figures.py results/results_wide.csv results/paper_figures \\
      results/table_collapse_rates_per_run.csv results/table_fertility_raw.csv
"""
import sys
from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
W = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; Path(OUT).mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times", "Nimbus Roman", "DejaVu Serif"],
    "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666666",
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "lines.linewidth": 1.6,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.02})
C = {"en": "#257de0", "hi": "#f47230", "mr": "#00b894", "te": "#f2a600"}
MK = {"en": "o", "hi": "s", "mr": "^", "te": "D"}
NAME = {"en": "English", "hi": "Hindi", "mr": "Marathi", "te": "Telugu"}
L = ["en", "hi", "mr", "te"]
main = W[(W.temperature == 1) & (W["filter"] == "none") & (W.prompt_words == 16) & (W.budget == 2000000)]
A = main[(main.setting == "A") & (main.max_new_tokens == 128)]
B = main[(main.setting == "B") & (main.vocab == 16000)]

def curve(df, lang, regime, col, scale=100):
    d = df[(df.lang == lang) & (df.regime == regime)]
    if d.empty: return None
    g = d.groupby(["seed", "gen"])[col].mean().unstack("seed") * scale
    return g.index.values, g.mean(axis=1).values, g.min(axis=1).values, g.max(axis=1).values

def plot_lang(ax, x, m, lo, hi, lang, ls="-", alpha_band=.15, label=True, lw=1.6, ms=3.5):
    ax.plot(x, m, ls=ls, color=C[lang], marker=MK[lang], ms=ms, lw=lw, label=NAME[lang] if label else None)
    if lo is not None and not np.allclose(lo, hi):
        ax.fill_between(x, lo, hi, color=C[lang], alpha=alpha_band, lw=0)

# Fig 1: collapse curves, 2x2
fig, axs = plt.subplots(1, 4, figsize=(6.4, 1.75), sharey=False)
for j, (df, reg, title) in enumerate([(A, "replace", "Setting A, Replace"), (A, "accumulate", "Setting A, Accumulate"),
                                      (B, "replace", "Setting B, Replace"), (B, "accumulate", "Setting B, Accumulate")]):
    ax = axs[j]
    for l in L:
        r = curve(df, l, reg, "deg_bpc_eval")
        if r: plot_lang(ax, *r, l, label=(j == 0))
    ax.set_title(title); ax.set_xlabel("Generation"); ax.set_xticks(range(6))
    ax.axhline(0, color="#999999", lw=.6)
axs[0].set_ylabel("BPC worse than gen 0 (%)")
for ax in axs[:2]: ax.set_ylim(-2, 80)
for ax in axs[2:]: ax.set_ylim(-2, 30)
fig.legend(loc="upper center", ncol=4, bbox_to_anchor=(.5, 1.13), frameon=False)
fig.tight_layout(w_pad=.6); fig.savefig(f"{OUT}/fig_collapse.pdf"); plt.close(fig)

# Fig 2: tail retention (rare words, rare inflections), Replace solid, Accumulate dashed, fresh dotted
fig, axs = plt.subplots(1, 3, figsize=(6.4, 1.85))
for j, (col, title) in enumerate([("ret_rare_lexeme", "Rare words"), ("ret_rare_inflection", "Rare inflected forms"),
                                  ("ret_rare_conjunct", "Rare conjuncts")]):
    ax = axs[j]
    for l in L:
        for reg, ls in [("replace", "-"), ("accumulate", "--"), ("fresh", ":")]:
            d = A[(A.lang == l) & (A.regime == reg)]
            if d.empty or d[col].isna().all(): continue
            g = d.groupby(["seed", "gen"])[col].mean().unstack("seed")
            g0 = A[(A.lang == l) & (A.gen == 0)][col].mean()
            rel = g.mean(axis=1) / g0 * 100
            ax.plot(rel.index, rel.values, ls=ls, color=C[l], marker=MK[l] if reg == "replace" else None, ms=3,
                    lw=1.4 if reg != "fresh" else 1.2, label=NAME[l] if (j == 0 and reg == "replace") else None)
    ax.set_title(title); ax.set_xlabel("Generation"); ax.set_xticks(range(6)); ax.set_ylim(0, 115)
axs[0].set_ylabel("Retention (% of gen 0)")
from matplotlib.lines import Line2D
h = [Line2D([], [], color=C[l], marker=MK[l], ms=3, label=NAME[l]) for l in L] + \
    [Line2D([], [], color="#555555", ls=ls, label=t) for ls, t in [("-", "Replace"), ("--", "Accumulate"), (":", "Fresh control")]]
fig.legend(handles=h, loc="upper center", ncol=7, bbox_to_anchor=(.5, 1.13), frameon=False, handlelength=1.8, columnspacing=1)
fig.tight_layout(w_pad=.6); fig.savefig(f"{OUT}/fig_tail.pdf"); plt.close(fig)

# Fig 3: script drift under Replace (solid) and Accumulate (dashed)
fig, axs = plt.subplots(1, 3, figsize=(6.4, 1.85))
specs = [("script_purity", "Script purity", 1), ("latin_word_rate", "Latin-word rate (%)", 100), ("lid_target_rate", "Language-ID target rate", 1)]
for j, (col, title, sc) in enumerate(specs):
    ax = axs[j]
    for l in L:
        if col == "latin_word_rate" and l == "en": continue
        for reg, ls in [("replace", "-"), ("accumulate", "--")]:
            r = curve(A, l, reg, col, sc)
            if r: ax.plot(r[0], r[1], ls=ls, color=C[l], marker=MK[l] if reg == "replace" else None, ms=3, lw=1.4)
    ax.set_title(title); ax.set_xlabel("Generation"); ax.set_xticks(range(6))
axs[0].set_ylim(.97, 1.001)
fig.legend(handles=h[:4] + h[4:6], loc="upper center", ncol=6, bbox_to_anchor=(.5, 1.13), frameon=False, handlelength=1.8)
fig.tight_layout(w_pad=.6); fig.savefig(f"{OUT}/fig_drift.pdf"); plt.close(fig)

# Fig 4: fertility vs collapse rate (Setting B)
R = pd.read_csv(sys.argv[3])
F = pd.read_csv(sys.argv[4])
rb = R[(R.setting == "B") & (R.metric == "bpc_eval") & (R.regime == "replace") & (R.budget == 2000000) & (R.prompt_words == 16)]
fm = F[F.setting == "B"].groupby(["lang", "model_key"]).fertility.mean().reset_index()
rb = rb.assign(model_key="v" + rb.vocab.astype(int).astype(str)).merge(fm, on=["lang", "model_key"])
rb.to_csv(f"{OUT}/fertility_points.csv", index=False)
fig, ax = plt.subplots(figsize=(3.0, 2.0))
for l in L:
    d = rb[rb.lang == l].sort_values("fertility")
    ax.plot(d.fertility, d.collapse_rate * 100, color=C[l], marker=MK[l], ms=5, lw=1.2, label=NAME[l])
    for _, r in d.iterrows():
        if l in ("hi", "te"):
            ax.annotate(f"{int(r.vocab)//1000}k", (r.fertility, r.collapse_rate * 100), textcoords="offset points",
                        xytext=(0, 5), ha="center", fontsize=6, color="#444444")
ax.set_xlabel("Tokenizer fertility (tokens per word)"); ax.set_ylabel("Collapse rate (% per gen.)")
ax.set_ylim(3.5, 5.6); ax.legend(frameon=False, ncol=2, loc="lower right")
fig.savefig(f"{OUT}/fig_fertility.pdf"); plt.close(fig)

# Fig 5: words per continuation (log)
fig, ax = plt.subplots(figsize=(3.0, 2.3))
for l in L:
    for reg, ls in [("replace", "-"), ("accumulate", "--")]:
        r = curve(A, l, reg, "words_per_continuation", 1)
        if r: ax.plot(r[0], r[1], ls=ls, color=C[l], marker=MK[l] if reg == "replace" else None, ms=3.5, lw=1.4,
                      label=NAME[l] if reg == "replace" else None)
wm = W[(W.setting == "A") & (W.regime == "replace") & (W.max_new_tokens > 128)]
for l in ["hi", "te"]:
    d = wm[wm.lang == l].sort_values("gen")
    ax.plot(d.gen, d.words_per_continuation, ls="-.", color=C[l], lw=1.1, marker="x", ms=3.5)
ax.set_yscale("log"); ax.set_xlabel("Generation"); ax.set_ylabel("Words per continuation")
ax.set_xticks(range(6))
h2 = [Line2D([], [], color=C[l], marker=MK[l], ms=3, label=NAME[l]) for l in L] + \
     [Line2D([], [], color="#555555", ls="-", label="Replace"), Line2D([], [], color="#555555", ls="--", label="Accumulate"),
      Line2D([], [], color="#555555", ls="-.", marker="x", ms=3, label="Replace, word-matched")]
ax.legend(handles=h2, frameon=False, fontsize=6, ncol=4, loc="lower center", bbox_to_anchor=(.45, 1.0), handlelength=1.6, columnspacing=.8)
fig.savefig(f"{OUT}/fig_length.pdf"); plt.close(fig)
print("ok")

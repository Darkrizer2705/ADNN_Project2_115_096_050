"""RQ1-RQ3 metrics.

Every metric has a KIND:
  'rel'  -> reported as relative change vs generation 0 (gen 0 is clearly non-zero)
  'abs'  -> reported as absolute change (JSDs, Latin-word rate, repetition start near 0)
and a direction: +1 if higher is better, -1 if lower is better. "Degradation" is the
change in the bad direction, so a positive degradation always means worse.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import dataclass
from typing import Callable, Iterable

import numpy as np

from .text import LANG_SCRIPT, aksharas, conjuncts, script_counts, stem_suffix, word_script, words

# name: (kind, direction, research question)
METRICS: dict[str, tuple[str, int, str]] = {
    # RQ1 quality / diversity
    "bpc_eval": ("rel", -1, "RQ1"),              # bits per character on FLORES+ (main eval set)
    "bits_per_sent_eval": ("rel", -1, "RQ1"),    # total bits per sentence (parallel => comparable)
    "bpc_heldout": ("rel", -1, "RQ1"),           # held-out Wikipedia (optimistic: in pretraining)
    "distinct_1": ("rel", +1, "RQ1"),
    "distinct_2": ("rel", +1, "RQ1"),
    "unigram_jsd": ("abs", -1, "RQ1"),
    "repetition_rate": ("abs", -1, "RQ1"),
    # RQ2 what is lost first
    "ret_rare_lexeme": ("rel", +1, "RQ2"),
    "ret_rare_inflection": ("rel", +1, "RQ2"),
    "ret_rare_conjunct": ("rel", +1, "RQ2"),
    "ret_rare_char_bigram": ("rel", +1, "RQ2"),  # brief: rare character sequences (conjuncts)
    "ret_count_2": ("rel", +1, "RQ2"),
    "ret_count_3_5": ("rel", +1, "RQ2"),
    "ret_count_6_10": ("rel", +1, "RQ2"),
    "wordlen_jsd": ("abs", -1, "RQ2"),
    # RQ3 drift
    "script_purity": ("rel", +1, "RQ3"),
    "latin_word_rate": ("abs", -1, "RQ3"),
    "lid_target_rate": ("rel", +1, "RQ3"),
}
HEADLINE = "bpc_eval"


# ------------------------------------------------------------------ helpers
def jsd(p: Counter, q: Counter) -> float:
    """Jensen-Shannon divergence in bits (0..1) between two count distributions."""
    sp, sq = sum(p.values()), sum(q.values())
    if sp == 0 or sq == 0:
        return float("nan")
    out = 0.0
    for k in set(p) | set(q):
        a, b = p.get(k, 0) / sp, q.get(k, 0) / sq
        m = (a + b) / 2
        if a > 0:
            out += 0.5 * a * math.log2(a / m)
        if b > 0:
            out += 0.5 * b * math.log2(b / m)
    return out


def first_n_words(texts: Iterable[str], n: int) -> list[str]:
    out: list[str] = []
    for t in texts:
        out.extend(words(t))
        if len(out) >= n:
            return out[:n]
    return out


def distinct_n(tokens: list[str], n: int) -> float:
    grams = [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]
    return len(set(grams)) / len(grams) if grams else float("nan")


def repetition_rate(text: str, n: int = 4) -> float:
    """Share of n-grams in a sample that already occurred earlier in the same sample."""
    toks = words(text)
    grams = [tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)]
    if not grams:
        return float("nan")
    seen, rep = set(), 0
    for g in grams:
        rep += g in seen
        seen.add(g)
    return rep / len(grams)


def word_len(w: str) -> int:
    return len(aksharas(w)) if word_script(w) != "Latin" else len(w)


# ------------------------------------------------------------------ reference (D0)
@dataclass
class Reference:
    lang: str
    counts: Counter
    rare_lexeme: set
    rare_inflection: set
    rare_conjunct: set
    rare_char_bigram: set
    count_bands: dict
    wordlen: Counter

    @classmethod
    def from_lines(cls, lines: list[str], lang: str, rare_lo: int = 2, rare_hi: int = 10,
                   frequent_stem: int = 20, min_forms: int = 3) -> "Reference":
        counts: Counter = Counter()
        conj: Counter = Counter()
        for l in lines:
            ws = words(l)
            counts.update(ws)
        for w, c in counts.items():
            for cj in conjuncts(w):
                conj[cj] += c
        stem_count: Counter = Counter()
        stem_forms: dict = {}
        for w, c in counts.items():
            s, suf = stem_suffix(w)
            stem_count[s] += c
            stem_forms.setdefault(s, set()).add(suf)
        rare = {w for w, c in counts.items() if rare_lo <= c <= rare_hi}
        rare_infl = {w for w in rare
                     if stem_count[stem_suffix(w)[0]] >= frequent_stem
                     and len(stem_forms[stem_suffix(w)[0]]) >= min_forms}
        rare_lex = {w for w in rare if stem_count[stem_suffix(w)[0]] <= rare_hi}
        rare_conj = {k for k, c in conj.items() if rare_lo <= c <= rare_hi}
        cb: Counter = Counter()
        for w, c in counts.items():
            for i in range(len(w) - 1):
                cb[w[i:i + 2]] += c
        rare_cb = {k for k, c in cb.items() if rare_lo <= c <= rare_hi}
        bands = {
            "ret_count_2": {w for w, c in counts.items() if c == 2},
            "ret_count_3_5": {w for w, c in counts.items() if 3 <= c <= 5},
            "ret_count_6_10": {w for w, c in counts.items() if 6 <= c <= 10},
        }
        wl = Counter()
        for w, c in counts.items():
            wl[word_len(w)] += c
        return cls(lang, counts, rare_lex, rare_infl, rare_conj, rare_cb, bands, wl)

    def sizes(self) -> dict:
        return {"types": len(self.counts), "tokens": sum(self.counts.values()),
                "rare_lexeme": len(self.rare_lexeme), "rare_inflection": len(self.rare_inflection),
                "rare_conjunct": len(self.rare_conjunct), "rare_char_bigram": len(self.rare_char_bigram),
                **{k: len(v) for k, v in self.count_bands.items()}}


def _retention(rare: set, present: set) -> float:
    return len(rare & present) / len(rare) if rare else float("nan")


# ------------------------------------------------------------------ corpus metrics
def corpus_metrics(gen_texts: list[str], ref: Reference, eval_words: int,
                   lid: Callable[[list[str]], list[str]] | None = None,
                   distinct_words: int | None = 50000) -> dict:
    """Distribution / tail / drift metrics on generated text (raw, only normalised).

    gen_texts: model continuations. Only the first `eval_words` words are used for the
    size-dependent metrics, so every generation and regime is measured on equal text.
    """
    toks = first_n_words(gen_texts, eval_words)
    lang = ref.lang
    out: dict = {"n_eval_words": len(toks)}
    dtoks = toks[:distinct_words] if distinct_words else toks  # brief: fixed 50,000-word samples
    out["distinct_1"] = distinct_n(dtoks, 1)
    out["distinct_2"] = distinct_n(dtoks, 2)
    gen_counts = Counter(toks)
    out["unigram_jsd"] = jsd(gen_counts, ref.counts)
    reps = [r for r in (repetition_rate(t) for t in gen_texts) if not math.isnan(r)]
    out["repetition_rate"] = float(np.mean(reps)) if reps else float("nan")

    present = set(gen_counts)
    out["ret_rare_lexeme"] = _retention(ref.rare_lexeme, present)
    out["ret_rare_inflection"] = _retention(ref.rare_inflection, present)
    gen_conj = set()
    for w in present:
        gen_conj.update(conjuncts(w))
    out["ret_rare_conjunct"] = _retention(ref.rare_conjunct, gen_conj)
    gen_cb = set()
    for w in present:
        gen_cb.update(w[i:i + 2] for i in range(len(w) - 1))
    out["ret_rare_char_bigram"] = _retention(ref.rare_char_bigram, gen_cb)
    for k, s in ref.count_bands.items():
        out[k] = _retention(s, present)
    wl = Counter()
    for w, c in gen_counts.items():
        wl[word_len(w)] += c
    out["wordlen_jsd"] = jsd(wl, ref.wordlen)

    target = LANG_SCRIPT[lang]
    sc = Counter()
    for t in gen_texts:
        sc.update(script_counts(t))
    tot = sum(sc.values())
    out["script_purity"] = sc[target] / tot if tot else float("nan")
    if lang == "en":
        out["latin_word_rate"] = float("nan")   # not meaningful for English
    else:
        out["latin_word_rate"] = (sum(1 for w in toks if word_script(w) == "Latin") / len(toks)
                                  if toks else float("nan"))
    if lid is not None and gen_texts:
        preds = lid(gen_texts)
        out["lid_target_rate"] = sum(p == lang for p in preds) / len(preds)
    else:
        out["lid_target_rate"] = float("nan")
    return out


def bootstrap_ci(samples: list[str], fn: Callable[[list[str]], float], n_boot: int = 200,
                 seed: int = 0, alpha: float = 0.05) -> tuple[float, float]:
    """Percentile bootstrap CI over samples (continuations)."""
    if not samples or n_boot <= 0:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    vals = []
    for _ in range(n_boot):
        bs = [samples[rng.randrange(len(samples))] for _ in samples]
        v = fn(bs)
        if not math.isnan(v):
            vals.append(v)
    if not vals:
        return (float("nan"), float("nan"))
    return (float(np.quantile(vals, alpha / 2)), float(np.quantile(vals, 1 - alpha / 2)))


def sample_level_cis(samples: list[str], lang: str, n_boot: int, seed: int) -> dict:
    """95% bootstrap CIs (resampling the saved samples) for per-sample-set metrics."""
    if not samples or n_boot <= 0:
        return {}
    target = LANG_SCRIPT[lang]
    tgt = np.array([script_counts(t)[target] for t in samples], float)
    tot = np.array([sum(script_counts(t).values()) for t in samples], float)
    rep = np.array([repetition_rate(t) for t in samples], float)
    bigr = []
    for t in samples:
        ws = words(t)
        bigr.append([(ws[i], ws[i + 1]) for i in range(len(ws) - 1)])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(samples), size=(n_boot, len(samples)))
    pur = tgt[idx].sum(1) / np.maximum(tot[idx].sum(1), 1)
    reps = np.nanmean(rep[idx], axis=1) if not np.isnan(rep).all() else np.full(n_boot, np.nan)
    d2 = []
    for row in idx:
        allb = [b for i in row for b in bigr[i]]
        d2.append(len(set(allb)) / len(allb) if allb else np.nan)

    def ci(v):
        v = np.asarray(v, float)
        v = v[~np.isnan(v)]
        return (float(np.quantile(v, 0.025)), float(np.quantile(v, 0.975))) if len(v) else (np.nan, np.nan)

    return {"script_purity_ci": ci(pur), "repetition_rate_ci": ci(reps), "distinct_2_ci": ci(d2)}


# ------------------------------------------------------------------ change vs gen 0
def change(metric: str, value: float, gen0: float, eps: float = 1e-6) -> float:
    """Signed degradation vs gen 0 (positive = worse).

    'rel' metrics: relative change (only where gen 0 is clearly non-zero, else NaN).
    'abs' metrics: absolute change.
    """
    kind, direction, _ = METRICS[metric]
    if value is None or gen0 is None or math.isnan(value) or math.isnan(gen0):
        return float("nan")
    if kind == "rel":
        if abs(gen0) < eps:
            return float("nan")
        delta = (value - gen0) / abs(gen0)
    else:
        delta = value - gen0
    return -direction * delta

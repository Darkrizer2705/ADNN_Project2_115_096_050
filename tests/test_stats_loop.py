import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from mcindic import stats as S
from mcindic.loop import drop_cut_word

ROOT = Path(__file__).resolve().parents[1]


def _fake(lang_slopes, regime="replace", seeds=(0, 1)):
    rows = []
    for lang, slope in lang_slopes.items():
        for seed in seeds:
            for g in range(6):
                rows.append({"setting": "A", "lang": lang, "regime": regime, "mix_f": np.nan,
                             "vocab": np.nan, "temperature": 1.0, "filter": "none", "seed": seed,
                             "gen": g, "bpc_eval": 1.0 * (1 + slope * g + 0.001 * seed)})
    return pd.DataFrame(rows)


def test_collapse_rate_and_interaction():
    df = S.add_degradation(_fake({"en": 0.02, "te": 0.06}))
    rates = S.collapse_rates(df, "bpc_eval")
    te = rates[rates.lang == "te"].collapse_rate.mean()
    assert abs(te - 0.06) < 0.002
    it = S.interaction_test(df, "bpc_eval", "replace")
    row = it[it.lang_vs_en == "te"].iloc[0]
    assert abs(row.extra_slope - 0.04) < 0.002


def test_safe_fraction_picks_smallest_ok():
    rows = []
    for f, slope in ((0.05, 0.05), (0.1, 0.02), (0.5, 0.0)):
        d = _fake({"hi": slope}, regime="mix")
        d["mix_f"] = f
        rows.append(d)
    df = S.add_degradation(pd.concat(rows, ignore_index=True))
    sf = S.safe_fraction(df, ["bpc_eval"], gen=5)
    assert sf.iloc[0].safe_f == 0.5  # 0.1 -> 10% worse at gen 5, fails 5% tolerance


def test_spearman_ci():
    r = S.spearman_ci([1, 2, 3, 4, 5, 6], [2, 4, 5, 7, 8, 11], n_boot=200)
    assert r["rho"] == 1.0 and r["n"] == 6


def test_drop_cut_word():
    assert drop_cut_word("एक दो ती") == "एक दो"
    assert drop_cut_word("one") == ""


def test_toy_end_to_end_and_resume(tmp_path):
    data = tmp_path / "data"
    subprocess.run([sys.executable, str(ROOT / "scripts/make_toy_data.py"), "--out", str(data),
                    "--words", "30000", "--langs", "te"], check=True, capture_output=True)
    args = [sys.executable, str(ROOT / "scripts/run_loop.py"), "--config", str(ROOT / "configs/toy.yaml"),
            "--lang", "te", "--regime", "replace,accumulate", "--seed", "0", "--gens", "2", "--set",
            f"data_dir={data}", f"out_dir={tmp_path / 'runs'}", "budget_words=5000", "n_fresh=1",
            "eval_words=2000", "heldout_words=1000"]
    r1 = subprocess.run(args, check=True, capture_output=True, text=True)
    assert "train ->" in r1.stdout
    r2 = subprocess.run(args, check=True, capture_output=True, text=True)  # resume: nothing retrained
    assert "train ->" not in r2.stdout
    mfile = next((tmp_path / "runs/toy/te").glob("accumulate*/seed0/metrics.jsonl"))
    rows = [json.loads(l) for l in open(mfile)]
    assert [r["gen"] for r in rows] == [0, 1, 2]
    assert rows[2]["train_words"] == 3 * 5000  # accumulate: D0 + S1 + S2
    out = tmp_path / "res"
    subprocess.run([sys.executable, str(ROOT / "scripts/analyze.py"), "--runs", str(tmp_path / "runs"),
                    "--out", str(out), "--setting", "toy"], check=True, capture_output=True)
    assert (out / "fig_collapse_bpc_eval.png").exists() and (out / "summary.md").exists()


def test_prepare_corpus_with_fake_stream(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "scripts"))
    import prepare_data as P
    from mcindic.clean import CleanConfig

    def art(i):  # every article has different sentences (R7 dedupes sentences corpus-wide)
        tag = "क" * (i + 1)
        return (f"यह लेख {tag} के बारे में है और इसमें दस से ज़्यादा शब्द हैं ताकि वह रहे।\n"
                f"दूसरी पंक्ति {tag} यहाँ है और यह भी काफ़ी लंबी है।")
    rows = [{"id": str(i), "title": "t", "text": art(i)} for i in range(30)] + \
           [{"id": "stub", "title": "s", "text": "गाँव छोटा है"},
            {"id": "dup", "title": "d", "text": art(0)}]  # exact duplicate of article 0 -> no new text
    monkeypatch.setattr(P, "stream_source", lambda lang, source, seed, revision=None: iter(rows))
    P.prepare_corpus("hi", "wikipedia", 10**6, tmp_path, 0, CleanConfig(min_article_words=10))
    st = json.loads((tmp_path / "prepare_stats.json").read_text())
    assert st["stubs_dropped"] == 2 and st["articles_kept"] == 30 and not st["reached_target"]
    assert st["dropped"]["R7_dup"] == 2


def test_run_tag_separates_ablations_and_vocab():
    from mcindic.loop import run_tag
    base = {"backend": "gpt2sp", "vocab_size": 16000, "prompt_words": 16, "budget_words": 2_000_000,
            "max_new_tokens": 128}
    tags = {run_tag("replace", {**base, "vocab_size": v}, None) for v in (8000, 16000, 32000)}
    assert len(tags) == 3 and "replace" in tags          # 16k keeps its existing folder name
    qwen = {**base, "backend": "qwen"}
    assert run_tag("replace", {**qwen, "max_new_tokens": 1150}, None) == "replace_maxnew1150"

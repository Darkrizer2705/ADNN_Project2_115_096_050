import math
from collections import Counter

import pytest

from mcindic import data as D
from mcindic.metrics import Reference, change, corpus_metrics, jsd, repetition_rate


def _articles(n=60, words_per=40):
    return [{"id": str(i), "text": "\n".join(" ".join(f"w{i}x{j}" for j in range(k * 10, k * 10 + 10))
                                                for k in range(words_per // 10))} for i in range(n)]


def test_take_budget_is_exact():
    lines = ["a b c d", "e f g", "h i j k l"]
    out = D.take_budget(lines, 9)
    assert D.n_words(out) == 9 and out[-1] == "h i"
    with pytest.raises(ValueError):
        D.take_budget(lines, 100)


def test_split_pools_disjoint_and_deterministic():
    arts = _articles()
    p1 = D.split_pools(arts, 400, 2, 100, data_seed=0)
    p2 = D.split_pools(arts, 400, 2, 100, data_seed=0)
    assert p1.d0 == p2.d0
    assert D.n_words(p1.d0) == 400 and all(D.n_words(f) == 400 for f in p1.fresh)
    ids = lambda ls: {w.split("x")[0] for l in ls for w in l.split()}  # noqa: E731
    assert not ids(p1.d0) & ids(p1.fresh[0]) and not ids(p1.fresh[0]) & ids(p1.fresh[1])


def test_regimes():
    d0 = ["r " * 10] * 10  # 100 words
    synth = {1: ["s " * 10] * 12, 2: ["t " * 10] * 12}
    fresh = [["f " * 10] * 10]
    assert D.build_training_corpus("replace", 2, d0, synth, fresh, 100, None, 0)[0].startswith("t")
    acc = D.build_training_corpus("accumulate", 2, d0, synth, fresh, 100, None, 0)
    assert D.n_words(acc) == 300  # (k+1) x budget
    mix = D.build_training_corpus("mix", 1, d0, synth, fresh, 100, 0.2, 0)
    c = Counter(w for l in mix for w in l.split())
    assert c["r"] == 20 and c["s"] == 80
    assert D.build_training_corpus("fresh", 1, d0, synth, fresh, 100, None, 0) == fresh[0]


def test_prompts_have_16_words():
    lines = [" ".join(f"w{i}" for i in range(30))] * 5
    ps = D.make_prompts(lines, 16, 0)
    assert all(len(p.split()) == 16 for p in ps)


def test_jsd_and_change_direction():
    a = Counter({"x": 5, "y": 5})
    assert jsd(a, a) == 0
    assert 0.99 < jsd(Counter({"x": 1}), Counter({"y": 1})) <= 1.0
    assert change("bpc_eval", 1.1, 1.0) == pytest.approx(0.1)        # higher bpc = worse
    assert change("distinct_2", 0.9, 1.0) == pytest.approx(0.1)      # lower diversity = worse
    assert change("unigram_jsd", 0.05, 0.01) == pytest.approx(0.04)  # absolute metric
    assert math.isnan(change("distinct_2", 0.5, 0.0))                # gen 0 ~ 0 -> no relative change


def test_repetition_rate():
    assert repetition_rate("a b c d e f g h") == 0
    assert repetition_rate("a b c d a b c d a b c d") > 0.5


def test_reference_and_retention():
    lines = ["common common common common rarea rarea rareb rareb rareb once"]
    ref = Reference.from_lines(lines, "en")
    assert {"rarea", "rareb"} <= ref.count_bands["ret_count_2"] | ref.count_bands["ret_count_3_5"]
    m = corpus_metrics(["common rarea common"], ref, eval_words=100)
    assert 0 < m["ret_count_2"] <= 1 and math.isnan(m["latin_word_rate"])


def test_accumulate_subsample_has_replace_cost():
    d0 = ["r " * 10] * 10
    synth = {1: ["s " * 10] * 12, 2: ["t " * 10] * 12}
    sub = D.build_training_corpus("accumulate", 2, d0, synth, [], 100, None, 0, "subsample")
    assert D.n_words(sub) == 100
    assert {w for l in sub for w in l.split()} <= {"r", "s", "t"}

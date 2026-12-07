"""Build the D0 / held-out / fresh splits from data/{lang}/articles.jsonl without a GPU.

Uses exactly the code path of the experiments (mcindic.data.split_pools, take_budget,
save_lines), so the files are byte-identical to the ones a run writes under
{out_dir}/{setting}/{lang}/pools/data{data_seed}_b{budget}/:

  d0.txt          generation-0 training corpus (budget words, whole articles, last line cut)
  heldout.txt     held-out Wikipedia text (heldout_words)
  fresh_1..3.txt  disjoint real pools for the fresh-data control (budget words each)
  pools.json      word counts

  python scripts/make_splits.py --config configs/base_12gb.yaml --langs en,hi,mr,te
  python scripts/make_splits.py --config configs/setting_b.yaml --langs en,hi --set budget_words=1000000

Then check them: python scripts/verify_splits.py --runs runs
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcindic import data as D  # noqa: E402
from mcindic.config import load_config  # noqa: E402


def build(cfg: dict, lang: str) -> Path:
    root = Path(cfg["out_dir"]) / str(cfg["setting"]) / lang
    pdir = root / "pools" / f"data{cfg.get('data_seed', 0)}_b{cfg['budget_words']}"
    if (pdir / "DONE").exists():
        print(f"{cfg['setting']} {lang}: {pdir} exists, skipped")
        return pdir
    arts = D.load_articles(Path(cfg["data_dir"]) / lang / "articles.jsonl")
    pools = D.split_pools(arts, int(cfg["budget_words"]), int(cfg["n_fresh"]),
                          int(cfg["heldout_words"]), int(cfg.get("data_seed", 0)))
    D.save_lines(pools.d0, pdir / "d0.txt")
    D.save_lines(pools.heldout, pdir / "heldout.txt")
    for i, f in enumerate(pools.fresh, 1):
        D.save_lines(f, pdir / f"fresh_{i}.txt")
    (pdir / "pools.json").write_text(json.dumps(
        {"d0_words": D.n_words(pools.d0), "heldout_words": D.n_words(pools.heldout),
         "n_fresh": len(pools.fresh)}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    (pdir / "DONE").write_text("ok")
    print(f"{cfg['setting']} {lang}: wrote {pdir}")
    return pdir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--langs", default="en,hi,mr,te")
    ap.add_argument("--set", nargs="*", default=[], help="override config values: key=value")
    a = ap.parse_args()
    cfg = load_config(a.config, a.set)
    for lang in a.langs.split(","):
        build(cfg, lang)


if __name__ == "__main__":
    main()

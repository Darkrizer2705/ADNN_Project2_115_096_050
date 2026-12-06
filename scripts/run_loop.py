"""Run the generational loop.

Examples
  # time one full generation-0 unit (train on D0 + generate 2M words) for Hindi
  python scripts/run_loop.py --config configs/base.yaml --lang hi --regime replace --gens 0

  # quick end-to-end check on real data with tiny budgets (minutes, any GPU)
  python scripts/run_loop.py --config configs/base.yaml --lang te --regime replace --tiny

  # Phase 1 for one language, both seeds
  python scripts/run_loop.py --config configs/base.yaml --lang hi --regime replace,accumulate --seed 0,1

  # RQ5 mix runs
  python scripts/run_loop.py --config configs/base.yaml --lang hi --regime mix --mix-f 0.05,0.1,0.2,0.5

  # Setting B vocab sweep
  python scripts/run_loop.py --config configs/setting_b.yaml --lang te --regime replace --set vocab_size=8000
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcindic.config import load_config  # noqa: E402
from mcindic.loop import Runner  # noqa: E402

TINY = {"budget_words": 20000, "heldout_words": 2000, "heldout_eval_lines": 100, "eval_words": 5000,
        "n_fresh": 1, "n_samples_saved": 50, "max_new_tokens": 64, "gens": 1, "n_boot": 20,
        "min_gen_chunk": 64, "init_words_per_continuation": 25, "distinct_words": 5000,
        "heldout_eval_lines": 100}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--lang", required=True, help="comma list or 'all'")
    ap.add_argument("--regime", default="replace", help="comma list: replace,accumulate,mix,fresh")
    ap.add_argument("--mix-f", default=None, help="comma list of real fractions for --regime mix")
    ap.add_argument("--seed", default=None, help="comma list (default: config seeds)")
    ap.add_argument("--gens", type=int, default=None)
    ap.add_argument("--tiny", action="store_true", help="tiny budgets into runs_tiny/ (pipeline check)")
    ap.add_argument("--set", nargs="*", default=[], help="override config values: key=value")
    a = ap.parse_args()

    cfg = load_config(a.config, a.set)
    if a.tiny:
        cfg.update(TINY)
        cfg["out_dir"] = str(cfg["out_dir"]) + "_tiny"
        cfg["n_fresh"] = 1
    langs = cfg["langs"] if a.lang == "all" else a.lang.split(",")
    regimes = a.regime.split(",")
    seeds = [int(s) for s in a.seed.split(",")] if a.seed else list(cfg["seeds"])
    mix_fs = [float(f) for f in a.mix_f.split(",")] if a.mix_f else [None]
    gens = a.gens
    for lang in langs:
        for seed in seeds:
            t = time.time()
            runner = Runner(cfg, lang, seed)
            for regime in regimes:
                fs = mix_fs if regime == "mix" else [None]
                if regime == "mix" and fs == [None]:
                    raise SystemExit("--regime mix needs --mix-f")
                for f in fs:
                    g = gens
                    if regime == "fresh" and g is None:
                        g = min(int(cfg["gens"]), int(cfg["n_fresh"]))
                    out = runner.run(regime, f, g)
                    print(f"done: {out}  ({(time.time() - t) / 60:.1f} min so far)", flush=True)


if __name__ == "__main__":
    main()

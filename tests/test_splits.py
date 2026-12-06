"""make_splits.py must write exactly the pools the experiment loop uses; verify_splits must catch changes."""
import json
import subprocess
import sys
from pathlib import Path

from mcindic import data as D

ROOT = Path(__file__).resolve().parents[1]


def _articles(path: Path, n=400):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for i in range(n):
            text = "\n".join(" ".join(f"w{i}x{j}y{k}" for k in range(12)) for j in range(5))
            f.write(json.dumps({"id": str(i), "title": f"t{i}", "text": text, "words": 60}) + "\n")


def test_make_splits_matches_loop_and_verify(tmp_path):
    data = tmp_path / "data"
    _articles(data / "en" / "articles.jsonl")
    cfg = ROOT / "configs" / "toy.yaml"
    sets = [f"data_dir={data}", f"out_dir={tmp_path / 'runs'}", "budget_words=3000", "heldout_words=500"]
    subprocess.run([sys.executable, str(ROOT / "scripts" / "make_splits.py"), "--config", str(cfg),
                    "--langs", "en", "--set", *sets], check=True)
    pdir = tmp_path / "runs" / "toy" / "en" / "pools" / "data0_b3000"
    pools = D.split_pools(D.load_articles(data / "en" / "articles.jsonl"), 3000, 3, 500, 0)
    assert D.load_lines(pdir / "d0.txt") == pools.d0
    assert D.load_lines(pdir / "fresh_3.txt") == pools.fresh[2]
    assert D.n_words(pools.d0) == 3000

    man = tmp_path / "manifest.json"
    v = [sys.executable, str(ROOT / "scripts" / "verify_splits.py"), "--runs", str(tmp_path / "runs"),
         "--data", str(data)]
    subprocess.run(v + ["--write", str(man)], check=True)
    assert subprocess.run(v + ["--check", str(man)]).returncode == 0
    with open(pdir / "d0.txt", "a", encoding="utf-8") as f:
        f.write("changed\n")
    assert subprocess.run(v + ["--check", str(man)]).returncode == 1

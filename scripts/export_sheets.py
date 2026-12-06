"""Export CSV sheets for the human checks in the plan and the qualitative appendix.

  python scripts/export_sheets.py --runs runs --setting A --lang hi --out sheets

Writes (UTF-8 CSV, opens in Excel / Google Sheets):
  {lang}_rare_inflections_check.csv  50 'rare inflection' words with the stem/suffix split
                                     -> a native reader marks whether the split is a real
                                        stem + inflection (validates the RQ2 proxy)
  {lang}_lid_check.csv               100 generated samples with the LID label -> hand check
  {lang}_qualitative.csv             5 samples from generations 0, 3 and 5 (appendix)
"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcindic.data import load_lines  # noqa: E402
from mcindic.metrics import Reference  # noqa: E402
from mcindic.text import stem_suffix  # noqa: E402


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # BOM so Excel shows Devanagari/Telugu
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


def samples(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")] if path.exists() else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--setting", default="A")
    ap.add_argument("--lang", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--regime", default="replace")
    ap.add_argument("--out", default="sheets")
    ap.add_argument("--lid", default=None, help="fasttext | indiclid | script (optional)")
    ap.add_argument("--lid-model", default="models/lid.176.bin")
    ap.add_argument("--gens", default="0,3,5", help="generations for the qualitative appendix")
    ap.add_argument("--n-examples", type=int, default=5)
    a = ap.parse_args()
    root = Path(a.runs) / a.setting / a.lang
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(0)

    d0_path = next(root.glob("pools/*/d0.txt"))
    ref = Reference.from_lines(load_lines(d0_path), a.lang)
    stem_count = {}
    for w, c in ref.counts.items():
        s = stem_suffix(w)[0]
        stem_count[s] = stem_count.get(s, 0) + c
    words = sorted(ref.rare_inflection)
    rng.shuffle(words)
    write(out / f"{a.lang}_rare_inflections_check.csv",
          ["word", "stem (proxy)", "suffix (proxy)", "count in D0", "stem count in D0",
           "real stem+inflection? (y/n)", "comment"],
          [[w, *stem_suffix(w), ref.counts[w], stem_count[stem_suffix(w)[0]], "", ""] for w in words[:50]])

    gen0 = sorted(root.glob(f"shared_*/seed{a.seed}/gen0/*/S_next_samples.jsonl"))
    s0 = samples(gen0[0]) if gen0 else []
    if s0:
        texts = [s["continuation"] for s in s0[:100]]
        labels = [""] * len(texts)
        if a.lid:
            from mcindic.lid import make_lid
            labels = make_lid(a.lid, a.lid_model, a.lang)(texts)
        write(out / f"{a.lang}_lid_check.csv", ["sample", "LID label", "correct? (y/n)", "comment"],
              [[t, l, "", ""] for t, l in zip(texts, labels)])

    # Qualitative appendix (brief): 5 examples from generations 0, 3 and 5, with an English
    # translation and a short native-reader comment (both filled in by the team).
    want = [int(g) for g in a.gens.split(",")]
    rows = []
    run_dir = root / a.regime / f"seed{a.seed}"
    if not run_dir.exists():  # e.g. 'replace_budget15k': take the shortest matching run name
        cands = sorted(root.glob(f"{a.regime}*/seed{a.seed}"), key=lambda p: len(p.parent.name))
        run_dir = cands[0] if cands else run_dir
    for k in want:
        if k == 0:
            ss = s0
        else:
            f = run_dir / f"gen{k}" / "S_next_samples.jsonl"
            ss = samples(f if f.exists() else run_dir / f"gen{k}" / "evalgen_samples.jsonl")
        rows += [[k, s["prompt"], s["continuation"], "", ""] for s in ss[:a.n_examples]]
    write(out / f"{a.lang}_qualitative.csv",
          ["generation", "prompt (real text)", "model continuation", "English translation",
           "native reader comment"], rows)

if __name__ == "__main__":
    main()

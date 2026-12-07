"""Checksums of the cleaned corpora and splits, and a check against data_manifest/.

  # on the machine that ran the experiments: write the manifest (commit data_manifest/)
  python scripts/verify_splits.py --runs runs --data data --write data_manifest/manifest.json

  # anyone else, after downloading the release or rebuilding: compare
  python scripts/verify_splits.py --runs runs --data data --check data_manifest/manifest.json

For every file it records SHA-256, lines and words (the same word definition as the experiments).
FLORES+ files are checked too but are not redistributed (see data_manifest/README.md).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcindic.text import words  # noqa: E402


def describe(p: Path) -> dict:
    h = hashlib.sha256()
    n_lines = n_words = 0
    with open(p, "rb") as f:
        for raw in f:
            h.update(raw)
            n_lines += 1
            if p.suffix == ".txt":
                n_words += len(words(raw.decode("utf-8")))
    out = {"sha256": h.hexdigest(), "bytes": p.stat().st_size, "lines": n_lines}
    if p.suffix == ".txt":
        out["words"] = n_words
    return out


def collect(runs: Path, data: Path) -> dict:
    files = {}
    for p in sorted(data.glob("*/articles.jsonl")) + sorted(data.glob("*/flores_*.txt")):
        files[p.relative_to(data.parent).as_posix()] = describe(p)
    for p in sorted(runs.glob("*/*/pools/*/*.txt")):
        files[p.relative_to(runs.parent).as_posix()] = describe(p)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--data", default="data")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write")
    g.add_argument("--check")
    a = ap.parse_args()
    runs, data = Path(a.runs), Path(a.data)
    files = collect(runs, data)
    if not files:
        raise SystemExit(f"no articles.jsonl under {data}/ and no pools under {runs}/")
    if a.write:
        Path(a.write).parent.mkdir(parents=True, exist_ok=True)
        Path(a.write).write_text(json.dumps(files, indent=1), encoding="utf-8")
        print(f"wrote {a.write}: {len(files)} files")
        return
    ref = json.loads(Path(a.check).read_text(encoding="utf-8"))
    ref = ref.get("files", ref)  # manifest from export_splits.py or from --write
    ok = bad = 0
    for k, v in files.items():
        if k not in ref:
            print(f"  not in manifest: {k}")
        elif ref[k]["sha256"] == v["sha256"]:
            ok += 1
        else:
            bad += 1
            print(f"  DIFFERENT: {k} (words {v.get('words')} vs {ref[k].get('words')})")
    missing = [k for k in ref if k not in files]
    flores = [k for k in missing if "/flores_" in k]
    print(f"{ok} identical, {bad} different, {len(missing)} in the manifest but not found here"
          + (f" ({len(flores)} are FLORES+ files, which are not redistributed: run "
             "scripts/prepare_data.py to download them)" if flores else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

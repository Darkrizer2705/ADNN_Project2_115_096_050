"""Package the cleaned corpora and splits for release (run once, on the experiment machine).

  python scripts/export_splits.py --runs runs --data data --out release

Writes release/mc_indic_data_<lang>.tar.gz for en, hi, mr and te. Each archive holds:
  data/<lang>/articles.jsonl                cleaned Wikipedia articles (id, title, text, words)
  data/<lang>/*stats.json                   cleaning statistics (prepare / reclean)
  runs/<setting>/<lang>/pools/<split>/*.txt D0, held-out and fresh pools exactly as used
  LICENSE_DATA.md                           licence and attribution
and release/manifest.json with SHA-256, lines and words of every file (commit it as
data_manifest/manifest.json). FLORES+ is NOT included: its terms ask not to redistribute it
publicly; scripts/prepare_data.py downloads it at the revision recorded in the manifest.
Upload the archives as assets of a GitHub release (each is far below the 2 GB limit).
"""
import argparse
import json
import shutil
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.verify_splits import collect  # noqa: E402

LICENSE = """# Licence and attribution

The text in this archive is derived from Wikipedia (Hindi, Marathi, Telugu and English editions,
dump of 2023-11-01, as distributed in the Hugging Face dataset `wikimedia/wikipedia`, revision
b04c8d1ceb2f5cd4588862100d08de323dccfbaa). Wikipedia text is available under the Creative
Commons Attribution-ShareAlike licence (CC BY-SA) and the GNU Free Documentation Licence (GFDL);
see https://dumps.wikimedia.org/legal.html. Attribution: Wikipedia contributors, Wikimedia
Foundation. This derived dataset (cleaned and split) is shared under the same terms, CC BY-SA 4.0.

Changes: NFC normalisation; markup and URLs removed; lines with less than 80% of letters in the
expected script removed; sentence-level deduplication; articles under 50 words removed; split by
article into D0 (2M words), held-out (100k words) and three fresh pools (2M words each).
See https://github.com/Darkrizer2705/ADNN_Project2_115_096_050 (scripts/prepare_data.py,
src/mcindic/clean.py, scripts/make_splits.py).
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs")
    ap.add_argument("--data", default="data")
    ap.add_argument("--out", default="release")
    ap.add_argument("--langs", default="en,hi,mr,te")
    a = ap.parse_args()
    runs, data, out = Path(a.runs), Path(a.data), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    manifest = {"files": collect(runs, data), "flores_revision": {}, "cleaning": {}}
    for lang in a.langs.split(","):
        rev = data / lang / "flores_revision.txt"
        manifest["flores_revision"][lang] = rev.read_text().strip() if rev.exists() else "not recorded"
        for st in ("prepare_stats.json", "reclean_stats.json"):
            if (data / lang / st).exists():
                manifest["cleaning"].setdefault(lang, {})[st] = json.loads((data / lang / st).read_text())
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "LICENSE_DATA.md").write_text(LICENSE, encoding="utf-8")

    for lang in a.langs.split(","):
        members = [p for p in sorted((data / lang).glob("*")) if p.name == "articles.jsonl"
                   or p.name.endswith("stats.json")]
        members += sorted(runs.glob(f"*/{lang}/pools/*/*.txt")) + sorted(runs.glob(f"*/{lang}/pools/*/pools.json"))
        if not members:
            print(f"{lang}: nothing found, skipped")
            continue
        tar_p = out / f"mc_indic_data_{lang}.tar.gz"
        with tarfile.open(tar_p, "w:gz") as tar:
            for p in members:
                tar.add(p, arcname=p.as_posix())
            tar.add(out / "LICENSE_DATA.md", arcname="LICENSE_DATA.md")
            tar.add(out / "manifest.json", arcname="manifest.json")
        print(f"{lang}: {tar_p} ({tar_p.stat().st_size / 1e6:.0f} MB, {len(members)} files)")
    print(f"\nCommit {out}/manifest.json as data_manifest/manifest.json, then upload "
          f"{out}/mc_indic_data_*.tar.gz to a GitHub release.")


if __name__ == "__main__":
    main()

"""Re-apply the current cleaning rules to data that was already downloaded.

Use this if data/ was prepared with an older version of the rules (e.g. 50% script share
and line-level dedupe). Applying the stricter rules to already-cleaned text gives the same
result as cleaning the raw text again, so nothing needs to be downloaded.
The old file is kept as articles_before_reclean.jsonl.

  python scripts/reclean_data.py --langs en,hi,mr,te
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcindic.clean import CleanConfig, CleanStats, clean_article  # noqa: E402
from mcindic.text import words  # noqa: E402

NEEDED: dict = {}             # every language: the run code always builds 3 fresh pools
DEFAULT_NEED = 8_100_000      # D0 2M + held-out 0.1M + 3 fresh pools x 2M


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--langs", default="en,hi,mr,te")
    a = ap.parse_args()
    cfg = CleanConfig()
    for lang in a.langs.split(","):
        d = Path(a.data) / lang
        src = d / "articles.jsonl"
        if not src.exists():
            print(f"{lang}: no {src}, skipped")
            continue
        backup = d / "articles_before_reclean.jsonl"
        if not backup.exists():
            shutil.copy(src, backup)
        stats, seen = CleanStats(), set()
        kept = stubs = total = 0
        with open(backup, encoding="utf-8") as fin, open(src, "w", encoding="utf-8") as fout:
            for l in fin:
                art = json.loads(l)
                text = clean_article(art["text"], lang, cfg, stats, seen)
                if text is None:
                    stubs += 1
                    continue
                art["text"], art["words"] = text, len(words(text))
                fout.write(json.dumps(art, ensure_ascii=False) + "\n")
                kept += 1
                total += art["words"]
        need = NEEDED.get(lang, DEFAULT_NEED)
        st = {"lang": lang, "articles_kept": kept, "stubs_dropped": stubs, "clean_words": total,
              "words_needed": need, "enough": total >= need, "dropped": stats.dropped, "rules": vars(cfg)}
        (d / "reclean_stats.json").write_text(json.dumps(st, indent=1), encoding="utf-8")
        print(f"{lang}: {kept:,} articles, {total:,} clean words "
              f"({'OK' if total >= need else 'NOT ENOUGH: need ' + format(need, ',')})")


if __name__ == "__main__":
    main()

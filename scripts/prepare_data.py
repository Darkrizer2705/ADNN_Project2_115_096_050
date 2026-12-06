"""Download and clean the real data.

  Wikipedia (wikimedia/wikipedia, 20231101 dump) -> data/{lang}/articles.jsonl
  FLORES+ dev / devtest (gated: accept the terms on its HF page, then `hf auth login`)
                                                  -> data/{lang}/flores_dev.txt, flores_devtest.txt
  Sangraha verified (ai4bharat/sangraha) as an alternative source (--source sangraha)

Writes data/{lang}/prepare_stats.json with cleaned words and the share of stubs dropped.

  python scripts/prepare_data.py --langs en,hi,mr,te --target-words 9000000
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcindic.clean import CleanConfig, CleanStats, clean_article, normalize  # noqa: E402
from mcindic.text import words  # noqa: E402

FLORES = {"en": "eng_Latn", "hi": "hin_Deva", "mr": "mar_Deva", "te": "tel_Telu"}
SANGRAHA = {"en": "eng", "hi": "hin", "mr": "mar", "te": "tel"}


def text_field(row: dict) -> str:
    if "text" in row and isinstance(row["text"], str):
        return row["text"]
    strs = [v for v in row.values() if isinstance(v, str)]
    return max(strs, key=len) if strs else ""


def prepare_flores(lang: str, out: Path):
    from huggingface_hub import hf_hub_download
    for split in ("dev", "devtest"):
        p = hf_hub_download("openlanguagedata/flores_plus", f"{split}/{FLORES[lang]}.jsonl",
                            repo_type="dataset")
        lines = []
        with open(p, encoding="utf-8") as f:
            for l in f:
                if l.strip():
                    lines.append(normalize(text_field(json.loads(l))).replace("\n", " ").strip())
        (out / f"flores_{split}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"  FLORES+ {split}: {len(lines)} sentences")


def stream_source(lang: str, source: str, seed: int):
    from datasets import load_dataset
    if source == "wikipedia":
        ds = load_dataset("wikimedia/wikipedia", f"20231101.{lang}", split="train", streaming=True)
    elif source == "sangraha":
        ds = load_dataset("ai4bharat/sangraha", data_dir=f"verified/{SANGRAHA[lang]}", split="train",
                          streaming=True)
    else:
        raise ValueError(source)
    # shuffle buffer so we do not only take the oldest article ids
    return ds.shuffle(seed=seed, buffer_size=20000)


def prepare_corpus(lang: str, source: str, target: int, out: Path, seed: int, cfg: CleanConfig):
    stats = CleanStats()
    sent_seen: set = set()  # R7: sentence-level dedupe across the whole language corpus
    seen = kept = stubs = total_words = 0
    t = time.time()
    with open(out / "articles.jsonl", "w", encoding="utf-8") as f:
        for row in stream_source(lang, source, seed):
            seen += 1
            text = clean_article(text_field(row), lang, cfg, stats, sent_seen)
            if text is None:
                stubs += 1
                continue
            n = len(words(text))
            f.write(json.dumps({"id": str(row.get("id", row.get("doc_id", seen))),
                                "title": row.get("title", ""), "text": text, "words": n},
                               ensure_ascii=False) + "\n")
            kept += 1
            total_words += n
            if kept % 2000 == 0:
                print(f"  {lang}: {kept:,} articles, {total_words:,} words "
                      f"({time.time() - t:.0f}s)", flush=True)
            if total_words >= target:
                break
    st = {"lang": lang, "source": source, "articles_seen": seen, "articles_kept": kept,
          "stubs_dropped": stubs, "stub_share": stubs / max(1, seen), "clean_words": total_words,
          "target_words": target, "reached_target": total_words >= target,
          "lines_in": stats.lines_in, "lines_out": stats.lines_out, "dropped": stats.dropped,
          "rules": vars(cfg)}
    (out / "prepare_stats.json").write_text(json.dumps(st, indent=1), encoding="utf-8")
    print(f"  {lang}: {json.dumps(st)}")
    if total_words < target:
        print(f"  WARNING: {lang} has only {total_words:,} clean words (< {target:,}). "
              "Consider --source sangraha for this language.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", default="en,hi,mr,te")
    ap.add_argument("--source", default="wikipedia", choices=["wikipedia", "sangraha"])
    ap.add_argument("--target-words", type=int, default=9_000_000,
                    help="D0 2M + held-out + 3 fresh x 2M + margin")
    ap.add_argument("--out", default="data")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--skip-flores", action="store_true")
    ap.add_argument("--min-article-words", type=int, default=50)
    a = ap.parse_args()
    cfg = CleanConfig(min_article_words=a.min_article_words)
    for lang in a.langs.split(","):
        out = Path(a.out) / lang
        out.mkdir(parents=True, exist_ok=True)
        print(f"== {lang}")
        if not a.skip_flores:
            prepare_flores(lang, out)
        prepare_corpus(lang, a.source, a.target_words, out, a.seed, cfg)


if __name__ == "__main__":
    main()

"""Tokenizer fertility (tokens per word) on FLORES+ devtest for every language.

  python scripts/measure_fertility.py                       # Qwen tokenizer
  python scripts/measure_fertility.py --sp runs/B/te/shared_v8000/seed0/sp_8000.model --lang te
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcindic.data import load_lines, n_words  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--langs", default="en,hi,mr,te")
    ap.add_argument("--lang", default=None, help="single language (with --sp)")
    ap.add_argument("--model", default="Qwen/Qwen2.5-0.5B")
    ap.add_argument("--sp", default=None, help="SentencePiece .model file instead of --model")
    ap.add_argument("--split", default="flores_devtest")
    a = ap.parse_args()
    if a.sp:
        import sentencepiece as spm
        sp = spm.SentencePieceProcessor(model_file=a.sp)
        enc = sp.encode
    else:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(a.model)
        enc = lambda t: tok.encode(t, add_special_tokens=False)  # noqa: E731
    print(f"{'lang':5} {'words':>8} {'tokens':>8} {'tokens/word':>12} {'chars/token':>12}")
    for lang in ([a.lang] if a.lang else a.langs.split(",")):
        lines = load_lines(Path(a.data) / lang / f"{a.split}.txt")
        toks = sum(len(enc(l)) for l in lines)
        w = n_words(lines)
        chars = sum(len(l) for l in lines)
        print(f"{lang:5} {w:8d} {toks:8d} {toks / w:12.3f} {chars / toks:12.3f}")


if __name__ == "__main__":
    main()

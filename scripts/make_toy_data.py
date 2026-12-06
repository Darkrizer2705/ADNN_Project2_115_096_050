"""Make small fake 'languages' in the right scripts for CPU smoke tests (no download).

The text is gibberish with Zipfian words built from stems + suffixes, conjuncts in
Devanagari/Telugu and a few Latin words mixed into the Indian ones, so every metric
has something to measure. It proves the plumbing, nothing about real languages.

  python scripts/make_toy_data.py --out data_toy --words 80000
"""
import argparse
import json
import random
from pathlib import Path

SYL = {
    "en": (list("bcdfghklmnprstvw"), ["a", "e", "i", "o", "u", "ea", "ou"], ["ed", "ing", "s", "er", "ly", ""]),
    "hi": (list("कगचजतदनपबमयरलवसह") + ["क्ष", "त्र", "स्त", "न्द", "प्र"],
           ["", "ा", "ि", "ी", "ु", "े", "ो"], ["ा", "े", "ी", "ों", "ने", "को", ""]),
    "mr": (list("कगचजतदनपबमयरलवसळ") + ["क्ष", "त्र", "स्थ", "ण्य", "द्ध"],
           ["", "ा", "ि", "ी", "ु", "े", "ो"], ["ला", "चा", "ची", "ने", "त", "ांना", ""]),
    "te": (list("కగచజతదనపబమయరలవసళ") + ["క్ష", "త్ర", "స్త", "ద్య", "ర్థ"],
           ["", "ా", "ి", "ీ", "ు", "ె", "ో"], ["లు", "ని", "కు", "లో", "తో", "గా", ""]),
}


def make_lexicon(lang, rng, n_stems=1500):
    cons, vow, sufs = SYL[lang]
    stems = set()
    while len(stems) < n_stems:
        n = rng.choice([1, 2, 2, 3])
        stems.add("".join(rng.choice(cons) + rng.choice(vow) for _ in range(n)))
    return sorted(stems), sufs


def sentence(lang, stems, sufs, rng, weights):
    n = rng.randint(8, 20)
    ws = []
    for _ in range(n):
        st = rng.choices(stems, weights=weights)[0]
        w = st + rng.choice(sufs)
        if lang != "en" and rng.random() < 0.02:
            w = rng.choice(["computer", "film", "cricket", "office"])
        ws.append(w)
    end = {"en": ".", "hi": "।", "mr": ".", "te": "."}[lang]
    return " ".join(ws) + end


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data_toy")
    ap.add_argument("--words", type=int, default=80000)
    ap.add_argument("--langs", default="en,hi,mr,te")
    a = ap.parse_args()
    for lang in a.langs.split(","):
        rng = random.Random(sum(map(ord, lang)))
        stems, sufs = make_lexicon(lang, rng)
        weights = [1 / (i + 1) ** 1.05 for i in range(len(stems))]
        d = Path(a.out) / lang
        d.mkdir(parents=True, exist_ok=True)
        total, arts = 0, []
        while total < a.words:
            lines = []
            for _ in range(rng.randint(2, 8)):
                line = " ".join(sentence(lang, stems, sufs, rng, weights) for _ in range(rng.randint(1, 3)))
                lines.append(line)
            text = "\n".join(lines)
            n = len(text.split())
            arts.append({"id": str(len(arts)), "title": f"toy {len(arts)}", "text": text, "words": n})
            total += n
        with open(d / "articles.jsonl", "w", encoding="utf-8") as f:
            for art in arts:
                f.write(json.dumps(art, ensure_ascii=False) + "\n")
        for split, k in (("flores_dev", 100), ("flores_devtest", 150)):
            (d / f"{split}.txt").write_text(
                "\n".join(sentence(lang, stems, sufs, rng, weights) for _ in range(k)) + "\n", encoding="utf-8")
        print(f"{lang}: {len(arts)} articles, {total} words -> {d}")


if __name__ == "__main__":
    main()

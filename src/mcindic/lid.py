"""Language-ID wrappers for RQ3 (LID target rate).

  fasttext  : fastText lid.176.bin (covers en, hi, mr, te). Reliable to install.
  indiclid  : AI4Bharat IndicLID (better for Indian languages, also romanised text).
              NOT on PyPI; clone the repo and add it to PYTHONPATH. Its Python API has
              changed between versions, so check `IndicLIDWrapper` against the repo
              README before the main runs (protocol item in the plan).
  script    : script-only guess (cannot separate Hindi from Marathi). Toy/tests only.
"""
from __future__ import annotations

from typing import Callable

from .text import script_counts

_ISO3 = {"hin_Deva": "hi", "mar_Deva": "mr", "tel_Telu": "te", "eng_Latn": "en",
         "hin": "hi", "mar": "mr", "tel": "te", "eng": "en"}


class FastTextLID:
    def __init__(self, model_path: str):
        import fasttext  # fasttext-wheel
        self.model = fasttext.load_model(model_path)

    def __call__(self, texts: list[str]) -> list[str]:
        clean = [t.replace("\n", " ") for t in texts]
        labels, _ = self.model.predict(clean, k=1)
        return [l[0].replace("__label__", "") if l else "unk" for l in labels]


class IndicLIDWrapper:
    def __init__(self, batch_size: int = 64):
        try:
            from ai4bharat.IndicLID import IndicLID  # from the cloned IndicLID repo
        except ImportError as e:
            raise ImportError("IndicLID not importable: clone https://github.com/AI4Bharat/IndicLID, "
                              "download its models and add the repo's Inference/ folder to PYTHONPATH") from e
        self.model = IndicLID(input_threshold=0.5, roman_lid_threshold=0.6)
        self.batch_size = batch_size

    def __call__(self, texts: list[str]) -> list[str]:
        outs = self.model.batch_predict([t.replace("\n", " ") for t in texts], self.batch_size)
        res = []
        for o in outs:  # expected (text, lang_code, score, model_name); verify against repo
            code = o[1] if isinstance(o, (tuple, list)) and len(o) > 1 else str(o)
            res.append(_ISO3.get(code, code))
        return res


def script_lid(texts: list[str], devanagari_lang: str = "hi") -> list[str]:
    out = []
    for t in texts:
        c = script_counts(t)
        top = c.most_common(1)[0][0] if c else "Common"
        out.append({"Latin": "en", "Telugu": "te", "Devanagari": devanagari_lang}.get(top, "unk"))
    return out


def make_lid(kind: str | None, model_path: str | None = None, lang: str = "hi") -> Callable | None:
    if not kind or kind == "none":
        return None
    try:
        if kind == "fasttext":
            return FastTextLID(model_path or "models/lid.176.bin")
        if kind == "indiclid":
            return IndicLIDWrapper()
    except (ImportError, ValueError, OSError) as e:
        print(f"  WARNING: LID '{kind}' unavailable ({e}); lid_target_rate will be empty. "
              "Run setup.sh to install fastText and download models/lid.176.bin.", flush=True)
        return None
    if kind == "script":
        return lambda texts: script_lid(texts, devanagari_lang=lang if lang in ("hi", "mr") else "hi")
    raise ValueError(f"unknown LID kind {kind}")

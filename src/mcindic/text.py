"""Script detection, word segmentation, aksharas and conjuncts.

Everything here is pure Python and deterministic so the same functions are used
for real data, synthetic data and metrics.
"""
from __future__ import annotations

import unicodedata
from collections import Counter
from typing import Iterable

import regex

LANG_SCRIPT = {"en": "Latin", "hi": "Devanagari", "mr": "Devanagari", "te": "Telugu"}

ZWNJ, ZWJ = "‌", "‍"

# A word = letters + combining marks (matras, virama, nukta), with ZWJ/ZWNJ allowed
# inside, and English-style apostrophes between letters.
_WORD_RE = regex.compile(r"[\p{L}\p{M}‌‍]+(?:['’][\p{L}\p{M}]+)*")


# ---------------------------------------------------------------- scripts
def char_script(ch: str) -> str:
    """Script of one character: Latin / Devanagari / Telugu / Other / Common."""
    o = ord(ch)
    if 0x0900 <= o <= 0x097F or 0xA8E0 <= o <= 0xA8FF or 0x1CD0 <= o <= 0x1CFF:
        return "Devanagari"
    if 0x0C00 <= o <= 0x0C7F:
        return "Telugu"
    if ch.isascii() and ch.isalpha():
        return "Latin"
    if 0x00C0 <= o <= 0x024F and ch.isalpha():  # accented Latin
        return "Latin"
    if ch in (ZWJ, ZWNJ):
        return "Common"
    cat = unicodedata.category(ch)
    if cat[0] in "LM":
        return "Other"
    return "Common"


def words(text: str) -> list[str]:
    """Split text into words (letters + marks). Digits and punctuation are dropped."""
    return _WORD_RE.findall(text)


def word_script(word: str) -> str:
    """Majority script of a word's letters ('Common' if none)."""
    c = Counter(s for s in map(char_script, word) if s != "Common")
    return c.most_common(1)[0][0] if c else "Common"


def script_counts(text: str) -> Counter:
    """Count letters/marks per script (ignores Common)."""
    return Counter(s for s in map(char_script, text) if s != "Common")


# ---------------------------------------------------------------- aksharas
# Explicit ranges so the behaviour does not depend on the Unicode version of the
# `regex` module.
_DEVA = dict(
    consonant=set(range(0x0915, 0x093A)) | set(range(0x0958, 0x0960)) | set(range(0x0978, 0x0980)),
    indep_vowel=set(range(0x0904, 0x0915)) | {0x0960, 0x0961} | set(range(0x0972, 0x0978)),
    matra=set(range(0x093A, 0x094D)) - {0x093C, 0x093D} | {0x094E, 0x094F} | set(range(0x0955, 0x0958)) | {0x0962, 0x0963},
    modifier=set(range(0x0900, 0x0904)) | {0x093C} | set(range(0x0951, 0x0955)),
    virama={0x094D},
)
_TELU = dict(
    consonant=set(range(0x0C15, 0x0C3A)) | {0x0C58, 0x0C59, 0x0C5A, 0x0C5D},
    indep_vowel=set(range(0x0C05, 0x0C15)) | {0x0C60, 0x0C61},
    matra=set(range(0x0C3E, 0x0C4D)) | {0x0C55, 0x0C56, 0x0C62, 0x0C63},
    modifier=set(range(0x0C00, 0x0C05)) | {0x0C3C},
    virama={0x0C4D},
)


def _cls(ch: str) -> str:
    o = ord(ch)
    for table in (_DEVA, _TELU):
        for name, s in table.items():
            if o in s:
                return name
    if ch in (ZWJ, ZWNJ):
        return "joiner"
    return "other"


def aksharas(word: str) -> list[str]:
    """Segment a word into aksharas (orthographic syllables).

    An akshara is (C virama)* C matra? modifier*  or  V modifier*.
    For Latin text every letter is its own unit, so len(aksharas(w)) == len(w).
    """
    out: list[str] = []
    prev = None
    for ch in word:
        c = _cls(ch)
        if c == "consonant":
            # continue a conjunct only right after virama (optionally + joiner)
            if out and prev in ("virama", "joiner_after_virama"):
                out[-1] += ch
            else:
                out.append(ch)
        elif c in ("matra", "modifier", "virama"):
            if out:
                out[-1] += ch
            else:
                out.append(ch)
        elif c == "joiner":
            if out:
                out[-1] += ch
            c = "joiner_after_virama" if prev == "virama" else "joiner"
        else:  # independent vowel or any other letter
            out.append(ch)
        prev = c
    return out


def akshara_len(word: str) -> int:
    return len(aksharas(word))


def conjuncts(word: str) -> list[str]:
    """Consonant clusters joined by virama, e.g. 'क्ष', 'स्त्र'. Matras removed.

    A word-final virama (halant with no following consonant) is not a conjunct.
    """
    res = []
    for ak in aksharas(word):
        cons = [ch for ch in ak if _cls(ch) in ("consonant", "virama")]  # joiners dropped
        n_cons = sum(1 for ch in cons if _cls(ch) == "consonant")
        if n_cons >= 2:
            s = "".join(cons)
            # strip trailing virama (dead consonant at the end of the cluster)
            while s and _cls(s[-1]) in ("virama", "joiner"):
                s = s[:-1]
            res.append(s)
    return res


# ---------------------------------------------------------------- morphology proxy
def stem_suffix(word: str, k: int = 1) -> tuple[str, str]:
    """Stem/suffix split used as a morphology proxy: suffix = last k aksharas.

    For Latin we use the last 2 letters per akshara unit so English 'walked' -> ('walk','ed').
    """
    aks = aksharas(word)
    if word_script(word) == "Latin":
        k = 2 * k
    if len(aks) <= k:
        return word, ""
    return "".join(aks[:-k]), "".join(aks[-k:])


def word_counts(texts: Iterable[str]) -> Counter:
    c: Counter = Counter()
    for t in texts:
        c.update(words(t))
    return c


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)

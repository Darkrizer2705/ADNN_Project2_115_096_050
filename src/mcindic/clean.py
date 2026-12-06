"""Cleaning rules (brief section 4.3). Real data always gets R1-R8. Generated text is NOT
filtered by default (brief: "do not filter the generated text except for removing empty
outputs"); the filtering ablation (filter: clean) applies R1-R7 to it.

R1  Unicode NFC normalisation.
R2  Remove control / format characters (keep ZWJ, ZWNJ, newline) and U+FFFD (broken bytes
    from byte-level tokenizers); normalise spaces.
R3  Remove URLs, e-mail addresses and leftover wiki markup ({{...}}, [[...]], == headings ==).
R4  Normalise quotes, dashes and repeated punctuation (e.g. '!!!!' -> '!').
R5  Drop lines with fewer than `min_line_words` words (headings, list fragments).
R6  Drop lines in which < `min_script_share` (80%) of the script characters are in the
    language's own script. Script characters = letters and marks; digits, punctuation and
    spaces belong to every script and are not counted.
R7  Sentence-level deduplication across the whole corpus (sentences split after . ! ? । ॥).
R8  Drop real articles with < `min_article_words` words after R1-R7 (bot stubs).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .text import LANG_SCRIPT, script_counts, words

_URL = re.compile(r"(https?://\S+|www\.\S+|\S+@\S+\.\w+)")
_TEMPLATE = re.compile(r"\{\{.*?\}\}|\[\[|\]\]|\{\||\|\}")
_HEADING = re.compile(r"^\s*=+.*=+\s*$")
_SENT = re.compile(r"(?<=[.!?\u0964\u0965])\s+")
_REPEAT_PUNCT = re.compile(r"([!?.,;:।॥\-])\1{2,}")
_SPACES = re.compile(r"[ \t  -​  　]+")
_QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'",
                         "–": "-", "—": "-", "−": "-"})


@dataclass
class CleanConfig:
    min_line_words: int = 3
    min_script_share: float = 0.8
    min_article_words: int = 50
    dedupe: bool = True


@dataclass
class CleanStats:
    lines_in: int = 0
    lines_out: int = 0
    dropped: dict = field(default_factory=lambda: {"R5_short": 0, "R6_script": 0, "R7_dup": 0})


def normalize(text: str) -> str:
    """R1-R4 on a string (keeps newlines)."""
    text = unicodedata.normalize("NFC", text)                                  # R1
    text = "".join(ch for ch in text if ch in "\n‌‍"
                   or (unicodedata.category(ch)[0] != "C" and ch != "\ufffd"))  # R2
    text = _URL.sub(" ", text)                                                 # R3
    text = "\n".join("" if _HEADING.match(l) else _TEMPLATE.sub(" ", l) for l in text.split("\n"))
    text = text.translate(_QUOTES)                                             # R4
    text = _REPEAT_PUNCT.sub(r"\1", text)
    text = "\n".join(_SPACES.sub(" ", l).strip() for l in text.split("\n"))    # R2
    return text


def script_share(line: str, lang: str) -> float:
    c = script_counts(line)
    total = sum(c.values())
    return c[LANG_SCRIPT[lang]] / total if total else 0.0


def split_sentences(line: str) -> list[str]:
    return [x for x in _SENT.split(line) if x.strip()]


def clean_lines(text: str, lang: str, cfg: CleanConfig, stats: CleanStats | None = None,
                seen: set | None = None) -> list[str]:
    """Apply R1-R7 and return the kept lines. Pass the same `seen` set for a whole corpus
    so R7 deduplicates sentences across articles."""
    stats = stats if stats is not None else CleanStats()
    seen = seen if seen is not None else set()
    out = []
    for line in normalize(text).split("\n"):
        if not line:
            continue
        stats.lines_in += 1
        if script_share(line, lang) < cfg.min_script_share:
            stats.dropped["R6_script"] += 1
            continue
        if cfg.dedupe:
            kept = []
            for sent in split_sentences(line):
                if sent in seen:
                    stats.dropped["R7_dup"] += 1
                    continue
                seen.add(sent)
                kept.append(sent)
            line = " ".join(kept)
        if len(words(line)) < cfg.min_line_words:
            stats.dropped["R5_short"] += 1
            continue
        out.append(line)
        stats.lines_out += 1
    return out


def clean_article(text: str, lang: str, cfg: CleanConfig, stats: CleanStats | None = None,
                  seen: set | None = None) -> str | None:
    """Clean one real article; returns None if it is a stub (R8). `seen` = corpus-wide
    sentence set for R7."""
    lines = clean_lines(text, lang, cfg, stats, seen)
    n = sum(len(words(l)) for l in lines)
    if n < cfg.min_article_words:
        return None
    return "\n".join(lines)


def clean_synthetic(texts: list[str], lang: str, cfg: CleanConfig,
                    stats: CleanStats | None = None) -> list[str]:
    """Filtering ablation: clean generated continuations with the same rules (R1-R7).

    Each continuation is treated as one line (internal newlines become spaces), and
    duplicates are removed across the whole synthetic corpus.
    """
    seen: set = set()
    out = []
    for t in texts:
        kept = clean_lines(t.replace("\n", " "), lang, cfg, stats, seen)
        out.extend(kept)
    return out

"""Toy CPU backend: character n-gram LM with Witten-Bell interpolation.

Only proves the plumbing works (data -> train -> generate -> metrics -> stats -> plots).
Its numbers are NOT findings. 'Tokens' are characters here.
"""
from __future__ import annotations

import math
import pickle
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

from .base import Backend, GenOutput

BOS, EOS = "\x02", "\x03"


class CharNgram:
    def __init__(self, order: int = 5):
        self.order = order
        self.counts: list[dict[str, Counter]] = [defaultdict(Counter) for _ in range(order)]
        self.vocab: set[str] = set()

    def fit(self, lines: list[str]) -> None:
        n = self.order
        for line in lines:
            s = BOS * (n - 1) + line + EOS
            self.vocab.update(line)
            for i in range(n - 1, len(s)):
                ch = s[i]
                for k in range(n):  # context length k
                    self.counts[k][s[i - k:i]][ch] += 1
        self.vocab.add(EOS)
        self.counts = [dict(c) for c in self.counts]
        self._cache: dict = {}

    def prob(self, ctx: str, ch: str) -> float:
        p = 1.0 / (len(self.vocab) + 1)
        for k in range(self.order):
            c = self.counts[k].get(ctx[len(ctx) - k:] if k else "")
            if not c:
                continue
            tot, types = sum(c.values()), len(c)
            p = (c.get(ch, 0) + types * p) / (tot + types)
        return p

    def sample(self, ctx: str, rng: random.Random, temperature: float = 1.0) -> str:
        # Exact sampling from the WB mixture: start at the longest context, stay with
        # prob tot/(tot+types), otherwise back off. Temperature reweights the chosen order.
        for k in range(self.order - 1, -1, -1):
            c = self.counts[k].get(ctx[len(ctx) - k:] if k else "")
            if not c:
                continue
            tot, types = sum(c.values()), len(c)
            if k == 0 or rng.random() < tot / (tot + types):
                key = (k, ctx[len(ctx) - k:] if k else "", temperature)
                if key not in self._cache:
                    chars = list(c)
                    w = [c[x] ** (1.0 / temperature) for x in chars]
                    self._cache[key] = (chars, w)
                chars, w = self._cache[key]
                return rng.choices(chars, weights=w)[0]
        return rng.choice(sorted(self.vocab))


class NgramBackend(Backend):
    name = "ngram"

    def __init__(self, order: int = 5):
        self.order = order

    def train(self, lines, out_dir, seed):
        t = time.time()
        m = CharNgram(self.order)
        m.fit(lines)
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        with open(out_dir / "model.pkl", "wb") as f:
            pickle.dump(m, f)
        return {"steps": 1, "train_tokens": sum(len(l) + 1 for l in lines), "time_s": time.time() - t}

    def _load(self, model_dir) -> CharNgram:
        with open(Path(model_dir) / "model.pkl", "rb") as f:
            m = pickle.load(f)
        m._cache = {}
        return m

    def generate(self, model_dir, prompts, max_new_tokens, temperature, top_p=1.0, seed=0):
        # top_p is ignored by the toy model
        m = self._load(model_dir)
        rng = random.Random(seed)
        out = []
        for p in prompts:
            ctx = (BOS * (m.order - 1) + p)[-(m.order - 1):] if m.order > 1 else ""
            gen = []
            hit = True
            for _ in range(max_new_tokens):
                ch = m.sample(ctx, rng, temperature)
                if ch == EOS:
                    hit = False
                    break
                gen.append(ch)
                ctx = (ctx + ch)[-(m.order - 1):] if m.order > 1 else ""
            out.append(GenOutput("".join(gen), hit, len(gen)))
        return out

    def score_bits(self, model_dir, texts):
        m = self._load(model_dir)
        res = []
        for t in texts:
            s = BOS * (m.order - 1) + t + EOS
            bits = 0.0
            for i in range(m.order - 1, len(s)):
                bits -= math.log2(m.prob(s[max(0, i - m.order + 1):i], s[i]))
            res.append(bits)
        return res

    def count_tokens(self, texts):
        return sum(len(t) for t in texts)

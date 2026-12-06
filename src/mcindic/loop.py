"""The generational loop (resumable).

Directory layout under {out_dir}/{setting}/{lang}/:
  pools/                       D0, held-out and fresh pools (same for every seed)
  shared_{model_key}_b{budget}/seed{s}/  gen-0 model, its eval, S_1 per generation setting, fertility
  {run_tag}/seed{s}/           gen-k models, S_k corpora, samples, metrics.jsonl

Generation 0 is trained once per (language, seed, model) and reused by every regime,
temperature and filtering ablation. S_1 is reused by every regime with the same
generation settings, so those runs differ only from generation 1 on.
"""
from __future__ import annotations

import json
import math
import time
import zlib
from pathlib import Path

from . import data as D
from .backends import make_backend
from .clean import CleanConfig, normalize
from .clean import clean_synthetic
from .lid import make_lid
from .metrics import Reference, corpus_metrics, repetition_rate, sample_level_cis
from .text import words


DEFAULT_BUDGET, DEFAULT_PROMPT_WORDS, DEFAULT_TOP_P, DEFAULT_MAX_NEW = 2_000_000, 16, 0.95, 128
DEFAULT_VOCAB = 16000


def run_tag(regime: str, cfg: dict, mix_f: float | None) -> str:
    """Run folder name; ablation settings that differ from the brief's defaults are added."""
    tag = regime
    if regime == "mix":
        tag += f"_f{mix_f:g}"
    if regime == "accumulate" and cfg.get("accumulate_mode", "all") != "all":
        tag += f"_{cfg['accumulate_mode']}"
    if float(cfg.get("temperature", 1.0)) != 1.0:
        tag += f"_T{cfg['temperature']:g}"
    if float(cfg.get("top_p", DEFAULT_TOP_P)) != DEFAULT_TOP_P:
        tag += f"_topp{cfg['top_p']:g}"
    if cfg.get("filter", "none") != "none":
        tag += f"_filt-{cfg['filter']}"
    if int(cfg["prompt_words"]) != DEFAULT_PROMPT_WORDS:
        tag += f"_prompt{cfg['prompt_words']}"
    if int(cfg["budget_words"]) != DEFAULT_BUDGET:
        tag += f"_budget{int(cfg['budget_words']) // 1000}k"
    if int(cfg["max_new_tokens"]) != DEFAULT_MAX_NEW:
        tag += f"_maxnew{cfg['max_new_tokens']}"
    if cfg.get("backend") == "gpt2sp" and int(cfg.get("vocab_size", DEFAULT_VOCAB)) != DEFAULT_VOCAB:
        tag += f"_v{cfg['vocab_size']}"  # each vocab size needs its own run folder
    return tag


def gen_tag(cfg: dict) -> str:
    """Generation settings that make S_1 (from the shared gen-0 model) different."""
    tag = (f"T{float(cfg.get('temperature', 1.0)):g}_topp{float(cfg.get('top_p', DEFAULT_TOP_P)):g}"
           f"_pw{cfg['prompt_words']}_filt-{cfg.get('filter', 'none')}")
    if int(cfg["max_new_tokens"]) != DEFAULT_MAX_NEW:
        tag += f"_maxnew{cfg['max_new_tokens']}"
    return tag


def model_key(cfg: dict) -> str:
    return f"v{cfg['vocab_size']}" if cfg["backend"] == "gpt2sp" else "base"


def _jdump(obj, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=float), encoding="utf-8")


def _jload(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def drop_cut_word(text: str) -> str:
    """Issue 3: if generation hit the token limit, the last word may be cut; drop it."""
    parts = text.rstrip().rsplit(None, 1)
    return parts[0] if len(parts) == 2 else ""


class Runner:
    def __init__(self, cfg: dict, lang: str, seed: int):
        self.cfg, self.lang, self.seed = cfg, lang, seed
        self.root = Path(cfg["out_dir"]) / str(cfg["setting"]) / lang
        self.shared = self.root / f"shared_{model_key(cfg)}_b{cfg['budget_words']}" / f"seed{seed}"
        self.backend = make_backend(cfg)
        self.clean_cfg = CleanConfig(**cfg.get("clean", {}))  # used only by the filtering ablation
        self._pools()
        self.backend.prepare(self.pools.d0, self.shared)
        self.ref = Reference.from_lines(self.pools.d0, lang)
        self.prompts = D.make_prompts(self.pools.d0, int(cfg["prompt_words"]), seed)
        self.eval_texts = D.load_lines(Path(cfg["data_dir"]) / lang / f"{cfg['eval_set']}.txt")
        self.lid = make_lid(cfg.get("lid"), cfg.get("lid_model"), lang)
        self._fertility()

    # ---------------------------------------------------------------- setup
    def _pools(self):
        c = self.cfg
        pdir = self.root / "pools" / f"data{c.get('data_seed', 0)}_b{c['budget_words']}"
        if (pdir / "DONE").exists():
            fresh = [D.load_lines(pdir / f"fresh_{i}.txt") for i in range(1, int(c["n_fresh"]) + 1)]
            self.pools = D.Pools(D.load_lines(pdir / "d0.txt"), D.load_lines(pdir / "heldout.txt"), fresh)
            return
        arts = D.load_articles(Path(c["data_dir"]) / self.lang / "articles.jsonl")
        self.pools = D.split_pools(arts, int(c["budget_words"]), int(c["n_fresh"]),
                                   int(c["heldout_words"]), int(c.get("data_seed", 0)))
        D.save_lines(self.pools.d0, pdir / "d0.txt")
        D.save_lines(self.pools.heldout, pdir / "heldout.txt")
        for i, f in enumerate(self.pools.fresh, 1):
            D.save_lines(f, pdir / f"fresh_{i}.txt")
        _jdump({"d0_words": D.n_words(self.pools.d0), "heldout_words": D.n_words(self.pools.heldout),
                "n_fresh": len(self.pools.fresh)},
               pdir / "pools.json")
        (pdir / "DONE").write_text("ok")

    def _fertility(self):
        p = self.shared / "fertility.json"
        if p.exists():
            return
        toks = self.backend.count_tokens(self.eval_texts)
        nw = D.n_words(self.eval_texts)
        d0_sample = self.pools.d0[:2000]
        _jdump({"eval_tokens": toks, "eval_words": nw, "fertility": toks / max(1, nw),
                "d0_sample_fertility": self.backend.count_tokens(d0_sample) / max(1, D.n_words(d0_sample)),
                "reference": self.ref.sizes()}, p)

    # ---------------------------------------------------------------- pieces
    def train(self, lines: list[str], model_dir: Path) -> dict:
        info_p = model_dir / "train_info.json"
        if self.backend.model_exists(model_dir):
            return _jload(info_p)
        print(f"  train -> {model_dir} ({D.n_words(lines):,} words)", flush=True)
        info = self.backend.train(lines, model_dir, self.seed)
        info["train_words"] = D.n_words(lines)
        _jdump(info, info_p)
        self.backend.mark_done(model_dir)
        return info

    def evaluate(self, model_dir: Path, out: Path) -> dict:
        if out.exists():
            return _jload(out)
        t = time.time()
        bits = self.backend.score_bits(model_dir, self.eval_texts)
        chars = sum(len(x) for x in self.eval_texts)
        res = {"bpc_eval": sum(bits) / chars, "bits_per_sent_eval": sum(bits) / len(bits)}
        res["bpc_eval_ci"] = self._bpc_ci(bits, [len(x) for x in self.eval_texts])
        n_held = self.cfg.get("heldout_eval_lines")
        held = self.pools.heldout[: int(n_held)] if n_held else self.pools.heldout
        if held:
            hb = self.backend.score_bits(model_dir, held)
            res["bpc_heldout"] = sum(hb) / sum(len(x) for x in held)
            res["bpc_heldout_ci"] = self._bpc_ci(hb, [len(x) for x in held])
        res["time_eval_s"] = time.time() - t
        _jdump(res, out)
        return res

    def _bpc_ci(self, bits: list[float], chars: list[int]) -> list[float]:
        """95% bootstrap CI of bits per character over test sentences (brief: 1,000 resamples)."""
        import numpy as np
        b, c = np.asarray(bits), np.asarray(chars)
        rng = np.random.default_rng(self.seed)
        idx = rng.integers(0, len(b), size=(int(self.cfg.get("n_boot", 1000)), len(b)))
        vals = b[idx].sum(1) / c[idx].sum(1)
        return [float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))]

    def generate_words(self, model_dir: Path, target_words: int, out_dir: Path, tag: str) -> dict:
        """Generate continuations until the cleaned corpus has >= target_words words.

        Saves: {tag}_raw.txt (normalised continuations, for metrics), {tag}_train.txt
        (cleaned, for training) and {tag}_samples.jsonl (first n samples with prompts).
        """
        raw_p, train_p = out_dir / f"{tag}_raw.txt", out_dir / f"{tag}_train.txt"
        info_p = out_dir / f"{tag}_geninfo.json"
        if info_p.exists():
            return _jload(info_p)
        c = self.cfg
        t0 = time.time()
        raw, kept, samples = [], [], []
        n_cont, n_hit, n_tok = 0, 0, 0
        wpc = float(c.get("init_words_per_continuation", 40))
        chunk = 0
        salt = zlib.crc32(f"{out_dir}/{tag}".encode())  # stable across processes
        pi = salt % len(self.prompts)
        cleaned_words = 0
        while cleaned_words < target_words:
            need = target_words - cleaned_words
            n = max(int(c.get("min_gen_chunk", 64)), math.ceil(need / max(wpc, 1.0) * 1.15))
            prompts = [self.prompts[(pi + i) % len(self.prompts)] for i in range(n)]
            pi += n
            outs = self.backend.generate(model_dir, prompts, int(c["max_new_tokens"]),
                                         float(c.get("temperature", 1.0)),
                                         top_p=float(c.get("top_p", DEFAULT_TOP_P)),
                                         seed=(self.seed * 1_000_003 + chunk * 7919 + salt) % (2**31 - 1))
            chunk += 1
            texts = []
            for p, o in zip(prompts, outs):
                n_cont += 1
                n_hit += o.hit_limit
                n_tok += o.n_tokens
                t = normalize(o.text).replace("\n", " ").strip()
                if o.hit_limit and c.get("drop_cut_last_word", True):
                    t = drop_cut_word(t)
                if not t:
                    continue
                if len(samples) < int(c.get("n_samples_saved", 500)):
                    samples.append({"prompt": p, "continuation": t, "hit_limit": o.hit_limit})
                raw.append(t)
                texts.append(t)
            # Brief: no filtering except removing empty outputs (done above). Ablations:
            #   filter=clean       the same cleaning rules as the real data (R1-R7)
            #   filter=repetition  drop continuations with > filter_max_rep repeated 4-grams
            filt = c.get("filter", "none")
            if filt == "clean":
                new = clean_synthetic(texts, self.lang, self.clean_cfg)
            elif filt == "repetition":
                new = [t for t in texts if not (repetition_rate(t) > float(c.get("filter_max_rep", 0.2)))]
            elif filt == "none":
                new = texts
            else:
                raise ValueError(f"unknown filter {filt}")
            kept.extend(new)
            cleaned_words += D.n_words(new)
            got_words = sum(len(words(t)) for t in texts)
            wpc = max(1.0, got_words / max(1, len(outs)) * (D.n_words(new) / max(1, got_words)))
            if chunk > int(c.get("max_gen_chunks", 50)):
                raise RuntimeError(f"generation is not producing enough clean text ({cleaned_words} words)")
        D.save_lines(raw, raw_p)
        D.save_lines(D.take_budget(kept, target_words), train_p)
        with open(out_dir / f"{tag}_samples.jsonl", "w", encoding="utf-8") as f:
            for s in samples:
                f.write(json.dumps(s, ensure_ascii=False) + "\n")
        raw_words = sum(len(words(t)) for t in raw)
        info = {"continuations": n_cont, "share_hit_limit": n_hit / max(1, n_cont),
                "words_per_continuation": raw_words / max(1, len(raw)),
                "tokens_generated": n_tok, "raw_words": raw_words,
                "clean_words_kept": target_words, "time_generate_s": time.time() - t0}
        _jdump(info, info_p)
        return info

    def gen_metrics(self, raw_path: Path, samples_path: Path, out: Path) -> dict:
        if out.exists():
            return _jload(out)
        raw = D.load_lines(raw_path)
        m = corpus_metrics(raw, self.ref, int(self.cfg["eval_words"]),
                           distinct_words=int(self.cfg.get("distinct_words", 50000)))
        samples = [json.loads(l)["continuation"] for l in open(samples_path, encoding="utf-8")]
        if self.lid is not None and samples:
            preds = self.lid(samples)
            m["lid_target_rate"] = sum(p == self.lang for p in preds) / len(preds)
        m.update(sample_level_cis(samples, self.lang, int(self.cfg.get("n_boot", 200)), self.seed))
        _jdump(m, out)
        return m

    def real_ceiling(self) -> dict:
        """Metrics of real text (fresh pool 1) against D0: the best any model could do."""
        p = self.root / "pools" / f"real_ceiling_b{self.cfg['budget_words']}_eval{self.cfg['eval_words']}.json"
        if p.exists():
            return _jload(p)
        src = self.pools.fresh[0] if self.pools.fresh else self.pools.heldout
        m = corpus_metrics(src, self.ref, int(self.cfg["eval_words"]),
                           distinct_words=int(self.cfg.get("distinct_words", 50000)))
        _jdump(m, p)
        return m

    # ---------------------------------------------------------------- main loop
    def run(self, regime: str, mix_f: float | None = None, gens: int | None = None) -> Path:
        c = self.cfg
        G = int(gens if gens is not None else c["gens"])
        tag = run_tag(regime, c, mix_f)
        run_dir = self.root / tag / f"seed{self.seed}"
        keep = c.get("keep_models", "gen0")
        budget = int(c["budget_words"])
        gtag = gen_tag(c)
        print(f"== {c['setting']} {self.lang} {tag} seed{self.seed} gens 0..{G}", flush=True)
        self.real_ceiling()
        synth: dict[int, list[str]] = {}
        rows = []
        for k in range(G + 1):
            t_train = 0.0
            if k == 0:
                model_dir = self.shared / "gen0" / "model"
                info = self.train(self.pools.d0, model_dir)
                if "time_s" in info:
                    t_train = info["time_s"]
                ev = self.evaluate(model_dir, self.shared / "gen0" / "eval.json")
                gdir = self.shared / "gen0" / gtag
            else:
                if regime in ("replace", "accumulate", "mix") and k not in synth:
                    raise RuntimeError("missing synthetic corpus")
                lines = D.build_training_corpus(regime, k, self.pools.d0, synth, self.pools.fresh,
                                                budget, mix_f, self.seed,
                                                c.get("accumulate_mode", "all"))
                model_dir = run_dir / f"gen{k}" / "model"
                info = self.train(lines, model_dir)
                t_train = info.get("time_s", 0.0)
                ev = self.evaluate(model_dir, run_dir / f"gen{k}" / "eval.json")
                gdir = run_dir / f"gen{k}"
            # generate: S_{k+1} (budget words) if it will be trained on, else eval sample only
            # Generate S_{k+1} (budget words) if it will be trained on, else only an eval
            # sample. Gen 0 always makes the full S_1 so every regime shares the same
            # gen-0 sample and metrics.
            want_train = D.needs_synthetic(regime) and k < G
            full = want_train or k == 0
            target = budget if full else int(c["eval_words"])
            name = "S_next" if full else "evalgen"
            if not (gdir / f"{name}_geninfo.json").exists():
                if (model_dir / "DELETED").exists():  # resumed with more generations
                    print(f"  weights of gen {k} were deleted; retraining", flush=True)
                    for m in ("DONE", "DELETED"):
                        (model_dir / m).unlink(missing_ok=True)
                    info = self.train(self.pools.d0 if k == 0 else lines, model_dir)
                print(f"  generate {target:,} words from gen {k} ({name})", flush=True)
            ginfo = self.generate_words(model_dir, target, gdir, name)
            if want_train:
                synth[k + 1] = D.load_lines(gdir / f"{name}_train.txt")
            gm = self.gen_metrics(gdir / f"{name}_raw.txt", gdir / f"{name}_samples.jsonl",
                                  gdir / f"{name}_metrics.json")
            row = {"setting": c["setting"], "lang": self.lang, "regime": regime,
                   "mix_f": mix_f if mix_f is not None else float("nan"),
                   "vocab": c.get("vocab_size") if c["backend"] == "gpt2sp" else float("nan"),
                   "temperature": float(c.get("temperature", 1.0)), "filter": c.get("filter", "none"),
                   "top_p": float(c.get("top_p", DEFAULT_TOP_P)), "prompt_words": int(c["prompt_words"]),
                   "budget": int(c["budget_words"]), "max_new_tokens": int(c["max_new_tokens"]),
                   "accumulate_mode": c.get("accumulate_mode", "all") if regime == "accumulate" else "",
                   "seed": self.seed, "gen": k, **ev, **gm,
                   "train_steps": info.get("steps"), "train_tokens": info.get("train_tokens"),
                   "train_words": info.get("train_words"), "time_train_s": t_train,
                   "time_generate_s": ginfo.get("time_generate_s"),
                   "words_per_continuation": ginfo.get("words_per_continuation"),
                   "share_hit_limit": ginfo.get("share_hit_limit")}
            rows.append(row)
            print(f"  gen {k}: bpc_eval={ev['bpc_eval']:.4f} distinct_2={gm['distinct_2']:.3f} "
                  f"ret_rare_lexeme={gm['ret_rare_lexeme']:.3f} purity={gm['script_purity']:.3f}",
                  flush=True)
            if k > 0 and keep in ("none", "gen0"):
                self.backend.delete(model_dir)
        run_dir.mkdir(parents=True, exist_ok=True)
        with open(run_dir / "metrics.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False, default=float) + "\n")
        (run_dir / "DONE").write_text("ok")
        return run_dir

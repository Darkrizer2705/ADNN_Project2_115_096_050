"""GPU backends.

Setting A: Qwen2.5-0.5B (pretrained) fully fine-tuned each generation from the original
           checkpoint; generation with vLLM (separate process, so GPU memory is freed),
           falling back to Hugging Face `generate`.
Setting B: small GPT-2 trained from scratch each generation, with a SentencePiece
           tokenizer trained once on D0 (vocab size = the RQ4 fertility lever).

Training uses a plain PyTorch loop (no Trainer) so library API drift cannot break it:
lines are joined with EOS, packed into blocks, trained for a fixed number of epochs
(issues 4-5: optimizer steps are logged so the step differences are visible).
"""
from __future__ import annotations

import gc
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .base import Backend, GenOutput


os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")


def _torch():
    import torch
    try:
        from transformers.utils import logging as hf_logging
        hf_logging.disable_progress_bar()
        hf_logging.set_verbosity_error()
    except ImportError:
        pass
    return torch


# ------------------------------------------------------------------ tokenizer adapters
class HFTok:
    def __init__(self, name_or_path: str):
        from transformers import AutoTokenizer
        self.tok = AutoTokenizer.from_pretrained(name_or_path)
        self.eos_id = self.tok.eos_token_id
        self.path = name_or_path

    def encode(self, text: str) -> list[int]:
        return self.tok.encode(text, add_special_tokens=False)

    def decode(self, ids: list[int]) -> str:
        return self.tok.decode(ids, skip_special_tokens=True)

    @property
    def vocab_size(self) -> int:
        return len(self.tok)

    def save(self, out_dir: Path) -> None:
        self.tok.save_pretrained(out_dir)


class SPTok:
    def __init__(self, model_file: str):
        import sentencepiece as spm
        self.sp = spm.SentencePieceProcessor(model_file=str(model_file))
        self.eos_id = self.sp.eos_id()
        self.path = model_file

    @staticmethod
    def train(lines: list[str], prefix: Path, vocab_size: int, model_type: str = "bpe",
              max_sentences: int = 2_000_000) -> Path:
        import sentencepiece as spm
        prefix.parent.mkdir(parents=True, exist_ok=True)
        txt = prefix.with_suffix(".train.txt")
        txt.write_text("\n".join(lines), encoding="utf-8")
        spm.SentencePieceTrainer.train(
            input=str(txt), model_prefix=str(prefix), vocab_size=vocab_size, model_type=model_type,
            character_coverage=1.0, byte_fallback=True, unk_id=0, bos_id=1, eos_id=2, pad_id=3,
            input_sentence_size=max_sentences, shuffle_input_sentence=True,
            normalization_rule_name="identity",  # keep NFC text exactly as cleaned
            num_threads=os.cpu_count() or 4, minloglevel=2,
            # vocab larger than the data supports -> let SP shrink instead of failing
            hard_vocab_limit=False)
        txt.unlink()
        return prefix.with_suffix(".model")

    def encode(self, text: str) -> list[int]:
        return self.sp.encode(text)

    def decode(self, ids: list[int]) -> str:
        return self.sp.decode(ids)

    @property
    def vocab_size(self) -> int:
        return self.sp.get_piece_size()


# ------------------------------------------------------------------ shared torch LM backend
class TorchLMBackend(Backend):
    """Shared training / scoring / HF-generation code. Subclasses define tokenizer + model."""

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.tok = None

    # -- to implement
    def new_model(self):
        raise NotImplementedError

    def load_model(self, model_dir: Path):
        from transformers import AutoModelForCausalLM
        return AutoModelForCausalLM.from_pretrained(model_dir, **_dtype_kw(self._dtype())).to(self.device)

    # -- helpers
    @property
    def device(self):
        torch = _torch()
        return "cuda" if torch.cuda.is_available() else "cpu"

    def _dtype(self):
        torch = _torch()
        # fp32 master weights + bf16 autocast (default, needs ~12 GB VRAM for Qwen 0.5B).
        # weights_bf16: true halves memory (fits ~8 GB) at some precision cost; say so in the report.
        return torch.bfloat16 if self.cfg.get("weights_bf16", False) else torch.float32

    def _autocast(self):
        torch = _torch()
        if self.device == "cuda" and self.cfg.get("bf16", True) and torch.cuda.is_bf16_supported():
            return torch.autocast("cuda", dtype=torch.bfloat16)
        if self.device == "cuda" and self.cfg.get("fp16_fallback", True):
            return torch.autocast("cuda", dtype=torch.float16)
        import contextlib
        return contextlib.nullcontext()

    def count_tokens(self, texts):
        return sum(len(self.tok.encode(t)) for t in texts)

    def _blocks(self, lines: list[str], block: int) -> list[list[int]]:
        stream: list[int] = []
        for l in lines:
            stream.extend(self.tok.encode(l))
            stream.append(self.tok.eos_id)
        n = len(stream) // block
        return [stream[i * block:(i + 1) * block] for i in range(n)], len(stream)

    # -- training
    def train(self, lines, out_dir, seed):
        torch = _torch()
        c = self.cfg
        t0 = time.time()
        random.seed(seed)
        torch.manual_seed(seed)
        block = int(c.get("block_size", 512))
        blocks, n_tok = self._blocks(lines, block)
        if not blocks:
            raise ValueError("training corpus shorter than one block")
        model = self.new_model().to(self.device)
        if c.get("grad_checkpointing", False) and hasattr(model, "gradient_checkpointing_enable"):
            model.gradient_checkpointing_enable()
            if hasattr(model.config, "use_cache"):
                model.config.use_cache = False
        model.train()
        bs = int(c.get("batch_size", 8))
        accum = int(c.get("grad_accum", 1))
        epochs = float(c.get("epochs", 1))
        steps_per_epoch = math.ceil(len(blocks) / (bs * accum))
        total_steps = max(1, int(round(steps_per_epoch * epochs)))
        opt = torch.optim.AdamW(model.parameters(), lr=float(c.get("lr", 3e-5)),
                                weight_decay=float(c.get("weight_decay", 0.0)), betas=(0.9, 0.95))
        warm = int(total_steps * float(c.get("warmup_frac", 0.05)))

        def lr_lambda(step):
            if step < warm:
                return (step + 1) / max(1, warm)
            prog = (step - warm) / max(1, total_steps - warm)
            return max(0.0, 0.5 * (1 + math.cos(math.pi * prog)))  # cosine to 0

        sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_lambda)
        if self.device == "cuda":
            torch.cuda.reset_peak_memory_stats()
        rng = random.Random(seed)
        step, micro, losses = 0, 0, []
        order: list[int] = []
        while step < total_steps:
            if not order:
                order = list(range(len(blocks)))
                rng.shuffle(order)
            idx, order = order[:bs], order[bs:]
            x = torch.tensor([blocks[i] for i in idx], device=self.device)
            with self._autocast():
                loss = model(input_ids=x, labels=x).loss / accum
            loss.backward()
            micro += 1
            if micro % accum == 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), float(c.get("max_grad_norm", 1.0)))
                opt.step()
                sched.step()
                opt.zero_grad(set_to_none=True)
                step += 1
                losses.append(loss.item() * accum)
                if step % int(c.get("log_every", 50)) == 0 or step == total_steps:
                    print(f"    step {step}/{total_steps} loss {sum(losses[-50:]) / len(losses[-50:]):.4f}",
                          flush=True)
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        if c.get("save_bf16", False):
            model = model.to(torch.bfloat16)  # half the disk; scoring/generation use bf16 anyway
        model.save_pretrained(out_dir)
        self.save_tokenizer(out_dir)
        peak_gb = torch.cuda.max_memory_allocated() / 1e9 if self.device == "cuda" else 0.0
        if peak_gb:
            print(f"    peak GPU memory during training: {peak_gb:.2f} GB", flush=True)
        del model, opt
        _free()
        return {"steps": total_steps, "peak_gpu_gb": peak_gb, "train_tokens": n_tok, "blocks": len(blocks),
                "final_loss": float(sum(losses[-20:]) / max(1, len(losses[-20:]))),
                "time_s": time.time() - t0}

    def save_tokenizer(self, out_dir: Path) -> None:
        pass

    # -- scoring
    def score_bits(self, model_dir, texts):
        torch = _torch()
        model = self.load_model(model_dir).eval()
        bs = int(self.cfg.get("score_batch_size", 16))
        max_len = int(self.cfg.get("score_max_len", self.cfg.get("block_size", 512)))
        res = []
        with torch.no_grad():
            for i in range(0, len(texts), bs):
                batch = [[self.tok.eos_id] + self.tok.encode(t)[: max_len - 1] for t in texts[i:i + bs]]
                L = max(len(b) for b in batch)
                ids = torch.full((len(batch), L), self.tok.eos_id, dtype=torch.long)
                mask = torch.zeros((len(batch), L), dtype=torch.long)
                for j, b in enumerate(batch):
                    ids[j, :len(b)] = torch.tensor(b)
                    mask[j, :len(b)] = 1
                ids, mask = ids.to(self.device), mask.to(self.device)
                with self._autocast():
                    logits = model(input_ids=ids, attention_mask=mask).logits.float()
                logp = torch.log_softmax(logits[:, :-1], -1)
                tgt = ids[:, 1:]
                nll = -logp.gather(-1, tgt.unsqueeze(-1)).squeeze(-1) * mask[:, 1:]
                res.extend((nll.sum(1) / math.log(2)).tolist())
        del model
        _free()
        return res

    # -- generation with Hugging Face
    def hf_generate(self, model_dir, prompts, max_new_tokens, temperature, top_p, seed):
        torch = _torch()
        torch.manual_seed(seed)
        model = self.load_model(model_dir).eval()
        bs = int(self.cfg.get("gen_batch_size", 32))
        out: list[GenOutput] = []
        eos = self.tok.eos_id
        with torch.no_grad():
            for i in range(0, len(prompts), bs):
                enc = [self.tok.encode(p) for p in prompts[i:i + bs]]
                L = max(len(e) for e in enc)
                ids = torch.full((len(enc), L), eos, dtype=torch.long)
                mask = torch.zeros((len(enc), L), dtype=torch.long)
                for j, e in enumerate(enc):  # left padding
                    ids[j, L - len(e):] = torch.tensor(e)
                    mask[j, L - len(e):] = 1
                ids, mask = ids.to(self.device), mask.to(self.device)
                with self._autocast():
                    gen = model.generate(input_ids=ids, attention_mask=mask, do_sample=True,
                                         temperature=temperature, top_k=0, top_p=top_p,
                                         max_new_tokens=max_new_tokens, pad_token_id=eos,
                                         eos_token_id=eos)
                for row in gen[:, L:].tolist():
                    if eos in row:
                        row, hit = row[:row.index(eos)], False
                    else:
                        hit = True
                    out.append(GenOutput(self.tok.decode(row), hit, len(row)))
        del model
        _free()
        return out

    def generate(self, model_dir, prompts, max_new_tokens, temperature, top_p=1.0, seed=0):
        return self.hf_generate(model_dir, prompts, max_new_tokens, temperature, top_p, seed)


# ------------------------------------------------------------------ Setting A
class QwenBackend(TorchLMBackend):
    name = "qwen"

    def __init__(self, cfg: dict):
        super().__init__(cfg)
        self.base = cfg.get("base_model", "Qwen/Qwen2.5-0.5B")
        self.tok = HFTok(self.base)

    def new_model(self):
        from transformers import AutoModelForCausalLM
        return AutoModelForCausalLM.from_pretrained(self.base, **_dtype_kw(self._dtype()))

    def save_tokenizer(self, out_dir):
        self.tok.save(out_dir)

    def generate(self, model_dir, prompts, max_new_tokens, temperature, top_p=1.0, seed=0):
        if self.cfg.get("use_vllm", True):
            try:
                return vllm_generate(model_dir, prompts, max_new_tokens, temperature, top_p, seed,
                                     float(self.cfg.get("vllm_gpu_memory", 0.6)),
                                     int(self.cfg.get("vllm_max_model_len", 1024)))
            except Exception as e:  # noqa: BLE001
                print(f"    vLLM failed ({e}); falling back to Hugging Face generate", flush=True)
        return self.hf_generate(model_dir, prompts, max_new_tokens, temperature, top_p, seed)


# ------------------------------------------------------------------ Setting B
class GPT2SPBackend(TorchLMBackend):
    name = "gpt2sp"

    def __init__(self, cfg: dict):
        super().__init__(cfg)
        self.vocab = int(cfg.get("vocab_size", 16000))

    def prepare(self, d0_lines, work_dir):
        prefix = Path(work_dir) / f"sp_{self.vocab}"
        model_file = prefix.with_suffix(".model")
        if not model_file.exists():
            SPTok.train(d0_lines, prefix, self.vocab, self.cfg.get("sp_model_type", "bpe"))
        self.tok = SPTok(str(model_file))

    def new_model(self):
        from transformers import GPT2Config, GPT2LMHeadModel
        c = self.cfg
        conf = GPT2Config(vocab_size=self.tok.vocab_size, n_positions=int(c.get("block_size", 512)),
                          n_embd=int(c.get("n_embd", 512)), n_layer=int(c.get("n_layer", 6)),
                          n_head=int(c.get("n_head", 8)), bos_token_id=self.tok.eos_id,
                          eos_token_id=self.tok.eos_id, pad_token_id=self.tok.eos_id)
        return GPT2LMHeadModel(conf)

    def save_tokenizer(self, out_dir):
        (Path(out_dir) / "sp_model_path.txt").write_text(str(self.tok.path))


# ------------------------------------------------------------------ vLLM (subprocess)
def vllm_generate(model_dir, prompts, max_new_tokens, temperature, top_p, seed, gpu_mem, max_model_len):
    """Run vLLM in a child process so all GPU memory is released when it exits."""
    with tempfile.TemporaryDirectory() as td:
        inp, outp = Path(td) / "in.json", Path(td) / "out.json"
        inp.write_text(json.dumps({"prompts": prompts}, ensure_ascii=False), encoding="utf-8")
        cmd = [sys.executable, "-m", "mcindic.backends.vllm_worker", "--model", str(model_dir),
               "--inp", str(inp), "--out", str(outp), "--max-tokens", str(max_new_tokens),
               "--temperature", str(temperature), "--top-p", str(top_p), "--seed", str(seed),
               "--gpu-mem", str(gpu_mem),
               "--max-model-len", str(max_model_len)]
        env = os.environ.copy()  # make `mcindic` importable in the child process
        src = str(Path(__file__).resolve().parents[2])
        env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
        subprocess.run(cmd, check=True, env=env)
        res = json.loads(outp.read_text(encoding="utf-8"))
    return [GenOutput(r["text"], r["finish_reason"] == "length", r["n_tokens"]) for r in res]


# ------------------------------------------------------------------ utils
def _dtype_kw(dtype) -> dict:
    """transformers >= 4.56 uses `dtype`; older versions use `torch_dtype`."""
    import transformers
    try:
        major, minor = (int(x) for x in transformers.__version__.split(".")[:2])
    except ValueError:
        major, minor = 4, 0
    return {"dtype": dtype} if (major, minor) >= (4, 56) else {"torch_dtype": dtype}


def _free():
    gc.collect()
    try:
        torch = _torch()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass


def make_backend(cfg: dict) -> Backend:
    kind = cfg["backend"]
    if kind == "ngram":
        from .ngram import NgramBackend
        return NgramBackend(int(cfg.get("order", 5)))
    if kind == "qwen":
        return QwenBackend(cfg)
    if kind == "gpt2sp":
        return GPT2SPBackend(cfg)
    raise ValueError(f"unknown backend {kind}")

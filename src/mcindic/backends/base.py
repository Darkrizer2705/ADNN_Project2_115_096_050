"""Backend interface: every model family (toy n-gram, Qwen, GPT-2) implements this."""
from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path


@dataclass
class GenOutput:
    text: str          # continuation only (prompt not included)
    hit_limit: bool    # True if generation stopped at max_new_tokens (last word may be cut)
    n_tokens: int


class Backend:
    name = "base"

    def prepare(self, d0_lines: list[str], work_dir: Path) -> None:
        """One-time per (language, seed) setup, e.g. training a tokenizer on D0."""

    def train(self, lines: list[str], out_dir: Path, seed: int) -> dict:
        """Train generation-k model on `lines` from the base initialisation. Returns info
        such as optimizer steps and token counts (logged for issues 4-5)."""
        raise NotImplementedError

    def generate(self, model_dir: Path, prompts: list[str], max_new_tokens: int,
                 temperature: float, top_p: float = 1.0, seed: int = 0) -> list[GenOutput]:
        raise NotImplementedError

    def score_bits(self, model_dir: Path, texts: list[str]) -> list[float]:
        """Total bits (-log2 p) of each text, conditioned only on a start token."""
        raise NotImplementedError

    def count_tokens(self, texts: list[str]) -> int:
        raise NotImplementedError

    def model_exists(self, model_dir: Path) -> bool:
        return (Path(model_dir) / "DONE").exists()

    def mark_done(self, model_dir: Path) -> None:
        Path(model_dir).mkdir(parents=True, exist_ok=True)
        (Path(model_dir) / "DONE").write_text("ok")

    def delete(self, model_dir: Path) -> None:
        """Free disk space; keeps the DONE marker and info so the run stays resumable."""
        p = Path(model_dir)
        if not p.exists():
            return
        for child in p.iterdir():
            if child.name in ("DONE", "train_info.json"):
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
        (p / "DELETED").write_text("weights removed to save disk")

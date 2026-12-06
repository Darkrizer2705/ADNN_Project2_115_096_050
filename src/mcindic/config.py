"""YAML configs with single inheritance (`inherit: base.yaml`) and CLI overrides."""
from __future__ import annotations

from pathlib import Path

import yaml


def load_config(path: str | Path, overrides: list[str] | None = None) -> dict:
    path = Path(path)
    cfg = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    parent = cfg.pop("inherit", None)
    if parent:
        base = load_config(path.parent / parent)
        base.update(cfg)
        cfg = base
    for o in overrides or []:
        k, v = o.split("=", 1)
        cfg[k.strip()] = yaml.safe_load(v)
    return cfg

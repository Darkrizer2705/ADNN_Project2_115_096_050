from .base import Backend, GenOutput

__all__ = ["Backend", "GenOutput", "make_backend"]


def make_backend(cfg: dict) -> Backend:
    from .torch_lm import make_backend as _mk
    return _mk(cfg)

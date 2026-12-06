"""Print what this machine can run and which settings to use.

  python scripts/check_env.py
"""
import importlib
import shutil


def ok(msg):
    print(f"  [ok]   {msg}")


def warn(msg):
    print(f"  [!!]   {msg}")


def main():
    print("GPU")
    try:
        import torch
        if torch.cuda.is_available():
            p = torch.cuda.get_device_properties(0)
            vram = p.total_memory / 1e9
            ok(f"{p.name}  VRAM {vram:.1f} GB  compute capability {p.major}.{p.minor}  "
               f"bf16={'yes' if torch.cuda.is_bf16_supported() else 'no'}")
            free, total = torch.cuda.mem_get_info()
            ok(f"free right now: {free / 1e9:.1f} of {total / 1e9:.1f} GB")
            vram = min(vram, free / 1e9 + 0.5)  # plan for what is actually available
            if (p.major, p.minor) < (7, 0):
                warn("vLLM needs compute capability >= 7.0: set use_vllm: false (HF generate, slower)")
            if not torch.cuda.is_bf16_supported():
                warn("no bf16 on this GPU: tell Claude the GPU model before Setting A runs (fp16 needs loss scaling)")
            if vram < 9:
                warn("< 9 GB usable: Setting A only with  --set weights_bf16=true  (Setting B is fine)")
            elif vram < 15:
                ok("Setting A: use configs/base_12gb.yaml")
            else:
                ok("enough VRAM for Setting A defaults (configs/base.yaml)")
        else:
            warn("no CUDA GPU visible to PyTorch (only toy / CPU tests will run)")
    except ImportError:
        warn("PyTorch not installed")

    print("Packages")
    for mod in ("transformers", "vllm", "datasets", "sentencepiece", "fasttext", "statsmodels"):
        try:
            m = importlib.import_module(mod)
            ok(f"{mod} {getattr(m, '__version__', '')}")
        except Exception as e:  # noqa: BLE001
            (warn if mod in ("vllm", "fasttext") else warn)(f"{mod} not importable ({type(e).__name__})")

    print("Hugging Face")
    try:
        from huggingface_hub import HfApi
        who = HfApi().whoami()
        ok(f"logged in as {who.get('name')}")
        try:
            from huggingface_hub import hf_hub_download
            hf_hub_download("openlanguagedata/flores_plus", "dev/eng_Latn.jsonl", repo_type="dataset")
            ok("FLORES+ access granted")
        except Exception as e:  # noqa: BLE001
            warn(f"FLORES+ not accessible ({type(e).__name__}): accept the terms at "
                 "https://huggingface.co/datasets/openlanguagedata/flores_plus")
    except Exception:  # noqa: BLE001
        warn("not logged in: run  hf auth login   (or huggingface-cli login)")

    print("Disk")
    free = shutil.disk_usage(".").free / 1e9
    (ok if free > 60 else warn)(f"{free:.0f} GB free here (Setting A needs roughly 50+ GB over all runs)")


if __name__ == "__main__":
    main()

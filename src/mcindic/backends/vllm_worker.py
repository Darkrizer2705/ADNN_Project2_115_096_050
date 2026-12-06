"""Child process for vLLM generation (called by torch_lm.vllm_generate).

The engine seed (not a per-request seed) is used, so repeated prompts still get
different continuations.
"""
import argparse
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-tokens", type=int, required=True)
    ap.add_argument("--temperature", type=float, required=True)
    ap.add_argument("--top-p", type=float, default=1.0)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--gpu-mem", type=float, default=0.6)
    ap.add_argument("--max-model-len", type=int, default=1024)
    a = ap.parse_args()

    from vllm import LLM, SamplingParams

    prompts = json.load(open(a.inp, encoding="utf-8"))["prompts"]
    import torch
    dtype = "bfloat16" if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else "float16"
    llm = LLM(model=a.model, seed=a.seed, gpu_memory_utilization=a.gpu_mem,
              max_model_len=a.max_model_len, dtype=dtype)
    # brief: temperature 1.0 with top-p 0.95, no top-k
    sp = SamplingParams(temperature=a.temperature, top_p=a.top_p, max_tokens=a.max_tokens)
    outs = llm.generate(prompts, sp)
    res = [{"text": o.outputs[0].text, "finish_reason": o.outputs[0].finish_reason,
            "n_tokens": len(o.outputs[0].token_ids)} for o in outs]
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()

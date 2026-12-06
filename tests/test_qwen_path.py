"""Exercise the Setting A (Qwen) code path offline with a tiny random Qwen2 model.

Uses the same QwenBackend class as the real runs: from_pretrained, fine-tuning loop,
save_pretrained + tokenizer, scoring, and the vLLM -> Hugging Face fallback.
"""
import pytest

torch = pytest.importorskip("torch")
transformers = pytest.importorskip("transformers")


def _tiny_qwen(dirpath, corpus):
    from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers
    from transformers import PreTrainedTokenizerFast, Qwen2Config, Qwen2ForCausalLM

    tk = Tokenizer(models.BPE())
    tk.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tk.decoder = decoders.ByteLevel()
    tk.train_from_iterator(corpus, trainers.BpeTrainer(vocab_size=400, special_tokens=["<|endoftext|>"],
                                                       initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
    tok = PreTrainedTokenizerFast(tokenizer_object=tk, eos_token="<|endoftext|>")
    tok.save_pretrained(dirpath)
    conf = Qwen2Config(vocab_size=len(tok), hidden_size=64, intermediate_size=128, num_hidden_layers=2,
                       num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=256,
                       eos_token_id=tok.eos_token_id, bos_token_id=tok.eos_token_id)
    Qwen2ForCausalLM(conf).save_pretrained(dirpath)


def test_qwen_backend_offline(tmp_path):
    from mcindic.backends.torch_lm import QwenBackend

    corpus = ["యిది ఒక చిన్న వాక్యం మరియు ఇంకా కొన్ని పదాలు ఉన్నాయి"] * 40 + ["this is a small sentence"] * 40
    base = tmp_path / "tiny_qwen"
    _tiny_qwen(base, corpus)
    be = QwenBackend({"base_model": str(base), "block_size": 64, "batch_size": 4, "epochs": 1,
                      "lr": 1e-3, "use_vllm": True, "gen_batch_size": 8, "log_every": 1000})
    info = be.train(corpus, tmp_path / "m", seed=0)
    assert info["steps"] >= 1 and (tmp_path / "m" / "config.json").exists()
    bits = be.score_bits(tmp_path / "m", corpus[:3])
    assert len(bits) == 3 and all(b > 0 for b in bits)
    outs = be.generate(tmp_path / "m", ["యిది ఒక", "this is"], max_new_tokens=8, temperature=1.0, seed=0)
    assert len(outs) == 2 and all(o.n_tokens <= 8 for o in outs)
    assert be.count_tokens(["this is"]) > 0

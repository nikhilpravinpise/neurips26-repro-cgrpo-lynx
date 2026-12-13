"""Build a tiny random-weight Qwen2 snapshot (real Qwen2.5 tokenizer) and a GSM8K cache in a temp 'Volume'.

Network is used read-only (tokenizer files, GSM8K); the model weights are random and local.
"""
from pathlib import Path


def make_tiny_volume(root: Path) -> Path:
    import torch
    from datasets import load_dataset
    from huggingface_hub import hf_hub_download
    from transformers import AutoModelForCausalLM, AutoTokenizer, Qwen2Config

    import cgrpo_protocol as P

    snap = root / "models" / "models--Qwen--Qwen2.5-7B-Instruct" / "snapshots" / P.MODEL_SNAPSHOT_SHA
    snap.mkdir(parents=True, exist_ok=True)
    for fn in ("tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt"):
        hf_hub_download("Qwen/Qwen2.5-0.5B-Instruct", fn, local_dir=str(snap))
    tok = AutoTokenizer.from_pretrained(str(snap))
    cfg = Qwen2Config(
        vocab_size=151936, hidden_size=64, intermediate_size=128, num_hidden_layers=2,
        num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=1024,
        tie_word_embeddings=True, eos_token_id=tok.eos_token_id, bos_token_id=None,
        pad_token_id=tok.pad_token_id,
    )
    torch.manual_seed(0)
    model = AutoModelForCausalLM.from_config(cfg)
    model.generation_config.eos_token_id = tok.eos_token_id
    model.generation_config.pad_token_id = tok.pad_token_id
    model.save_pretrained(str(snap))
    ds_root = root / "datasets"
    ds_root.mkdir(parents=True, exist_ok=True)
    load_dataset(P.DATASET_NAME, P.DATASET_CONFIG, revision=P.DATASET_REVISION, cache_dir=str(ds_root))
    return snap

"""Frozen foundation-model embeddings (M3), cached per unique sequence.

Rule from docs/13: embed every unique sequence ONCE, cache to disk, then iterate on CPU.
RNA side: multimolecule (RNA-FM, RNA-ERNIE...). Protein side: ESM-2 via transformers.
Both are mean-pooled over tokens; switch to per-token output only for a cross-attention head.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

CACHE = Path("data/cache/emb")


def _key(seqs: list[str], model: str) -> Path:
    h = hashlib.sha256(("|".join(sorted(seqs)) + model).encode()).hexdigest()[:12]
    return CACHE / f"{model.replace('/', '_')}_{h}.npz"


def table(seqs: list[str], model: str, kind: str, batch: int = 16, device: str | None = None) -> pd.DataFrame:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = _key(seqs, model)
    if path.exists():
        z = np.load(path, allow_pickle=True)
        return pd.DataFrame(z["X"], index=list(z["seqs"]),
                            columns=[f"{kind}_emb_{i}" for i in range(z["X"].shape[1])])

    import torch

    from .paths import resolve

    src = resolve(model)
    if src != model:
        print(f"    loading {model} from local snapshot {src}")
    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    if kind == "rna":
        from multimolecule import RnaTokenizer, AutoModelForSequencePrediction  # noqa: F401
        from transformers import AutoModel

        tok = RnaTokenizer.from_pretrained(src)
        mod = AutoModel.from_pretrained(src, trust_remote_code=True).to(dev).eval()
    else:
        from transformers import AutoModel, AutoTokenizer

        tok = AutoTokenizer.from_pretrained(src)
        mod = AutoModel.from_pretrained(src).to(dev).eval()

    out = []
    with torch.no_grad():
        for i in range(0, len(seqs), batch):
            chunk = seqs[i : i + batch]
            enc = tok(chunk, return_tensors="pt", padding=True, truncation=True, max_length=1024)
            enc = {k: v.to(dev) for k, v in enc.items()}
            h = mod(**enc).last_hidden_state
            mask = enc.get("attention_mask")
            if mask is None:
                pooled = h.mean(1)
            else:
                m = mask.unsqueeze(-1).to(h.dtype)
                pooled = (h * m).sum(1) / m.sum(1).clamp(min=1)
            out.append(pooled.float().cpu().numpy())
            print(f"    embedded {min(i + batch, len(seqs))}/{len(seqs)}", end="\r", flush=True)
    X = np.concatenate(out, axis=0).astype(np.float32)
    np.savez_compressed(path, X=X, seqs=np.array(seqs, dtype=object))
    print(f"\n    cached {X.shape} -> {path}")
    return pd.DataFrame(X, index=seqs, columns=[f"{kind}_emb_{i}" for i in range(X.shape[1])])

"""Offline-first model resolution.

scripts/predownload.py snapshots weights into data/models/<org>__<name>/ (an explicit directory,
not the HF cache) so you can see and copy them. transformers, however, resolves a bare repo id
against the HF cache. Those two disagree, which at a venue with no usable wifi looks like
"the weights are missing". resolve() bridges them: pass it a repo id, get a local path when the
snapshot exists, otherwise the id itself (which then needs network).
"""
from __future__ import annotations

import os
from pathlib import Path

MODELS = Path(os.environ.get("ARNY_MODELS", "data/models"))


def resolve(repo_id: str, require_local: bool = False) -> str:
    local = MODELS / repo_id.replace("/", "__")
    has_weights = local.exists() and (
        any(local.rglob("*.safetensors")) or any(local.rglob("*.bin")) or any(local.rglob("*.pt"))
    )
    if has_weights:
        return str(local)
    if require_local:
        raise FileNotFoundError(
            f"{repo_id} is not snapshotted under {MODELS}/. "
            f"Run: python scripts/predownload.py --tier 2"
        )
    return repo_id


def is_local(repo_id: str) -> bool:
    return resolve(repo_id) != repo_id

#!/usr/bin/env python
"""
Pre-download everything InterfaceHack might need, at home, on fast internet.

    python scripts/predownload.py --tier 1          # ~1 GB   models + RPI-Zero benchmark
    python scripts/predownload.py --tier 2          # ~3 GB   + more RNA LMs, CoPRA affinity/mutation data
    python scripts/predownload.py --tier 3          # ~30 GB+ + co-folding weights (do overnight)
    python scripts/predownload.py --tier 1 --dry-run

Verified download status for each item is in docs/04-resources.md. Notable: ProRB is NOT here,
because its public release contains no model weights.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

DATA = Path("data")
MODELS = DATA / "models"
RAW = DATA / "raw"

# (tier, kind, name, target, extra)
HF_MODELS = [
    (1, "multimolecule/rnafm", "RNA-FM, 99.5M - primary RNA language model"),
    (1, "multimolecule/rnaernie", "RNA-ERNIE, 86.7M - second RNA LM, for ensembling"),
    (2, "multimolecule/mrnafm", "mRNA-FM, 0.2B"),
    (2, "multimolecule/rnafm-ss", "RNA-FM secondary-structure variant, 0.1B"),
    (2, "multimolecule/rnabert", "RNA-BERT, 515k - tiny, fast sanity baseline"),
    (2, "multimolecule/bpfold", "BPfold, 48.4M - RNA secondary structure"),
    (3, "biohub/ESMFold2-Fast", "ESMFold2-Fast, 7B, ~28GB - single-sequence protein folding"),
]

URL_DOWNLOADS = [
    (
        1,
        "https://zenodo.org/records/23748141/files/rpi_zero_benchmark.tar.gz",
        RAW / "rpi_zero" / "rpi_zero_benchmark.tar.gz",
        "RPI-Zero benchmark, 96 MB - pre-built unseen-RNA/protein/pair splits (CC-BY-4.0)",
    ),
    (
        1,
        "https://zenodo.org/records/23748141/files/README.md",
        RAW / "rpi_zero" / "README.md",
        "RPI-Zero README - read this for the split definitions",
    ),
    (
        2,
        "https://huggingface.co/datasets/Jesse7/CoPRA_data/resolve/main/mCSM_RNA.zip",
        RAW / "copra" / "mCSM_RNA.zip",
        "mCSM_RNA, 19 MB - RNA mutation -> binding change; closest public analogue to our task (MIT)",
    ),
    (
        2,
        "https://huggingface.co/datasets/Jesse7/CoPRA_data/resolve/main/PRA310.zip",
        RAW / "copra" / "PRA310.zip",
        "PRA310, 91 MB - protein-RNA affinity set (MIT). Note: the brief said PRA201; it is PRA310.",
    ),
    (
        3,
        "https://huggingface.co/datasets/Jesse7/CoPRA_data/resolve/main/PRI30k.zip",
        RAW / "copra" / "PRI30k.zip",
        "PRI30k, 2.56 GB - large interaction set. Only if the task turns out to be Shape B.",
    ),
]

GIT_REPOS = [
    (1, "https://github.com/ciceklab/RPI-Zero", "RPI-Zero benchmark build + eval code"),
    (2, "https://github.com/BEAM-Labs/FoldBench", "FoldBench - 70 protein-RNA interfaces + eval (MIT)"),
    (2, "https://github.com/ymaa19/ProRB", "ProRB - CODE ONLY, no weights; for the architecture idea"),
]


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}"
        n /= 1024.0
    return f"{n:.1f} GB"


def download(url: str, dest: Path, dry: bool) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        print(f"    already present ({human(dest.stat().st_size)})")
        return
    if dry:
        print("    [dry-run] would download")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    print(f"    -> {dest}")

    def hook(block: int, size: int, total: int) -> None:
        if total > 0:
            pct = min(100, 100 * block * size / total)
            print(f"\r    {pct:5.1f}%  of {human(total)}", end="", flush=True)

    try:
        urllib.request.urlretrieve(url, tmp, reporthook=hook)  # noqa: S310 - fixed https URLs above
        print()
        tmp.replace(dest)
    except Exception as exc:  # noqa: BLE001
        tmp.unlink(missing_ok=True)
        print(f"\n    ! failed: {exc}")


def hf_snapshot(repo: str, dry: bool) -> None:
    target = MODELS / repo.replace("/", "__")
    if target.exists() and (any(target.rglob("*.safetensors")) or any(target.rglob("*.bin"))):
        print(f"    already present at {target}")
        return
    if dry:
        print("    [dry-run] would snapshot_download")
        return
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        print("    ! pip install huggingface_hub")
        return
    try:
        p = snapshot_download(repo_id=repo, local_dir=str(target))
        print(f"    -> {p}")
    except Exception as exc:  # noqa: BLE001
        print(f"    ! failed: {exc}")


def clone(url: str, dry: bool) -> None:
    name = url.rstrip("/").split("/")[-1]
    dest = Path("vendor") / name
    if dest.exists():
        print(f"    already cloned at {dest}")
        return
    if dry:
        print("    [dry-run] would git clone")
        return
    if shutil.which("git") is None:
        print("    ! git not on PATH")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["git", "clone", "--depth", "1", url, str(dest)], capture_output=True, text=True)
    print(f"    -> {dest}" if r.returncode == 0 else f"    ! {r.stderr.strip()[:200]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tier", type=int, choices=[1, 2, 3], default=1,
                    help="1=must have, 2=recommended, 3=structure work (large)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-models", action="store_true")
    ap.add_argument("--skip-data", action="store_true")
    ap.add_argument("--skip-repos", action="store_true")
    args = ap.parse_args()

    for d in (MODELS, RAW, DATA / "cache"):
        d.mkdir(parents=True, exist_ok=True)

    if not args.skip_models:
        print(f"\n=== Hugging Face models (tier <= {args.tier}) ===")
        for tier, repo, note in HF_MODELS:
            if tier <= args.tier:
                print(f"\n  [{tier}] {repo}\n      {note}")
                hf_snapshot(repo, args.dry_run)

    if not args.skip_data:
        print(f"\n=== Datasets (tier <= {args.tier}) ===")
        for tier, url, dest, note in URL_DOWNLOADS:
            if tier <= args.tier:
                print(f"\n  [{tier}] {dest.name}\n      {note}")
                download(url, dest, args.dry_run)

    if not args.skip_repos:
        print(f"\n=== Repositories (tier <= {args.tier}) ===")
        for tier, url, note in GIT_REPOS:
            if tier <= args.tier:
                print(f"\n  [{tier}] {url}\n      {note}")
                clone(url, args.dry_run)

    print("\nDone. Next: python scripts/smoke_test.py")
    if args.tier < 3:
        print("Tier 3 (Boltz / ESMFold2 weights, ~30 GB) is separate -- run it overnight if you")
        print("intend to do any structure work. 'pip install boltz' then one predict triggers its")
        print("own weight download.")


if __name__ == "__main__":
    sys.exit(main())

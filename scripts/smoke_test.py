#!/usr/bin/env python
"""
Pre-event smoke test. Run this at home. Every line must say OK before Dec 1.

    python scripts/smoke_test.py
    python scripts/smoke_test.py --heavy      # also times an RNA-FM embedding pass

Anything that fails here will fail at the venue, on hackathon time, over shared wifi.
"""
from __future__ import annotations

import argparse
import importlib
import platform
import sys
import time

OK, FAIL, WARN = "  OK  ", " FAIL ", " WARN "
results: list[tuple[str, str, str]] = []


def check(label: str, fn, required: bool = True) -> object | None:
    try:
        value, note = fn()
        results.append((OK, label, note))
        return value
    except Exception as exc:  # noqa: BLE001 - we want every failure mode reported, not raised
        results.append((FAIL if required else WARN, label, f"{type(exc).__name__}: {exc}"))
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--heavy", action="store_true", help="time an actual RNA-FM embedding pass")
    args = ap.parse_args()

    print(f"python {platform.python_version()} on {platform.platform()}\n")

    def _torch():
        torch = importlib.import_module("torch")
        if not torch.cuda.is_available():
            return torch, f"torch {torch.__version__}, CPU only (fine for M0/M2; GPU needed for M3+)"
        name = torch.cuda.get_device_name(0)
        total = torch.cuda.get_device_properties(0).total_memory / 1e9
        cc = torch.cuda.get_device_capability(0)
        archs = torch.cuda.get_arch_list()
        # is_available() is NOT enough: a wheel built without this GPU's arch still reports True
        # and then fails every kernel with cudaErrorNoKernelImageForDevice. Verified on a GTX 1080
        # (sm_61) with torch 2.14.1+cu130 on 2026-11-29. So run a real kernel.
        a = torch.randn(1024, 1024, device="cuda")
        _ = (a @ a).sum().item()
        torch.cuda.synchronize()
        return torch, (f"torch {torch.__version__}, real matmul OK on {name} "
                       f"({total:.1f} GB, sm_{cc[0]}{cc[1]}); wheel archs: {','.join(archs)}")

    check("torch + CUDA (real kernel)", _torch)

    def _vienna():
        RNA = importlib.import_module("RNA")
        seq = "GGGCGCAUGGCUAUUAGCAUGGCCCAUGGCUAAUGCGCAUGCUAGCGGCAUGCUAUAGCGCAUGGCCUAUAGCGCAU"
        ss, mfe = RNA.fold(seq)
        fc = RNA.fold_compound(seq)
        fc.pf()
        return RNA, f"ViennaRNA {RNA.__version__}, MFE={mfe:.2f} kcal/mol, bpp OK"

    check("ViennaRNA", _vienna)

    def _sklearn():
        sk = importlib.import_module("sklearn")
        return sk, f"scikit-learn {sk.__version__}"

    check("scikit-learn", _sklearn)

    def _catboost():
        cb = importlib.import_module("catboost")
        return cb, f"catboost {cb.__version__}"

    check("catboost", _catboost)

    def _numpy():
        np = importlib.import_module("numpy")
        return np, f"numpy {np.__version__}"

    check("numpy", _numpy)

    def _pandas():
        pd = importlib.import_module("pandas")
        return pd, f"pandas {pd.__version__}"

    check("pandas", _pandas)

    def _multimolecule():
        mm = importlib.import_module("multimolecule")
        return mm, f"multimolecule {getattr(mm, '__version__', '?')} importable"

    check("multimolecule", _multimolecule)

    def _rnafm_cached():
        import sys as _sys  # noqa: PLC0415
        from pathlib import Path as _Path  # noqa: PLC0415

        _sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "src"))
        from arny.paths import resolve  # noqa: PLC0415

        from transformers import AutoModel  # noqa: PLC0415

        # predownload.py snapshots into data/models/<org>__<name>/, not the HF cache, so resolve
        # the repo id to that local path. local_files_only proves no network is touched: if this
        # fails you have not pre-downloaded, and you will discover it on venue wifi instead.
        import multimolecule  # noqa: F401, PLC0415  (registers the model classes)

        src = resolve("multimolecule/rnafm", require_local=True)
        m = AutoModel.from_pretrained(src, local_files_only=True)
        n = sum(p.numel() for p in m.parameters())
        return m, f"RNA-FM loaded offline from {src}, {n / 1e6:.1f}M params"

    model = check("RNA-FM weights on disk", _rnafm_cached)

    def _boltz():
        import subprocess  # noqa: PLC0415

        out = subprocess.run(["boltz", "--help"], capture_output=True, text=True, timeout=120)
        if out.returncode != 0:
            raise RuntimeError(out.stderr.strip()[:200] or "non-zero exit")
        return None, "boltz CLI present (weights download on first predict)"

    check("Boltz (optional)", _boltz, required=False)

    def _anthropic():
        import os  # noqa: PLC0415

        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY not set in the environment")
        anthropic = importlib.import_module("anthropic")
        return anthropic, f"anthropic sdk {anthropic.__version__}, API key present"

    check("Claude API (optional)", _anthropic, required=False)

    if args.heavy and model is not None:
        def _embed():
            import torch  # noqa: PLC0415
            from multimolecule import RnaTokenizer  # noqa: PLC0415

            tok = RnaTokenizer.from_pretrained("multimolecule/rnafm", local_files_only=True)
            dev = "cuda" if torch.cuda.is_available() else "cpu"
            m = model.to(dev).eval()
            import random  # noqa: PLC0415

            rng = random.Random(0)
            seqs = ["".join(rng.choice("ACGU") for _ in range(80)) for _ in range(256)]
            t0 = time.perf_counter()
            with torch.no_grad():
                for i in range(0, len(seqs), 32):
                    batch = tok(seqs[i : i + 32], return_tensors="pt", padding=True).to(dev)
                    m(**batch)
            dt = time.perf_counter() - t0
            return None, f"256 x 80-nt on {dev} in {dt:.1f}s -> {1000 * dt / 256:.1f} ms/seq"

        check("RNA-FM embedding throughput", _embed, required=False)

    print("status  check                          detail")
    print("-" * 92)
    for status, label, note in results:
        print(f"[{status}] {label:<30} {note}")

    failed = [r for r in results if r[0] == FAIL]
    print()
    if failed:
        print(f"{len(failed)} required check(s) failed. Fix before Dec 1:")
        for _, label, note in failed:
            print(f"  - {label}: {note}")
        sys.exit(1)
    print("All required checks passed.")


if __name__ == "__main__":
    main()

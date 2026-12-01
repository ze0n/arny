#!/usr/bin/env python
"""Regenerate hypotheses/README.md from each hypothesis's frontmatter.

    python scripts/hyp_index.py            # rewrite the index
    python scripts/hyp_index.py --check    # non-zero exit if stale (for CI / pre-commit)

The status lives in ONE place: the `status:` field of each hypothesis.md. This script only
reads it. Never hand-edit the table below the marker -- your edit will be overwritten, and
worse, it will disagree with what `arny.run` actually enforces.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "hypotheses"
MARK = "<!-- generated: scripts/hyp_index.py -- do not edit below -->"
ORDER = {"tested": 0, "validated": 1, "proposed": 2, "rejected": 3}
BADGE = {"tested": "tested", "validated": "**validated**", "proposed": "proposed", "rejected": "~~rejected~~"}


def read_meta(p: Path) -> dict:
    import yaml

    m = re.match(r"^---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def build() -> str:
    rows = []
    for d in sorted(ROOT.glob("H*-*")):
        f = d / "hypothesis.md"
        if not f.exists():
            continue
        meta = read_meta(f)
        patch = meta.get("patch") or {}
        pstr = ", ".join(f"`{k}={v}`" for k, v in patch.items()) or "_(none — baseline)_"
        rows.append((
            ORDER.get(str(meta.get("status")), 9), str(meta.get("id")),
            f"| [{meta.get('id')}]({d.name}/hypothesis.md) | {meta.get('title')} | "
            f"{BADGE.get(str(meta.get('status')), meta.get('status'))} | {meta.get('tier')} | "
            f"{meta.get('cost')} | {pstr} |"
        ))
    rows.sort()
    counts: dict[str, int] = {}
    for d in sorted(ROOT.glob("H*-*")):
        if (d / "hypothesis.md").exists():
            s = str(read_meta(d / "hypothesis.md").get("status"))
            counts[s] = counts.get(s, 0) + 1
    tally = " · ".join(f"**{counts[k]}** {k}" for k in ("tested", "validated", "proposed", "rejected") if k in counts)
    head = (Path(__file__).resolve().parents[1] / "hypotheses" / "_header.md")
    header = head.read_text(encoding="utf-8") if head.exists() else "# Hypotheses\n"
    return (header.rstrip() + "\n\n" + MARK + "\n\n" + f"{len(rows)} hypotheses: {tally}\n\n"
            + "| id | hypothesis | status | tier | cost | config patch |\n"
            + "|---|---|---|---|---|---|\n" + "\n".join(r[2] for r in rows) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    out = ROOT / "README.md"
    new = build()
    if args.check:
        if not out.exists() or out.read_text(encoding="utf-8") != new:
            print("hypotheses/README.md is stale -- run: python scripts/hyp_index.py", file=sys.stderr)
            sys.exit(1)
        print("index up to date")
        return
    out.write_text(new, encoding="utf-8")
    print(f"wrote {out} ({new.count(chr(10))} lines)")


if __name__ == "__main__":
    main()

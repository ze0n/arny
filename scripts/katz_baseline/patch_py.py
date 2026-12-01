#!/usr/bin/env python3
"""Minimal environment patches to SynRBPbind python scripts.

1. DisSeqs_class.py: the structure-parsing step is invoked as MATLAB.
   This box has no MATLAB licence, so call Octave on the same Struct.m.
   Octave's `run` builtin is not available the way MATLAB's is, so the
   script is passed directly as the interpreter's argument.
       matlab -nodisplay -nodesktop -r "run Struct.m;quit"
    -> octave --no-gui --no-window-system -q Struct.m

2. whole_library.py: make the sample size settable without editing code.
   The shipped value is 1000; DisSeqs' own default (i.e. what the authors'
   production run used) is 2_000_000. Default here stays 1000, so with no
   env var set the behaviour is byte-identical to the shipped script.
"""
import sys

MATLAB_CALL = """os.system(' matlab -nodisplay -nodesktop -r "run Struct.m;quit"')"""
OCTAVE_CALL = """os.system('octave --no-gui --no-window-system -q Struct.m')"""

SHIPPED_DIS = "dis = DisSeqs(Distances=Distances,SeqsInBatch=50_000,SampleSize=1000)"
PARAM_DIS = (
    "dis = DisSeqs(Distances=Distances,SeqsInBatch=50_000,"
    "SampleSize=int(os.environ.get('SYNRBP_SAMPLE_SIZE', 1000)))"
)


def patch(path, old, new, label):
    src = open(path, encoding="utf-8", errors="surrogateescape", newline="").read()
    n = src.count(old)
    if n != 1:
        sys.exit(f"FAIL {path}: expected 1 {label} site, found {n}")
    open(path, "w", encoding="utf-8", errors="surrogateescape", newline="").write(
        src.replace(old, new)
    )
    print(f"patched {path}: {label}")


root = sys.argv[1].rstrip("/")
patch(f"{root}/DisSeqs_class.py", MATLAB_CALL, OCTAVE_CALL, "matlab->octave")
patch(f"{root}/whole_library.py", SHIPPED_DIS, PARAM_DIS, "SampleSize env override")

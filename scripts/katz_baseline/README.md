# Katz et al. — upstream code, run as published

This runs the authors' own code, unchanged except for four lines, as the honest baseline.
No hypotheses, no splits of ours, no reinterpretation. It answers one question: *what does
the published pipeline actually do when you run it?*

Upstream: <https://github.com/OrensteinLab/SynRBPbind>, pinned as the submodule
`external/SynRBPbind` (commit `e2d32bd`, files dated 2020-07-01).

## Layout

```
external/SynRBPbind/        pristine submodule — never run in, never written to
runs/katz_published_baseline/
  work/                     the copy that actually runs (gitignored)
  orig/                     untouched copies of the 3 patched files, for the diff
  logs/                     stdout of every step
```

The copy is not fastidiousness. **Training overwrites the shipped pre-trained
`*_model.h5` files in the script's CWD.** Running in the submodule would silently
destroy the published weights, and you would never know the baseline you measured
was your own retrain.

## Run it

On a Linux box (the upstream README says unix; `Struct.m` and `RNAfold` assume it):

```bash
bash scripts/katz_baseline/setup_env.sh     # micromamba env: py3.10, tf2.15, RNAfold, Octave
bash scripts/katz_baseline/setup_work.sh    # copy submodule -> work/, apply the 4-line patch
bash scripts/katz_baseline/run_all.sh       # steps 1,4,5,6 of the upstream README
```

`run_all.sh` takes step names if you want one at a time:
`files_creation`, `whole_library`, `wt_specific`, `binders`.

Upstream steps 2 and 3 (`*_model_selection.py`) are **optional by the authors' own
README** and are skipped: the hyper-parameters they search for are already hard-coded
in `DisSeqs_class.py` and `WT_specific.py`, and those hard-coded values are what the
paper reports. Running them would re-derive, and possibly contradict, the published
numbers — a separate question from "does the published thing reproduce".

### Sample size

`whole_library.py` ships with `SampleSize=1000`. That is a smoke test, not the paper's
run: `DisSeqs`' own default is `2_000_000`. Step 6
(`create_single_double_binders.py`) needs enough sampled sequences to populate all
four score quadrants (both-bind / only-A / only-B / neither) or it dies on `Q1[0]`.
Set it without editing code:

```bash
SYNRBP_SAMPLE_SIZE=2000000 bash scripts/katz_baseline/run_all.sh whole_library binders
```

With no env var set, behaviour is identical to the shipped script.

## The four changed lines

Everything else is byte-identical to upstream. `runs/katz_published_baseline/orig/`
holds the originals so you can re-derive this diff at any time.

### `Struct.m` — 3 lines, MATLAB → Octave dialect

There is no MATLAB licence on this box, so the structure parser runs under Octave.

1. **2 sites** (lines 92, 139): `regexp(..., ')[.]')` → `regexp(..., '\)[.]')`.
   MATLAB's regexp tolerates an unmatched `)` as a literal. Octave uses PCRE, which
   refuses it (`unmatched parentheses at position 0`). Escaping it makes the pattern
   mean exactly what MATLAB already meant — no behavioural change.
2. **1 site** (line 200): `save(...)` → `save('-v7', ...)`.
   MATLAB saves v7 `.mat` by default, which `scipy.io.loadmat` reads. Octave defaults
   to its own text format, which scipy cannot read. `DisSeqs_class.py` loads this file
   with `sio.loadmat`, so it has to be v7.

### `DisSeqs_class.py` — 1 line, the interpreter it shells out to

`matlab -nodisplay -nodesktop -r "run Struct.m;quit"` →
`octave --no-gui --no-window-system -q Struct.m`.
Same script, same inputs, same outputs on disk.

### `whole_library.py` — 1 line, non-behavioural

`SampleSize=1000` → `SampleSize=int(os.environ.get('SYNRBP_SAMPLE_SIZE', 1000))`.
Defaults to the shipped 1000, so unset = unchanged.

## Environment substitutions

The upstream README asks for RNAfold, MATLAB, and python3.6 + tensorflow 2.

| upstream | here | why |
|---|---|---|
| MATLAB | Octave 10.3 | no licence; `Struct.m` is the only MATLAB code |
| python 3.6 | python 3.10 | 3.6 is EOL, no tf 2.15 wheel |
| "tensorflow 2" | tf 2.15.1 / Keras 2.15 | **Keras 2 loads the authors' `.h5` directly.** tf ≥ 2.16 ships Keras 3, which does not read these reliably |
| (unpinned) numpy | numpy < 2 | tf 2.15 and the pickled intermediates are numpy 1.x |
| RNAfold (Vienna) | ViennaRNA 2.8.0 | upstream does not pin a version |

TensorFlow runs on **CPU** here. The GTX 1080 is present but CUDA libraries are not
wired into this env. These are tiny models (9–13k parameters) on ~17k examples; a
training run is about a minute per model. The GPU would not change the result.

## Things upstream gets wrong that you will trip over

Found by running it, not by reading it. None are patched — they are the baseline's
real behaviour.

- **The WT-specific models cannot be loaded, only retrained.** The repo ships
  `MS2_C_model.h5`; `WT_specific.py` loads `'{prot}_{cgc}.h5'` = `MS2_C.h5`. The names
  do not match, so `--train 0 --predict 1` fails. Its default is `--train 1`, which
  saves under the name it later reads — so the shipped WT-specific weights are
  effectively dead files.
- **`utiles.N_fold_CV` calls `np.std()` with no argument** and raises. Nothing in the
  non-optional path calls it; `N_fold_CV1` is the working copy.
- **Both `*_model_selection.py` hard-code `proteins = [proteins[0]]`** right after
  reading `RBPs.csv`, then override it from `sys.argv[1]`. Marked `#TODO for check the
  code`.
- **README flag names are wrong.** It documents `--mind` / `--maxd`; the actual flags
  are `--mindist` / `--maxdist`.
- **`Struct.m` is only correct for a fixed-length batch.** It takes `L` from the
  *first* sequence and applies it to all. That holds in the real pipeline — each
  `w{L}_d{d}.txt` file is one length, and batches never span files — but feed it mixed
  lengths and it errors or silently truncates.
- **Sequences carry their trailing newline through the whole prediction path.** The
  `seq` column in the predictions CSV ends in `\n`; step 6 strips it with `seq[:-1]`.
  RNAfold tolerates the resulting blank lines, so the structures still line up.

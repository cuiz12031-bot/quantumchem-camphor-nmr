# Analysis scripts

Keep reproducible Python or shell scripts here.

## Rules

- One script should perform one clearly named analysis.
- Read original data without modifying it.
- Write generated tables and figures to explicit output paths.
- Record required packages and the Python version in `requirements.txt` or a
  short header comment.
- Every figure in the report must be traceable to a script and an input table.

## Stage 1 verification

- `verify_stage1.py` checks the committed structures, original full ORCA
  outputs, metadata, frequency/NMR/convergence tables, handover, and unchanged
  Word task plan.
- `compare_stage1_reruns.py` checks the 2026-12-06 independent reruns against
  the original jobs: termination, empty stderr, keywords, parallel settings,
  energies, frequencies, shieldings, and final geometries.
- Run either script from the repository root. Both require the external Stage 1
  directories and the bundled Python packages documented in the audit report.

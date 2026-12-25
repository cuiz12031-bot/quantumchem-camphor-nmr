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

## Stage 2 verification

- `build_stage2_tables.py` re-parses the six Stage 2 production full outputs and
  their matched TMS jobs, checks the actual functional/basis/GIAO/CPCM keywords,
  fixed geometries, normal termination, empty stderr, and shielding counts, then
  rebuilds `functional.csv`, `solvent.csv`, method summaries, and evidence
  tables. It reads Stage 1 external outputs without modifying them.
- `verify_stage2.py` independently checks the experimental tables, all six
  production jobs, both keyword smoke jobs, 10 carbon and 16 hydrogen domains,
  TMS 4C/12H averages, sigma/delta values, assignment deviations, C8/C9
  ambiguity, evidence paths, recorded ORCA notices, and the PNG signature.
- `build_assignment_13C.py` maps BMRB source atom labels through the documented
  numbering check and writes `assignment_13C.csv`.
- `plot_assignment_13C.py` redraws `plot_13C.png` from `assignment_13C.csv`;
  it plots an identity line only and does not fit a regression.

Run from the repository root with the bundled Python packages:

```text
python 04_analysis/scripts/build_stage2_tables.py
python 04_analysis/scripts/build_assignment_13C.py
python 04_analysis/scripts/plot_assignment_13C.py
python 04_analysis/scripts/verify_stage2.py
```

## Stage 3 generation and verification

- `build_stage3_analysis.py` reads the preserved Stage 1/2 result tables and
  experiment tables, writes `assignment_1H.csv`,
  `assignment_13C_stage3.csv`, `mae.csv`, `linear_fit.csv`, and
  `final_shift_sensitivity.csv`.
- `plot_stage3.py` generates the four final `final_*.png` figures from those
  CSVs.
- `verify_stage3.py` independently reparses all twelve full external ORCA
  outputs for six matched camphor/TMS levels, rebuilds TMS means and every
  sigma/delta, recomputes assignments, 18 MAE rows, 18 fits, LOO values, and
  ten sensitivity rows. It also checks 259 stable protected hashes, the Chinese/
  Russian reports, and the seven-slide defense deck.

Run from the repository root:

```text
python 04_analysis/scripts/build_stage3_analysis.py
python 04_analysis/scripts/plot_stage3.py
python 04_analysis/scripts/verify_stage3.py
```

The final run returned `Checks: 5777`, `Failures: 0`, and
`STAGE 3 AUDIT PASS`. Packages are loaded from
`C:\Users\Cui Zhihao\QuantumChem\.pylibs`; the command and evidence hashes are
recorded in `04_analysis/stage3_validation_report.md`.

## Stage 4 local verification

- `build_stage4_protected_hashes.py` freezes every pre-Stage-4 tracked file
  except the six status/index metadata files allowed to change in place.
- `verify_stage4.py` independently reruns the Stage 2 and Stage 3 verifiers,
  checks the frozen baseline, new-file completeness/encoding, CSV-derived key
  numbers, Chinese/English/Russian report, PDF/PPTX page and boundary checks,
  speaker notes and timing, owner-decision records, version records, and
  pending-state wording. It also checks the trilingual provenance statement,
  report-first-page declarations, email-status wording, and public GitHub URL
  on every slide.

Run with the bundled Python and `PYTHONPATH=C:\Users\Cui Zhihao\QuantumChem\.pylibs`:

```text
python 04_analysis/scripts/verify_stage4.py
```

The manifest builder is a one-time baseline-freezing utility: rerunning it after
Stage 4 edits would replace the baseline and is not part of the final audit.
The Stage 4 verifier is non-interactive and must be run from the repository
root.

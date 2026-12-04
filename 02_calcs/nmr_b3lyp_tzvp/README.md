# B3LYP/def2-TZVP GIAO NMR

**Owner:** Cui Zhihao  
**Stage:** 1

## Completed Stage 1 run

The B3LYP/def2-TZVP GIAO calculation terminated normally on the validated
optimized geometry. See `summary.md` for the TMS reference, shift convention,
timing, and validation notes. The production table is
`04_analysis/nmr_b3lyp_tzvp.csv`.

## Expected files

- `camphor_nmr.inp` — production GIAO NMR input.
- `commands.md` — exact command and software version.
- `shieldings.csv` — atom, element, absolute shielding, and notes.
- `summary.md` — normal termination, timing, and known warnings.

The TMS reference for this basis is stored in `../tms_b3lyp/`.

## Acceptance

- The geometry is the validated B3LYP-D3/def2-SVP minimum.
- Both 1H and 13C shieldings are present for all atoms.
- The output contains `ORCA TERMINATED NORMALLY`.
- Atom indices match `01_structure/` and the numbering figure.

# B3LYP/def2-TZVP GIAO NMR

**Owner:** Cui Zhihao  
**Stage:** 1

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

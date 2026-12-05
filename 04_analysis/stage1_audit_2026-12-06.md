# Stage 1 independent audit / 阶段 1 独立核验

**Date:** 2026-12-06
**Owner:** Cui Zhihao
**Scope:** Tasks 1.1-1.6 only
**Result:** PASS; no production number changed

This audit rechecked every Stage 1 result against the committed inputs, the
local full ORCA outputs, the derived CSV files, and 15 fresh ORCA reruns.
Stage 2 was not started. Task ownership and the 30% / 50% / 20% shares were not
changed. No message or notification was sent to Liu Yixiang.

## Audit result

| Task | Check | Result |
|---|---|---|
| 1.1 | Rebuilt camphor and TMS from their committed scripts; checked formula, PubChem identity, CIP stereochemistry, and atom order | PASS |
| 1.2 | Reran optimization, frequency, and three-basis GIAO NMR on water | PASS |
| 1.3 | Reran camphor optimization and frequency; checked zero imaginary modes | PASS |
| 1.4 | Reran TMS optimization/frequency and the B3LYP/def2-TZVP GIAO NMR jobs | PASS |
| 1.5 | Reran all six TMS/camphor basis-convergence jobs; checked all 78 shifts | PASS |
| 1.6 | Checked handover paths, energies, version, warning wording, numbering, reuse data, and send status | PASS |

The static verifier made **1,003 checks with 0 failures**. The rerun comparator
made **225 checks with 0 failures**. Across the 15 reruns, the maximum absolute
differences from the original results were:

```text
final SCF energy     0.000e+00 Ha
vibrational frequency 0.000e+00 cm^-1
shielding tensor      0.000e+00 ppm
final geometry        0.000e+00 A
```

TMS means and camphor shifts computed from the unrounded rerun shieldings are
also identical. The committed CSV values are unchanged at their recorded
precision.

## Environment

| Item | Value |
|---|---|
| ORCA executable | `C:\ORCA_6.1.1\orca.exe` |
| ORCA version line | `Program Version 6.1.1  -  RELEASE   -` |
| Python | 3.12.16 (bundled Codex runtime) |
| ASE | 3.29.0 |
| RDKit | 2026.09.3 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| Host | Intel Core i9-14900HX, 24 physical cores / 32 logical processors, 16 GB RAM |
| Rerun settings | Same keywords, MPI process count, and `%maxcore` as each original job |

The 15 reruns took **575.698 s of ORCA wall time in total** (9.59 min). The
original 10 production jobs took 529.187 s (8.82 min), and the original five
water tests took 22.137 s (0.37 min). The short run time is expected for a
27-atom molecule with 8 MPI processes; it is not evidence of skipped work.

## 1.1 Structure and numbering

The committed structure generator was run into a separate audit directory.
All regenerated small files were byte-identical to the committed versions:

| File | SHA-256 |
|---|---|
| `01_structure/camphor.xyz` | `5B89DD7C52DFD5F92FE0B383EFE4EE4189B98126E789E5DE32DB8E27FC3DA438` |
| `01_structure/atom_mapping.csv` | `4EFBD257EEA192C454348CF5DB224894339D6EA50843373CF6645195C8570FC4` |
| `01_structure/camphor_numbered.png` | `A57ADA300C5CD432927F6B2F8B1C59068F31FCC8507D49F99C209C43CD8D0AFF` |
| `02_calcs/tms_b3lyp/tms.xyz` | `34F6A152E147BDFA3D11C4F56D43107682A0AA2CA2C931147FC1897325F7B9B0` |
| `02_calcs/tms_b3lyp/tms_atom_mapping.csv` | `72B78ED872880B7ACCD819BD1460D5C38CCD7C21A463B4FB28A0E1F1538AD4A9` |

The PubChem identities were rechecked through the PubChem PUG REST service:

| Molecule | CID | Formula | InChIKey |
|---|---:|---|---|
| Natural (1R,4R)-(+)-camphor | 159055 | C10H16O | `DSSYKIVIOFKYAU-XCBNKYQSSA-N` |
| TMS | 6396 | C4H12Si | `CZDYPVPMEAXLPK-UHFFFAOYSA-N` |

RDKit reads both the initial and optimized camphor geometries with C1 = R and
C4 = R. In every XYZ file, ORCA input, metadata file, and CSV, atom order is
`C1-C10, O11, H12-H27`.

## 1.2 ORCA workflow and smoke test

The five original water jobs were rerun in separate directories with the same
input keywords and parallel settings:

| Rerun | ORCA wall time / s | Result |
|---|---:|---|
| `audit_water_opt_b3lyp_d3_svp_v1` | 20.756 | Optimization converged; normal termination |
| `audit_water_freq_b3lyp_d3_svp_v1` | 9.969 | 9 modes; 0 imaginary; normal termination |
| `audit_water_nmr_b3lyp_def2svp_v1` | 2.427 | GIAO NMR; normal termination |
| `audit_water_nmr_b3lyp_def2tzvp_v1` | 3.099 | GIAO NMR; normal termination |
| `audit_water_nmr_b3lyp_pcsseg2_v1` | 3.381 | GIAO NMR; normal termination |

All three basis names were present in the actual outputs, and every rerun had a
return code of 0, `ORCA TERMINATED NORMALLY`, and an empty `.err` file.

## 1.3 Camphor optimization and frequencies

| Quantity | Result |
|---|---|
| Optimization energy | `-465.332244144257 Ha` |
| Frequency-task energy | `-465.332185239146 Ha` |
| Vibrational modes | 81 |
| Imaginary frequencies | 0 |
| Lowest real mode | 107.95 cm^-1 |
| Highest mode | 3137.60 cm^-1 |

The optimization converged and the optimized geometry retained the (1R,4R)
stereochemistry. The committed frequency CSV matches the parsed ORCA frequency
list exactly.

## 1.4 TMS and production GIAO NMR

| Quantity | Result |
|---|---|
| TMS optimization energy | `-448.842480261908 Ha` |
| TMS frequency-task energy | `-448.842721418248 Ha` |
| TMS modes / imaginary | 51 / 0 |
| TMS lowest real mode | 147.72 cm^-1 |
| Camphor B3LYP/def2-TZVP NMR energy | `-465.788391851935 Ha` |
| TMS B3LYP/def2-TZVP NMR energy | `-449.106742603159 Ha` |

The production table has 26 rows: 10 carbon and 16 hydrogen atoms. Every
shielding and every `delta = sigma(TMS) - sigma(sample)` value was reproduced.
The TMS reference remains:

| Basis | 13C mean / ppm | 1H mean / ppm |
|---|---:|---:|
| def2-SVP | 189.102250 | 31.370750 |
| **def2-TZVP** | **181.575750** | **31.595000** |
| pcSseg-2 | 178.783750 | 31.336917 |

## 1.5 Basis convergence

The 78-row convergence table and all six basis-convergence jobs were
reproduced. The adjacent-basis statistics remain:

| Pair | Nucleus | MAE / ppm | Max / ppm | Max atom |
|---|---|---:|---:|---|
| def2-SVP -> def2-TZVP | 13C | 3.3672 | 11.8525 | C2 |
| def2-SVP -> def2-TZVP | 1H | 0.0940 | 0.1983 | H12 |
| def2-TZVP -> pcSseg-2 | 13C | 1.7340 | 7.4430 | C2 |
| def2-TZVP -> pcSseg-2 | 1H | 0.0232 | 0.0329 | H17 |

The production result remains B3LYP/def2-TZVP. The audit does not support a
claim that 13C is fully basis-converged, because C2 still changes by 7.4430 ppm
between def2-TZVP and pcSseg-2.

## 1.6 Handover

The handover was checked for all required file paths, final energies, zero
imaginary frequencies, ORCA version, three TMS references, atom-numbering
convention, known issues, reuse data, and the explicit `NOT SENT` status of the
draft message to Liu Yixiang. The Word task plan v1.3 hash remains unchanged:

```text
DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696
```

One documentation overclaim was corrected. The optimization outputs do contain
ORCA's standard warning:

```text
WARNING: Geometry Optimization
Switching off AutoStart
```

This is not a convergence failure. The frequency and NMR jobs have no
substantive warnings; their `WARNINGS` block is empty, while ORCA also prints
the automatic `Assigning Def2/J (nothing to worry about!)` notice. No
calculation result changed because of this wording correction.

## Rerun jobs

All production reruns used the original keyword line, MPI count, and
`%maxcore`; every `.out` ended with `ORCA TERMINATED NORMALLY`, every `.err`
was empty, and every return code was 0.

| Rerun | ORCA wall time / s |
|---|---:|
| `audit_camphor_opt_b3lyp_d3_svp_v1` | 160.321 |
| `audit_camphor_freq_b3lyp_d3_svp_v1` | 144.366 |
| `audit_camphor_nmr_b3lyp_def2svp_v1` | 18.920 |
| `audit_camphor_nmr_b3lyp_def2tzvp_v1` | 43.775 |
| `audit_camphor_nmr_b3lyp_pcsseg2_v1` | 59.979 |
| `audit_tms_opt_b3lyp_d3_svp_v1` | 27.808 |
| `audit_tms_freq_b3lyp_d3_svp_v1` | 40.654 |
| `audit_tms_nmr_b3lyp_def2svp_v1` | 7.653 |
| `audit_tms_nmr_b3lyp_def2tzvp_v1` | 14.092 |
| `audit_tms_nmr_b3lyp_pcsseg2_v1` | 18.498 |

Raw audit `.out` SHA-256 values are not equal to the original `.out` hashes,
because each output embeds its own input name, working path, job name, and
timestamps. This does not indicate a result mismatch: the parsed energies,
frequencies, shieldings, and geometries are exactly equal.

## Reproducible checks

The committed verifier checks the original evidence and all derived tables:

```text
python 04_analysis/scripts/verify_stage1.py
```

Expected final lines:

```text
Checks: 1003
Failures: 0
AUDIT PASS
```

The rerun comparator checks the 15 independent reruns against the original
metadata and outputs:

```text
python 04_analysis/scripts/compare_stage1_reruns.py
```

Expected final lines:

```text
Compared jobs: 15
Checks: 225
Failures: 0
RERUN COMPARISON PASS
```

Both scripts require the bundled Python packages listed under Environment and
the external directories below.

## External audit evidence

Audit root:

```text
C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1_audit\
```

| Content | Path | Manifest SHA-256 |
|---|---|---|
| 10 production reruns | `...\stage1_audit\production\` | `DABEDCF3ABAD77BE6DCA5F27B09CC670F143428726376B76E425108EDA553F16` |
| 5 water reruns | `...\stage1_audit\test\` | `FCFE925179532EAF715102A03477CF2677A02B804D254168CA78FD42310B1B1E` |
| Regenerated structures | `...\stage1_audit\structure_rebuild\` | Small files; hashes listed above |

Each manifest SHA-256 identifies the corresponding `SHA256SUMS.txt`, which
contains the hashes of every raw audit `.out` file. The external directories
also retain inputs, commands, metadata, `.err`, selected outputs, and large
ORCA files. They are not committed to Git.

## Conclusion

Tasks 1.1-1.6 are verified. All original production results were reproduced
exactly, so no production calculation or table needs to be replaced. The only
repository correction is the warning wording in the handover and the NMR
summary. Stage 1 remains complete, the handover remains ready for Stage 2, and
Stage 2 has not started.

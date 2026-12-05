# Stage 1 handover / 阶段 1 交接

**Prepared by:** Cui Zhihao

**Date:** 2026-12-05

**Status:** Stage 1 complete and independently verified on 2026-12-06; ready
for Stage 2. Stage 2 has not started.

**Git history:** Tasks 1.1-1.5 are recorded by commits `7a1bffb`, `dbb5848`,
`0ca3e5b`, `894de83`, and `1aa7d86` on `main`. This handover is recorded by the
commit that first adds this file; verify it with
`git log --oneline -- 00_admin/stage1_handover.md`. No force push was used.
The 2026-12-06 audit evidence is recorded by the commit that adds
`04_analysis/stage1_audit_2026-12-06.md`.

**Scope:** This handover covers Stage 1 only. It does not start Stage 2, does not
change the Word task plan v1.3, and does not change the 30% / 50% / 20% shares.

## Completed

- [x] Camphor structure and atom numbering checked.
- [x] B3LYP-D3(BJ)/def2-SVP optimization terminated normally.
- [x] Frequency calculation has zero imaginary frequencies.
- [x] TMS reference calculated at the required level.
- [x] B3LYP/def2-TZVP GIAO NMR completed.
- [x] First basis-set convergence pass completed.
- [x] Stage 1 handover prepared.

## Files handed over

| Purpose | Path | Notes |
|---|---|---|
| Initial structure | `01_structure/camphor.xyz` | 27 atoms, neutral singlet |
| Optimized geometry | `01_structure/camphor_opt.xyz` | B3LYP-D3(BJ)/def2-SVP minimum |
| Numbering figure | `01_structure/camphor_numbered.png` | C1-C10, O11, H12-H27 |
| Atom mapping | `01_structure/atom_mapping.csv` | Fixed ORCA order and RDKit source indices |
| Structure notes | `01_structure/structure_notes.md` | Stereochemistry, numbering, geometry checks |
| Smoke test and timings | `02_calcs/test/timing.md` | ORCA version, commands, three-basis test |
| Optimization and frequency summary | `02_calcs/b3lyp_opt_freq/summary.md` | Energies, timing, frequency checks |
| Frequency table | `02_calcs/b3lyp_opt_freq/frequencies.csv` | 81 camphor modes |
| Optimization/frequency evidence | `02_calcs/b3lyp_opt_freq/jobs/` | Inputs, commands, metadata, selected outputs |
| TMS summary | `02_calcs/tms_b3lyp/summary.md` | Optimization, frequencies, three-basis references |
| TMS reference table | `02_calcs/tms_b3lyp/summary.csv` | 13C and 1H means for three bases |
| TMS geometry and frequencies | `02_calcs/tms_b3lyp/tms_opt.xyz`, `tms_frequencies.csv` | Fixed optimized reference geometry |
| TMS evidence | `02_calcs/tms_b3lyp/jobs/` | Inputs, commands, metadata, selected outputs |
| Production NMR summary | `02_calcs/nmr_b3lyp_tzvp/summary.md` | B3LYP/def2-TZVP GIAO NMR |
| Production shift table | `04_analysis/nmr_b3lyp_tzvp.csv` | 10 C and 16 H rows with sigma and delta |
| Production NMR evidence | `02_calcs/nmr_b3lyp_tzvp/jobs/` | def2-TZVP camphor job |
| Convergence summary | `02_calcs/basis_convergence/README.md` | Method interpretation, timings, statistics |
| Convergence table | `04_analysis/basis_convergence.csv` | 78 rows, 3 bases x 26 C/H atoms |
| Convergence evidence | `02_calcs/basis_convergence/jobs/` | New def2-SVP and pcSseg-2 jobs |
| Table builder | `04_analysis/scripts/build_nmr_tables.py` | Rebuilds tables from ORCA metadata |
| Convergence validator | `04_analysis/scripts/summarize_basis_convergence.py` | Checks row set and delta convention |
| Static Stage 1 verifier | `04_analysis/scripts/verify_stage1.py` | 1,003 checks of structures, outputs, tables, handover, and Word hash |
| Rerun comparator | `04_analysis/scripts/compare_stage1_reruns.py` | 225 exact comparisons against 15 fresh ORCA reruns |
| Independent audit report | `04_analysis/stage1_audit_2026-12-06.md` | Full verification scope, evidence, and results |
| External-data index | `02_calcs/EXTERNAL_DATA.md` | Full-output paths and SHA-256 values |
| Full ORCA outputs | `C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1\` | Not committed to Git |

Key file SHA-256 values:

| File | SHA-256 |
|---|---|
| `01_structure/camphor_opt.xyz` | `F8916455699C4B7DA9A2BAC23FBF0B006ABE172A20E2E270A32838D2E9A7BA05` |
| `04_analysis/nmr_b3lyp_tzvp.csv` | `9F757FDE3A8CDB426B3121D4E576B2EBB7C3BED9573384875C21040374C832C4` |
| `04_analysis/basis_convergence.csv` | `3AAF804B7CBB811BC73E4F1C13ECEE8F897760F7731D3D427E6487683143B8B2` |
| `02_calcs/tms_b3lyp/summary.csv` | `0FC1E92D6E878DBD7CC2CA4EE5389129969D243609C72103734EC86FFC77ABE7` |

## Checks and warnings

**Camphor final SCF energy from the optimization:**
`-465.332244144257 Ha`.

| Quantity | Result |
|---|---|
| Camphor optimization final SCF energy | -465.332244144257 Ha |
| Camphor frequency-task re-evaluation | -465.332185239146 Ha |
| Camphor B3LYP/def2-TZVP NMR single point | -465.788391851935 Ha |
| TMS optimization final SCF energy | -448.842480261908 Ha |
| TMS frequency-task re-evaluation | -448.842721418248 Ha |
| TMS B3LYP/def2-TZVP NMR single point | -449.106742603159 Ha |

The frequency tasks use ORCA's larger default frequency grid, so their
re-evaluated energies differ slightly from the optimization energies. The
optimization energies remain the reported optimized-structure energies.

- Camphor frequencies: 81 modes, **0 imaginary**, six near-zero
  translational/rotational modes, lowest real mode 107.95 cm^-1, highest mode
  3137.60 cm^-1.
- TMS frequencies: 51 modes, **0 imaginary**, six near-zero
  translational/rotational modes, lowest real mode 147.72 cm^-1, highest mode
  3109.03 cm^-1.
- All production jobs contain `ORCA TERMINATED NORMALLY`; all production
  `.err` files are empty.
- The NMR and frequency outputs have no substantive ORCA warnings. The two
  optimization outputs contain ORCA's standard
  `WARNING: Geometry Optimization / Switching off AutoStart` notice; this is
  not a convergence or termination failure. The NMR outputs also print ORCA's
  automatic `Assigning Def2/J (nothing to worry about!)` auxiliary-basis
  notice.
- The SCF converged in 8-10 cycles for the NMR jobs.
- The stereochemistry remains (1R,4R): RDKit CIP checks on both the initial and
  optimized 3D structures return C1=R and C4=R.

## Independent verification

All Stage 1 results were independently audited on 2026-12-06:

- The static verifier made 1,003 checks with 0 failures across the original
  structures, full outputs, metadata, frequency tables, NMR tables, convergence
  table, handover, and unchanged Word task plan.
- Fifteen ORCA jobs were rerun in a separate external directory: the five water
  smoke tests, both camphor optimization/frequency jobs, both TMS
  optimization/frequency jobs, and all six basis-convergence NMR jobs.
- The rerun comparator made 225 checks with 0 failures. Maximum differences
  were 0 for final SCF energies, frequencies, shielding tensors, and final
  geometries; the TMS means and all shifts are unchanged.
- The reruns took 575.698 s of ORCA wall time in total. This is consistent with
  the small system, 8 MPI production jobs, and the recorded per-job times.
- Raw rerun `.out` hashes differ from the originals because output embeds job
  names, paths, and timestamps. Parsed numerical results are exactly equal.

The audit procedure and evidence are documented in
`04_analysis/stage1_audit_2026-12-06.md`. The only correction was documentation
wording: the handover no longer says that every ORCA warning block is empty;
the two optimization outputs contain the standard `WARNING: Geometry
Optimization / Switching off AutoStart` notice. No result, method, table, or
reuse value changed.

## Software and environment

| Item | Value |
|---|---|
| ORCA executable | `C:\ORCA_6.1.1\orca.exe` |
| ORCA version line | `Program Version 6.1.1  -  RELEASE   -` |
| Python | 3.12.16 (bundled Codex runtime) |
| ASE | 3.29.0 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| RDKit | 2026.09.3 |
| Host | Intel Core i9-14900HX, 24 physical cores / 32 logical processors, 16 GB RAM |
| Production parallel setting | 8 MPI processes, `%maxcore` 1000-1400 MB depending on job |

## Atom-numbering convention

The ORCA atom order is exactly:

```text
C1-C10, O11, H12-H27
```

Hydrogen ownership:

| Parent carbon | Hydrogen IDs |
|---|---|
| C3 | H12, H13 |
| C4 | H14 |
| C5 | H15, H16 |
| C6 | H17, H18 |
| C8 | H19, H20, H21 |
| C9 | H22, H23, H24 |
| C10 | H25, H26, H27 |

C8 and C9 are separate methyl groups and remain separate atom IDs. Every
individual hydrogen also remains separate in the raw tables. The numbering in
`01_structure/camphor_numbered.png`, `01_structure/atom_mapping.csv`, the ORCA
outputs, `04_analysis/nmr_b3lyp_tzvp.csv`, and
`04_analysis/basis_convergence.csv` is the same.

## TMS reference values

The production reference is B3LYP/def2-TZVP, gas phase:

| Basis | 13C mean / ppm | 1H mean / ppm |
|---|---:|---:|
| def2-SVP | 189.102250 | 31.370750 |
| **def2-TZVP** | **181.575750** | **31.595000** |
| pcSseg-2 | 178.783750 | 31.336917 |

The TMS mean is over four equivalent 13C atoms and twelve equivalent 1H atoms.
The shift convention is:

```text
delta = mean[sigma(TMS)] - sigma(sample)
```

## "Same level" interpretation for TMS

The baseline wording "optimize and calculate at the same level as the target
molecule" is interpreted as follows, and this is the treatment actually used:

- TMS geometry is optimized at B3LYP-D3(BJ)/def2-SVP, the same geometry level
  as camphor.
- TMS GIAO NMR is calculated at each camphor NMR basis, with the same B3LYP
  functional, gas phase, and TMS optimized geometry.
- The TMS geometry is not re-optimized at each NMR basis. Likewise, camphor is
  not re-optimized at each NMR basis. Only the NMR basis changes in the
  convergence pass, which isolates the basis-set effect.

If the instructor intended re-optimization at every NMR basis, that must be
recorded as a method change and re-run for both camphor and TMS. No such change
has been made silently.

## Method changes and clarifications

- Functional, basis, solvent model, geometry source, and reference convention
  are unchanged from the baseline.
- ORCA 6.1.1 implements the simple keyword `D3` with Becke-Johnson damping. The
  actual Stage 1 level is recorded as B3LYP-D3(BJ)/def2-SVP in
  `00_admin/method_baseline.md` and `README.md`. This is an implementation
  clarification, not a re-run trigger.
- The Python runtime is 3.12.16 rather than the earlier 3.12.14 note. This does
  not affect any ORCA result.
- All NMR production values are gas phase. No CPCM calculation has been run in
  Stage 1.

## Known issues and unresolved questions

- **13C is not fully basis-converged at def2-TZVP.** The
  def2-TZVP -> pcSseg-2 MAE is 1.7340 ppm; the carbonyl C2 changes by
  7.4430 ppm. The other nine carbons change by at most 1.4441 ppm.
- **1H is close to basis convergence at def2-TZVP.** The
  def2-TZVP -> pcSseg-2 MAE is 0.0232 ppm and the largest change is 0.0329 ppm.
- The production table therefore remains B3LYP/def2-TZVP. Do not mix SVP or
  pcSseg-2 values into the production table.
- The TMS reference error, functional error, harmonic approximation, and
  single-conformer approximation remain.
- No experimental peak table, assignment, solvent calculation, functional
  comparison, or final report analysis exists yet. Those belong to Stage 2/3.
- The corrected Word task plan v1.3 still needs to be resent. Liu Yixiang's
  written Stage 0 confirmation, his fixed sender email, and the instructor's
  report-language/template confirmation remain pending.
- The draft message to Liu Yixiang below has **not** been sent.

## What the next stage must reuse

| Item | Value |
|---|---|
| Camphor geometry | `01_structure/camphor_opt.xyz` |
| TMS geometry | `02_calcs/tms_b3lyp/tms_opt.xyz` |
| Production shift table | `04_analysis/nmr_b3lyp_tzvp.csv` |
| Production TMS values | 13C 181.575750 ppm; 1H 31.595000 ppm |
| Convergence evidence | `04_analysis/basis_convergence.csv` |
| Atom mapping | `01_structure/atom_mapping.csv` |
| Numbering figure | `01_structure/camphor_numbered.png` |
| Fixed method | B3LYP-D3(BJ)/def2-SVP geometry/frequencies; B3LYP/def2-TZVP GIAO NMR; gas phase in Stage 1 |
| Shift convention | `delta = sigma(TMS) - sigma(sample)` |

For Stage 2B, the baseline fixes the same B3LYP-optimized geometry for the
functional comparison and requires TMS at the corresponding functional/basis
and solvent level. Do not reuse a TMS value from a different functional, basis,
or solvent model without recording the mismatch.

## Draft message to Liu Yixiang (NOT SENT)

**Send status: not sent. No email, chat message, or notification has been sent.**

刘译翔你好：

阶段 1 的计算和仓库整理已经完成，最新内容在仓库 `main` 分支。请先阅读
`00_admin/stage1_handover.md`，阶段 2A-2C 仍按任务清单和原分工执行。

阶段 2 可以直接复用以下数据：

- 樟脑优化几何：`01_structure/camphor_opt.xyz`
- TMS 优化几何：`02_calcs/tms_b3lyp/tms_opt.xyz`
- B3LYP/def2-TZVP 位移表：`04_analysis/nmr_b3lyp_tzvp.csv`
- 原子编号：`01_structure/atom_mapping.csv` 和 `camphor_numbered.png`
- 基组收敛表：`04_analysis/basis_convergence.csv`

请注意三点：

1. 13C 还没有完全基组收敛：def2-TZVP 到 pcSseg-2 的平均变化为 1.7340 ppm，
   羰基 C2 变化 7.4430 ppm；不要在报告中写成“13C 已完全收敛”。
2. 阶段 1 的 NMR 都是气相。2B 的 CPCM 计算要按方法基线另算，并为相同级别
   重新计算 TMS，不能直接套用气相 TMS 值。
3. 阶段 0 的书面确认、固定发件邮箱、报告语言和具体模板确认还在等待中；
   Word v1.3 也还需要重新发送。

如果你的结果或编号与仓库不一致，请保留原始文件，并把文件和 SHA-256 一起
发到 `cuiz12031@gmail.com`，不要在仓库中直接改。谢谢。

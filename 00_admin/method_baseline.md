# Method Baseline / Методическая база

**Status:** Baseline v1.0 — fixed for Stage 1; Liu Yixiang's review pending
**Version lock / Версия:** 2026-11-29
**Owner / Владелец:** Cui Zhihao (Цуй Чжихао)
**Purpose:** Fix the calculation settings before production runs. Any change must
be recorded here, in `README.md`, and in the final report.

## Software

| Item | Setting |
|---|---|
| Program | ORCA 6.1.1, called through ASE |
| ORCA path on the current machine | `C:/ORCA_6.1.1/orca.exe` |
| ORCA version evidence | Windows uninstall registry: `ORCA 6.1.1`, `DisplayVersion 6.1.1` |
| Python | 3.12.16 (bundled Codex runtime) |
| ASE | 3.29.0 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| ORCA smoke test | Passed 2026-12-05; full test, version evidence, and timings in `02_calcs/test/timing.md` |
| ORCA version in the report | Report the version line from the actual output, not only the registry value |

## Molecule

| Item | Setting |
|---|---|
| Molecule | Camphor, C10H16O |
| Structure | Natural (1R,4R)-(+)-camphor |
| Charge | 0 |
| Multiplicity | 1 |
| Conformers | One, because camphor is rigid |
| Heavy atoms | 11 |

## Geometry and frequencies

| Item | Setting |
|---|---|
| Geometry optimization | B3LYP-D3/def2-SVP |
| Frequency calculation | Same level as optimization |
| Frequency check | All frequencies must be positive |
| Imaginary frequencies | Must be zero; if present, fix the structure before NMR |

ORCA 6.1.1 implements the simple keyword `D3` with Becke-Johnson damping. The
smoke-test output identifies the correction as DFTD3 V3.1 and states
"Becke-Johnson damping scheme (D3BJ)". Stage 1 therefore records the actual
level as **B3LYP-D3(BJ)/def2-SVP**. This is a clarification of the existing
`B3LYP-D3` baseline, not a change of functional, basis, or calculation sequence;
all Stage 1 jobs use the same `D3` keyword and no re-run is required by this
clarification.

ORCA 6.1.1 将简写关键词 `D3` 实现为 Becke-Johnson 阻尼。阶段 1 的实际级别
记为 **B3LYP-D3(BJ)/def2-SVP**。这是对原基线中 `B3LYP-D3` 的实现说明，不改变
泛函、基组或计算顺序；阶段 1 所有任务统一使用该 `D3` 关键词，因此无需因该说明
重算。

## NMR calculations

| Item | Setting |
|---|---|
| Shielding method | GIAO |
| NMR level | B3LYP/def2-TZVP |
| Reference | Tetramethylsilane, TMS |
| TMS treatment | Optimize at B3LYP-D3(BJ)/def2-SVP; calculate GIAO NMR at each target NMR basis on that fixed optimized geometry |
| Shift conversion | delta = sigma(TMS) - sigma(sample) |
| Nuclei | 1H and 13C |

For the basis comparison, the optimized TMS and camphor geometries are held
fixed while only the NMR basis changes. This isolates the basis-set effect and
keeps the TMS and sample treatment matched. Equivalent TMS nuclei are averaged:
four 13C and twelve 1H sites. This is an implementation clarification, not a
change of functional, geometry level, solvent model, or reference convention.

基组比较时，TMS 与樟脑都使用固定的优化几何，只改变 NMR 基组，以单独观察基组
效应并保持参考物与样品处理一致。TMS 等价位点取平均：4 个 13C、12 个 1H。
这是实现说明，不改变泛函、几何级别、溶剂模型或参考约定。

## Basis-set convergence

Run B3LYP GIAO NMR at:

1. def2-SVP
2. def2-TZVP
3. pcSseg-2

Calculate TMS at each basis. Track chemical shifts, not only absolute
shieldings. Record the result and timing in `04_analysis/basis_convergence.csv`.

## Basis availability / Доступность базисов

The production plan uses `def2-SVP`, `def2-TZVP`, and `pcSseg-2`. ORCA 6.1.1 is
expected to provide all three. The first ORCA test in Stage 1 must confirm the
exact keyword names and record the ORCA version line from the output. If a basis
is unavailable, do not substitute silently; record the change here and in the
report.

生产计划使用 `def2-SVP`、`def2-TZVP` 和 `pcSseg-2`。阶段 1 的第一次 ORCA 测试
必须确认关键词名称，并从输出中记录 ORCA 版本行。若某基组不可用，不得静默替换，
必须在本文件与报告中记录。

## Functional comparison

Compare B3LYP, PBE0, and TPSSh at def2-TZVP. The default comparison uses the
same B3LYP-optimized geometry so that the functional effect is not mixed with
geometry relaxation. If a functional is optimized separately, record that
choice explicitly.

## Solvent

Use CPCM(chloroform) for the solvent calculation. If the experimental spectrum
uses a different solvent, replace chloroform and record the change.

## Experimental comparison

- Source: SDBS 1H and 13C spectra of camphor.
- Preferred solvent: CDCl3.
- Record spectrometer frequency and source identifier.
- Do not redistribute copyrighted SDBS images; store peak lists and links.

## Data processing

- Average chemically equivalent nuclei, especially methyl protons.
- Compare 1H and 13C separately.
- Report MAE and maximum deviation for each nucleus.
- Fit `sigma = a + b * delta_exp`, then convert
  `delta_calc = (sigma - a) / b`.
- Report MAE before and after linear correction.

## File and output policy

- Each calculation gets its own folder under `02_calcs/`.
- Keep ORCA input files, command lines, and small selected outputs in Git.
- Large files (`*.gbw`, `*.densities`, `*.traj`, full `*.out`) go to external
  storage and are indexed in `02_calcs/EXTERNAL_DATA.md`.
- Use names such as `CUI_S1_opt_v1.inp`, `LIU_S2B_pbe0_nmr_v1.out`.

## Change control / Контроль изменений

Any change to functional, basis, solvent, geometry source, or reference must be
recorded here with the date, reason, affected tasks, and re-run scope. A change
is not valid until it is also reflected in `README.md` and the final report.

任何对泛函、基组、溶剂、几何来源或参考物的更改，都必须在本文件中记录日期、原因、
受影响任务和需要重算的范围；同时更新 `README.md` 和最终报告后才生效。

## Known limitations

- One conformer only; no Boltzmann averaging.
- Harmonic frequencies; no anharmonic correction.
- Implicit solvent only; no explicit solvent molecules.
- TMS reference error and functional/basis error remain.
- Assignment of overlapping multiplets may not be unique.

## Open items / Открытые вопросы

- Liu Yixiang's review of this baseline.
- `pcSseg-2` availability was confirmed in the 2026-12-05 smoke test; see
  `02_calcs/test/timing.md`.

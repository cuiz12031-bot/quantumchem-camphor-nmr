# Method Baseline / Методическая база

**Status:** Draft v1.0  
**Purpose:** Fix the calculation settings before production runs. Any change must
be recorded here, in `README.md`, and in the final report.

## Software

| Item | Setting |
|---|---|
| Program | ORCA, called through ASE |
| ORCA path on the current machine | `C:/ORCA_6.1.1/orca.exe` |
| ORCA version in the report | Report the actual installed version |
| Working language | Python 3 + ASE |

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

## NMR calculations

| Item | Setting |
|---|---|
| Shielding method | GIAO |
| NMR level | B3LYP/def2-TZVP |
| Reference | Tetramethylsilane, TMS |
| TMS treatment | Optimize and calculate at the same level as the target molecule |
| Shift conversion | delta = sigma(TMS) - sigma(sample) |
| Nuclei | 1H and 13C |

## Basis-set convergence

Run B3LYP GIAO NMR at:

1. def2-SVP
2. def2-TZVP
3. pcSseg-2

Calculate TMS at each basis. Track chemical shifts, not only absolute
shieldings. Record the result and timing in `04_analysis/basis_convergence.csv`.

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

## Known limitations

- One conformer only; no Boltzmann averaging.
- Harmonic frequencies; no anharmonic correction.
- Implicit solvent only; no explicit solvent molecules.
- TMS reference error and functional/basis error remain.
- Assignment of overlapping multiplets may not be unique.

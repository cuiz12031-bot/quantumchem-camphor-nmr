# Stage 3 Local Validation Report

**Date:** 2026-12-24
**Scope:** Stage 3 only; Stage 4 submission, external review, mock defense, and remote upload were not started.
**Execution:** local Codex execution agent under Cui Zhihao's explicit instruction; project and scientific responsibility remains with Cui Zhihao. No work was recorded as a Liu Yixiang submission.

**Post-completion upload:** After this Stage 3 local audit, the user separately
instructed GitHub upload. Commit `b5cd5b3` contains the Stage 2–3 materials and
was pushed to `origin/main`; this does not constitute Stage 4 course
submission.

## Reproducible commands

From `C:\Users\Cui Zhihao\QuantumChem\github\QuantumChem`:

```powershell
$PY = 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1213-1200-0_26.1213.1200.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe'
$env:PYTHONPATH = 'C:\Users\Cui Zhihao\QuantumChem\.pylibs'
& $PY 04_analysis/scripts/build_stage3_analysis.py
& $PY 04_analysis/scripts/plot_stage3.py
& $PY 05_report/scripts/build_final_report.py
& 05_report/scripts/export_word_pdf.ps1
& $PY 06_defense/scripts/prepare_slide_assets.py
& 06_defense/scripts/export_slides_pdf.ps1
& $PY 04_analysis/scripts/verify_stage3.py
```

The slide build script was copied unchanged to the persistent staging directory
`C:\Users\Cui Zhihao\QuantumChem\_stage3_build\slides\build_slides.mjs` and run
with the runtime node, `RUNTIME_NODE_MODULES`, and `ARTIFACT_TOOL_DOCS`
variables recorded in that script's build environment. The finalizer reported:
7 slides, 2 native tables, 7 speaker-note sets, Arial policy pass, and zero
package/layout findings.

## Independent reconstruction

`04_analysis/scripts/verify_stage3.py` re-read the twelve full external ORCA
outputs for six matched camphor/TMS levels: B3LYP/def2-SVP gas,
B3LYP/def2-TZVP gas, B3LYP/pcSseg-2 gas, PBE0/def2-TZVP gas,
TPSSh/def2-TZVP gas, and B3LYP/def2-TZVP CPCM(chloroform). For every job it
checked normal termination, empty stderr, ORCA 6.1.1, actual functional and
basis, GIAO, solvent/no-solvent condition, fixed geometry, input/output
SHA-256, parsed and metadata shieldings, SCF evidence, and termination.

Each TMS reference was rebuilt from four equivalent 13C and twelve equivalent
1H shieldings at the same level. Camphor retained all ten 13C and sixteen 1H
atom IDs. Every reported sigma and delta was then reconstructed from the true
outputs and checked against `nmr_b3lyp_tzvp.csv`, `basis_convergence.csv`,
`functional.csv`, and `solvent.csv`. The Stage 3 fit uses the stored table
values without additional display rounding:

```text
delta = mean[sigma(TMS)] - sigma(sample)
sigma = a + b * delta_exp
delta_corrected = (sigma - a) / b
```

## Final primary metrics

| Nucleus | n | Direct MAE / ppm | Max abs. deviation / ppm | Corrected MAE / ppm | LOO MAE / ppm | a / ppm | b | R2 | Corrected max / ppm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1H | 10 | 0.106767 | 0.187000 (H12, tentative rank match) | 0.030467 | 0.038824 | 31.65151062 | -0.96735772 | 0.99480866 | 0.072534 |
| 13C | 10 | 4.840790 | 15.686400 (C1) | 2.893257 | 3.522392 | 177.99905495 | -1.00296368 | 0.99285885 | 11.935595 |

The 1H n=10 means seven individual CH/CH2 hydrogens plus three methyl-group
averages; all sixteen atom IDs H12-H27 are retained without double-counting
MAE. The calibration is sample-in and is not an independent prediction test.
Leave-one-out MAE is reported separately and is the more conservative
robustness check.

## Separate parameter checks

| Contrast | 1H mean / max change, ppm | 13C mean / max change, ppm |
|---|---:|---:|
| def2-SVP -> def2-TZVP | 0.094044 / 0.198300 (H12) | 3.367180 / 11.852500 (C2) |
| def2-TZVP -> pcSseg-2 | 0.023163 / 0.032900 (H17) | 1.733990 / 7.443000 (C2) |
| B3LYP -> PBE0 | 0.021750 / 0.041500 (H20) | 1.107140 / 1.662700 (C4) |
| B3LYP -> TPSSh | 0.014875 / 0.063900 (H14) | 1.309810 / 5.369000 (C2) |
| gas -> CPCM(chloroform) | 0.073312 / 0.182000 (H25) | 1.638720 / 8.239000 (C2) |

These are matched-nucleus atomic changes before experimental MAE calculation.
Their differing n=16 (1H atoms) and n=10 (13C atoms) are explicit and are not
mixed with the n=10 MAE environments.

## Assignment status

- 1H: A/H13, B/H15, C/H14, D/H12, E/H17, F/H18, G/H16,
  J/H19-H21, K/H25-H27, and L/H22-H24 form the transparent descending-order
  numerical baseline. SDBS supplies no atom-specific H map, multiplicity, or
  integration. F/G coincide at 1.370 ppm; H16/H18 is unresolved. C8/C9 and C10
  methyl assignments retain their stated BMRB/SDBS uncertainty.
- 13C: BMRB code 1 uniquely maps eight carbons, and C8/C9 remain the BMRB
  code-4 pair. The original Stage 2 peak pairing is preserved only for the
  common error table; swapped C8/C9 deviations are +1.1899 and +2.6844 ppm.
- Calculation rank agrees for C2, C5, C6, and C10. BMRB uniquely identifies
  C1/C7 and C3/C4, but this DFT ranking does not confirm those labels.

## Automated and rendered validation

Final command result:

```text
Checks: 5777
Failures: 0
STAGE 3 AUDIT PASS
```

The verifier checked CSV headers/row counts/empty values, finite numbers, units,
n counts, confidence enums, complete atom/group coverage, one-source-per-peak
use, the documented F/G coincidence, C8/C9 ambiguity, original Stage 2 values,
all 18 MAE rows, all 18 fits, leave-one-out values, and all 10 sensitivity rows.

It compared all 259 stable entries in `stage3_protected_hashes.csv`. Stage 1,
Stage 2, the method baseline, and the four actual delivered midterm DOCX/PDF
files are unchanged. The ephemeral Office owner file `~$…docx` was removed from
the protected manifest after the application deleted its lock file; it was
never a report deliverable.
The task-plan SHA-256 remains
`DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696`.

For documents and slides, the verifier checked:

- Chinese report: 6 A4 pages; Russian report: 7 A4 pages.
- Both DOCX files contain three embedded figures and no table wider than the
  text area; both PDFs reach the final archive-index row.
- PowerPoint: 7 slides and 2 native tables; all shapes stay within the page;
  text-bearing shapes do not overlap; each slide has timing and talking-point
  notes plus a Chinese review note; planned time totals 425 s (7:05).
- PDF text extraction has no replacement characters or control characters;
  every PDF word stays within its page; the Latin-word overlap heuristic finds
  no collisions.
- Manual rendered-page review covered all 6 Chinese pages, all 7 Russian pages,
  and all 7 slide renders. The final source/slide PDFs were also reopened after
  the last report contribution-statement revision.

The four final PNGs have valid PNG signatures and high-resolution canvases:
`final_plot_1H.png`, `final_plot_13C.png`, `final_comparison_mae.png`, and
`final_shift_sensitivity.png`. Their generator is
`04_analysis/scripts/plot_stage3.py`, sourced from the final CSVs.

## Evidence SHA-256

| File | SHA-256 |
|---|---|
| `04_analysis/assignment_1H.csv` | `22B9C353A7E595DD683AD5F53E1CF5BE2498ADD150B4262D221EE32068118C0E` |
| `04_analysis/assignment_13C_stage3.csv` | `14EF9A9FE7C4AC2A8E61B2881DD1FA55D24126EFB69708C26A584C56F7A0931B` |
| `04_analysis/mae.csv` | `C3547DC25D12F94119CCB3DF2181612EF9099504CE9BDFE8B0A1D98C2F69C9E8` |
| `04_analysis/linear_fit.csv` | `C9AEA7B6F1F4DE59BDAC7B14FFFB2FB43C304DDE4677FE179A34641BD8A63A82` |
| `05_report/final_draft_zh.docx` | `F7C6107BD02AD1C8B7B52D8042894C83A7FEBC0BA1B85D1F05F7A16AC76EE8CA` |
| `05_report/final_draft_zh.pdf` | `72621B34C58B2F7C9BA0D7099C2993F55B1F03E3F0F05467662D494AA45D3509` |
| `05_report/final_draft_ru.docx` | `597E0B9206E8D02CAA61C21FB5F3A50E923D1926720698C738D0E2977BDE509C` |
| `05_report/final_draft_ru.pdf` | `2430A8A9164E2F4686F8CBCBA06CF2D3B7A14E3071F8B18695211D7904E1D74D` |
| `06_defense/slides.pptx` | `BFF177749AC1A653755513786E1E81DEF95A7BBD028ADC89BD79E84C83F70F12` |
| `06_defense/slides_preview.pdf` | `58EE07C38F71DAF6CE7E1077E06370F135D530BCCC75E515D7E123DF4795B512` |

## Known limits

The project remains one rigid, optimized conformer; frequencies are harmonic;
there is no rovibrational or conformational averaging, no explicit CDCl3, and
only CPCM(chloroform) as a separate solvent check. SDBS 1H lacks atom-specific,
multiplicity, and integration evidence; F/G overlap; C8/C9 is a BMRB code-4
pair; C1 is the largest 13C outlier; and parameter changes remain large enough
that the main B3LYP/def2-TZVP gas result cannot be represented as universally
converged. Stage 4 contact, formal submission, final mock defense, and remote
upload remain unperformed.

# Contribution Log / Журнал вклада

**Last updated / Обновлено:** 2026-12-06
**Owner / Владелец:** Cui Zhihao (Цуй Чжихао)

Update this file after every stage. The owner and evidence columns must match the
files actually submitted. Do not reconstruct the table from memory at the end.

## Status key

- `Not started`
- `In progress`
- `Owner complete` — owner deliverable exists and is verified; external review or acceptance is not yet recorded
- `Submitted`
- `Accepted`
- `Blocked`

## Tasks

| Stage | ID | Task | Owner | Share | Deliverable | Status | Evidence |
|---|---|---|---:|---|---|---|
| 0 | 0.1 | Confirm project, molecule, report format, grading principle with instructor | Cui Zhihao | — | `00_admin/project_charter.md`; course sheet | Owner complete | Molecule and grading principle confirmed by the instructor (owner record, 2026-11-29); report structure fixed by the course sheet; report language/template confirmation pending |
| 0 | 0.2 | Create repository structure, templates, and naming rules | Cui Zhihao | — | `README.md`, folder tree, `templates/` | Owner complete | Public repository `main` commit `972a74d`; local and remote trees match at the 2026-12-03 synchronization; collaborator API lists only the owner, with no outside collaborators; `main` blocks force pushes and deletion; see `stage0_status.md` |
| 0 | 0.3 | Write method baseline | Cui Zhihao | — | `00_admin/method_baseline.md` | Owner complete | ORCA 6.1.1 and ASE 3.29.0 verified; Liu review pending |
| 0 | 0.4 | Create contribution log | Cui Zhihao | — | `00_admin/contribution_log.md` | Owner complete | This file and `stage0_status.md` |
| 1 | 1.1 | Build camphor structure and numbering figure | Cui Zhihao | 30% | `01_structure/` | Owner complete | PubChem CID 159055 stereochemistry verified as (1R,4R); RDKit CIP R/R; 27-atom XYZ parses with ASE; `camphor_numbered.png`, `atom_mapping.csv`, and `structure_notes.md` present |
| 1 | 1.2 | Create ORCA templates and cheapest full test | Cui Zhihao | 30% | `02_calcs/test/` | Owner complete | ORCA 6.1.1 water smoke test passed for opt, freq, and GIAO NMR at def2-SVP, def2-TZVP, and pcSseg-2; commands, version, full outputs location, and timings in `02_calcs/test/timing.md` |
| 1 | 1.3 | B3LYP-D3/def2-SVP optimization and frequencies | Cui Zhihao | 30% | `02_calcs/b3lyp_opt_freq/` | Owner complete | Optimization converged; final energy -465.332244144257 Ha; 81 modes and 0 imaginary frequencies; optimized geometry `01_structure/camphor_opt.xyz`; evidence in `summary.md` and `jobs/` |
| 1 | 1.4 | TMS and B3LYP/def2-TZVP GIAO NMR | Cui Zhihao | 30% | `02_calcs/nmr_b3lyp_tzvp/` | Owner complete | TMS optimized at B3LYP-D3(BJ)/def2-SVP with 0 imaginary frequencies; TMS and camphor B3LYP/def2-TZVP GIAO NMR normal; `04_analysis/nmr_b3lyp_tzvp.csv` has 10 C and 16 H rows with sigma and delta; TMS 13C = 181.575750 ppm, 1H = 31.595000 ppm |
| 1 | 1.5 | First basis-set convergence pass | Cui Zhihao | 30% | `04_analysis/basis_convergence.csv` | Owner complete | Six B3LYP GIAO NMR jobs normal (TMS and camphor at def2-SVP, def2-TZVP, pcSseg-2) on fixed B3LYP-D3(BJ)/def2-SVP geometries; 78 rows, 10 C + 16 H per basis; delta check 0 mismatches; TMS means 13C/1H = 189.1023/31.3708, 181.5758/31.5950, 178.7838/31.3369 ppm; 1H near convergence, 13C TZVP->pcSseg-2 MAE 1.7340 ppm; evidence in `02_calcs/basis_convergence/` and external index |
| 1 | 1.6 | Stage 1 handover note | Cui Zhihao | 30% | `00_admin/stage1_handover.md` | Owner complete | Handover lists 1.1-1.5 evidence, final energies, 0 imaginary frequencies, ORCA 6.1.1, TMS references for three bases, atom numbering, known issues, Stage 2 reuse data, and the TMS same-level interpretation; Liu Yixiang draft included with send status explicitly `not sent` |
| 2A | 2A.1 | SDBS 1H/13C peak tables | Liu Yixiang | 10% | `03_experiment/exp_1H.csv`, `exp_13C.csv` | Not started | Email submission |
| 2A | 2A.2 | Literature notes | Liu Yixiang | 10% | `03_experiment/refs.md` | Not started | Email submission |
| 2A | 2A.3 | Atom-numbering check | Liu Yixiang | 10% | `03_experiment/numbering_check.md` | Not started | Email submission |
| 2B | 2B.1 | PBE0 single-point GIAO NMR + TMS | Liu Yixiang | 20% | `02_calcs/pbe0/`, `04_analysis/functional.csv` | Not started | Email submission |
| 2B | 2B.2 | TPSSh single-point GIAO NMR + TMS | Liu Yixiang | 20% | `02_calcs/tpssh/`, `04_analysis/functional.csv` | Not started | Email submission |
| 2B | 2B.3 | CPCM(chloroform) NMR + TMS | Liu Yixiang | 20% | `02_calcs/cpcm/`, `04_analysis/solvent.csv` | Not started | Email submission |
| 2C | 2C.1 | 13C assignment table | Liu Yixiang | 20% | `04_analysis/assignment_13C.csv` | Not started | Email submission |
| 2C | 2C.2 | 13C comparison plot | Liu Yixiang | 20% | `04_analysis/plot_13C.png` | Not started | Email submission |
| 2C | 2C.3 | Report sections: literature, experiment, 13C | Liu Yixiang | 20% | `05_report/section_2C.md` | Not started | Email submission |
| 3 | 3.1 | Final 1H assignment and 13C check | Cui Zhihao | 20% | `04_analysis/assignment_1H.csv` | Not started | — |
| 3 | 3.2 | MAE, maximum deviation, linear correction | Cui Zhihao | 20% | `04_analysis/mae.csv`, `linear_fit.csv` | Not started | — |
| 3 | 3.3 | Final comparison figures and tables | Cui Zhihao | 20% | `04_analysis/final_*` | Not started | — |
| 3 | 3.4 | Merge final report | Cui Zhihao | 20% | `05_report/final_draft.docx` | Not started | — |
| 3 | 3.5 | Prepare slides | Cui Zhihao | 20% | `06_defense/slides.pptx` | Not started | — |
| 4 | 4.1 | Liu reviews final draft | Liu Yixiang | — | `06_defense/review_comments.md` | Not started | Email or repository |
| 4 | 4.2 | Final QA and submission | Both | — | Submission package | Not started | — |

## Stage 1 independent verification / Независимая проверка этапа 1

**Date:** 2026-12-06

All results for Tasks 1.1-1.6 were rechecked against the committed inputs,
external full outputs, derived tables, and 15 fresh ORCA reruns. The static
verifier made 1,003 checks with 0 failures, and the rerun comparator made 225
checks with 0 failures. Final energies, frequencies, shielding tensors, and
final geometries reproduced exactly; no production value or table changed.

The only correction was documentation wording about ORCA warnings. The two
optimization outputs contain the standard
`WARNING: Geometry Optimization / Switching off AutoStart` notice; this is not
a convergence failure. The handover and NMR summary now state this accurately.

Evidence: `04_analysis/stage1_audit_2026-12-06.md`,
`04_analysis/scripts/verify_stage1.py`,
`04_analysis/scripts/compare_stage1_reruns.py`, and the external audit manifests
indexed in `02_calcs/EXTERNAL_DATA.md`.

## Document revisions / Версии документов

| Date | Document | Version | Change | Status | Evidence |
|---|---|---|---|---|---|
| 2026-12-03 | `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` | 1.1 | Section 3.1 rewritten from completed-check statements into required pre-calculation checks; a note states that task ownership and the 30% / 50% / 20% shares are unchanged | Superseded by v1.2 before distribution; kept in Git history | SHA-256 `4701DD1D3A1668B836284BEBA197676E8074C75C899E9EA4A74A995D34CC919B` |
| 2026-12-04 | `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` | 1.2 | Chinese collaboration wording adjusted; Russian aligned with Chinese; Liu Yixiang checks the draft and gives comments only, without review or approval authority; task shares unchanged | Superseded by v1.3 before distribution; kept in Git history | SHA-256 `982068AC9DC265F369342BF3F4299BBE0461F0F0D796F3B6247DCEBF15230BAC` |
| 2026-12-04 | `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` | 1.3 | 2B.4 marked as a conditional task; a notes page added with the low-resource fallback rule; task shares unchanged | Prepared and uploaded to GitHub; resend to Liu Yixiang and the instructor pending | SHA-256 `DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696` |

## Stage 0 external confirmations / Внешние подтверждения этапа 0

This table is separate from task status. Use `Recorded` only when a concrete
record exists; otherwise keep `Pending`.

| Item | Responsible | Status | Evidence |
|---|---|---|---|
| Liu Yixiang has read the Stage 0 documents | Liu Yixiang | Pending | Written confirmation by email |
| Liu Yixiang's fixed sender email address | Liu Yixiang | Pending | Written confirmation; record in `submissions/liu/` |
| Instructor confirms report language and exact template | Cui Zhihao | Pending | Course sheet fixes structure and page limits; language/template not yet recorded |
| Instructor's grading principle: actual contribution | Cui Zhihao | Recorded (owner) | Owner record, 2026-11-29; no written confirmation in this repository |
| Corrected task plan v1.3 resent to Liu Yixiang and the instructor | Cui Zhihao | Pending | Word v1.3 prepared and stored; no resend record yet |

## Email submission evidence

For each Liu Yixiang submission, record:

- original `.eml` path;
- attachment names;
- SHA-256 file path;
- commit hash;
- short description of the content.

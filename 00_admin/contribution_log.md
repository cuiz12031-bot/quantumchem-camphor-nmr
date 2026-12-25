# Contribution Log / Журнал вклада

**Last updated / Обновлено:** 2026-12-25
**Owner / Владелец:** Cui Zhihao (Цуй Чжихао)

Update this file after every stage. The owner and evidence columns must match the
files actually submitted. Do not reconstruct the table from memory at the end.

## Status key

- `Not started`
- `In progress`
- `Owner complete` — owner deliverable exists and is verified; external review or acceptance is not yet recorded
- `Completed locally — independent execution` — the named nominal task owner did not submit it; work was completed and verified locally under Cui Zhihao's explicit authorization, without contact or remote upload. The Stage 3 local Codex execution agent is identified separately in the Stage 3 record.
- `Prepared locally — personal/external action pending` — the explicitly requested local files exist and pass local checks, but personal confirmation, another participant, an actual rehearsal, external authorization, or formal submission has not occurred.
- `Owner wording decided` — the owner explicitly fixed the local scientific qualifications, contribution wording, version, or language set; this does not record external review, rehearsal, or submission.
- `Submitted`
- `Accepted`
- `Blocked`

## Tasks

| Stage | ID | Task | Owner | Share | Deliverable | Status | Evidence |
|---|---|---|---:|---|---|---|
| 0 | 0.1 | Confirm project, molecule, report format, grading principle with instructor | Cui Zhihao | — | `00_admin/project_charter.md`; course sheet | Owner complete | Molecule and grading principle confirmed by the instructor (owner record, 2026-11-29); report structure fixed by the course sheet; owner fixed the local zh/en/ru set on 2026-12-25, while instructor confirmation of the exact template/channel remains pending |
| 0 | 0.2 | Create repository structure, templates, and naming rules | Cui Zhihao | — | `README.md`, folder tree, `templates/` | Owner complete | Public repository `main` commit `972a74d`; local and remote trees match at the 2026-12-03 synchronization; collaborator API lists only the owner, with no outside collaborators; `main` blocks force pushes and deletion; see `stage0_status.md` |
| 0 | 0.3 | Write method baseline | Cui Zhihao | — | `00_admin/method_baseline.md` | Owner complete | ORCA 6.1.1 and ASE 3.29.0 verified; Liu review pending |
| 0 | 0.4 | Create contribution log | Cui Zhihao | — | `00_admin/contribution_log.md` | Owner complete | This file and `stage0_status.md` |
| 1 | 1.1 | Build camphor structure and numbering figure | Cui Zhihao | 30% | `01_structure/` | Owner complete | PubChem CID 159055 stereochemistry verified as (1R,4R); RDKit CIP R/R; 27-atom XYZ parses with ASE; `camphor_numbered.png`, `atom_mapping.csv`, and `structure_notes.md` present |
| 1 | 1.2 | Create ORCA templates and cheapest full test | Cui Zhihao | 30% | `02_calcs/test/` | Owner complete | ORCA 6.1.1 water smoke test passed for opt, freq, and GIAO NMR at def2-SVP, def2-TZVP, and pcSseg-2; commands, version, full outputs location, and timings in `02_calcs/test/timing.md` |
| 1 | 1.3 | B3LYP-D3/def2-SVP optimization and frequencies | Cui Zhihao | 30% | `02_calcs/b3lyp_opt_freq/` | Owner complete | Optimization converged; final energy -465.332244144257 Ha; 81 modes and 0 imaginary frequencies; optimized geometry `01_structure/camphor_opt.xyz`; evidence in `summary.md` and `jobs/` |
| 1 | 1.4 | TMS and B3LYP/def2-TZVP GIAO NMR | Cui Zhihao | 30% | `02_calcs/nmr_b3lyp_tzvp/` | Owner complete | TMS optimized at B3LYP-D3(BJ)/def2-SVP with 0 imaginary frequencies; TMS and camphor B3LYP/def2-TZVP GIAO NMR normal; `04_analysis/nmr_b3lyp_tzvp.csv` has 10 C and 16 H rows with sigma and delta; TMS 13C = 181.575750 ppm, 1H = 31.595000 ppm |
| 1 | 1.5 | First basis-set convergence pass | Cui Zhihao | 30% | `04_analysis/basis_convergence.csv` | Owner complete | Six B3LYP GIAO NMR jobs normal (TMS and camphor at def2-SVP, def2-TZVP, pcSseg-2) on fixed B3LYP-D3(BJ)/def2-SVP geometries; 78 rows, 10 C + 16 H per basis; delta check 0 mismatches; TMS means 13C/1H = 189.1023/31.3708, 181.5758/31.5950, 178.7838/31.3369 ppm; 1H near convergence, 13C TZVP->pcSseg-2 MAE 1.7340 ppm; evidence in `02_calcs/basis_convergence/` and external index |
| 1 | 1.6 | Stage 1 handover note | Cui Zhihao | 30% | `00_admin/stage1_handover.md` | Owner complete | Handover lists 1.1-1.5 evidence, final energies, 0 imaginary frequencies, ORCA 6.1.1, TMS references for three bases, atom numbering, known issues, Stage 2 reuse data, and the TMS same-level interpretation; Liu Yixiang draft included with send status explicitly `not sent` |
| 2A | 2A.1 | SDBS 1H/13C peak tables | Liu Yixiang | 10% | `03_experiment/exp_1H.csv`, `exp_13C.csv` | Completed locally — independent execution | Cui Zhihao, 2026-12-17; no Liu contact/submission. `exp_1H.csv` has 10 SDBS-4329 assigned entries and `sdbs_1H_raw_peaks.csv` has the 28-row SDBS listing. Official SDBS 13C endpoint timed out and its mirror supplied no numeric table; `exp_13C.csv` therefore uses ten BMRB bmse001230 CDCl3/500 MHz assignments without merging sources |
| 2A | 2A.2 | Literature notes | Liu Yixiang | 10% | `03_experiment/refs.md` | Completed locally — independent execution | Cui Zhihao, 2026-12-17; records SDBS/BMRB/NP-MRD links, frequency/solvent caveats, copyright rule, and two DOI-verified NMR method/benchmark references |
| 2A | 2A.3 | Atom-numbering check | Liu Yixiang | 10% | `03_experiment/numbering_check.md` | Completed locally — independent execution | Cui Zhihao, 2026-12-17; BMRB carbon connectivity mapped to project C1–C10; C8/C9 remain an ambiguous methyl pair; SDBS letters are not atom numbers |
| 2B | 2B.1 | PBE0 single-point GIAO NMR + TMS | Liu Yixiang | 20% | `02_calcs/pbe0/`, `04_analysis/functional.csv` | Completed locally — independent execution | Six-job Stage 2 evidence table: PBE0 gas camphor/TMS normal with SCF 10, camphor/TMS walls 42.208/15.209 s; TMS means 13C/1H 186.280000/31.431500 ppm; summary 26 rows; `.err` empty |
| 2B | 2B.2 | TPSSh single-point GIAO NMR + TMS | Liu Yixiang | 20% | `02_calcs/tpssh/`, `04_analysis/functional.csv` | Completed locally — independent execution | TPSSh gas camphor/TMS normal with SCF 10, walls 53.488/16.570 s; TMS means 13C/1H 185.966750/31.658917 ppm; summary 26 rows; `.err` empty |
| 2B | 2B.3 | CPCM(chloroform) NMR + TMS | Liu Yixiang | 20% | `02_calcs/cpcm/`, `04_analysis/solvent.csv` | Completed locally — independent execution | B3LYP/def2-TZVP CPCM(CHLOROFORM) camphor/TMS normal with SCF 10, walls 55.308/14.282 s; matched TMS means 13C/1H 182.570750/31.577000 ppm; 52-row gas/CPCM table; `.err` empty |
| 2C | 2C.1 | 13C assignment table | Liu Yixiang | 20% | `04_analysis/assignment_13C.csv` | Completed locally — independent execution | 10 carbon rows trace to BMRB ambiguity codes and B3LYP/def2-TZVP gas sigma/delta; C1/C7 and C3/C4 adjacent rank reversals retained; C8/C9 explicitly marked `ambiguous_pair` with both trial deviations |
| 2C | 2C.2 | 13C comparison plot | Liu Yixiang | 20% | `04_analysis/plot_13C.png` | Completed locally — independent execution | Generated from `assignment_13C.csv`; identity line only, no regression; C8/C9 marked as unresolved exchange |
| 2C | 2C.3 | Report sections: literature, experiment, 13C | Liu Yixiang | 20% | `05_report/section_2C.md` | Completed locally — independent execution | Cui Zhihao, 2026-12-17; documents sources, calculation/reference, all ten deviations, what calculation supports, C8/C9 ambiguity, and why computed ranking alone cannot uniquely assign C1/C7 or C3/C4 |
| 3 | 3.1 | Final 1H assignment and 13C check | Cui Zhihao | 20% | `04_analysis/assignment_1H.csv`, `assignment_13C_stage3.csv` | Completed locally — independent execution | Local Codex execution agent under Cui Zhihao's explicit instruction, 2026-12-24. All 16 H atom IDs are covered as 7 single H plus 3 methyl groups; n=10. All 10 C IDs retained; Stage 2 pairing preserved and C1/C7, C3/C4, C8/C9 confirmation limits stated |
| 3 | 3.2 | MAE, maximum deviation, linear correction | Cui Zhihao | 20% | `04_analysis/mae.csv`, `linear_fit.csv` | Completed locally — independent execution | 18 MAE and 18 fit rows recomputed; 1H direct/corrected/LOO MAE 0.106767/0.030467/0.038824 ppm; 13C 4.840790/2.893257/3.522392 ppm; sample-in and LOO separated |
| 3 | 3.3 | Final comparison figures and tables | Cui Zhihao | 20% | `04_analysis/final_*.png`, `final_shift_sensitivity.csv` | Completed locally — independent execution | Four high-resolution PNGs and five separate contrasts for basis, functional, and CPCM; generated by `plot_stage3.py`; labels rendered without overlap |
| 3 | 3.4 | Merge final report | Cui Zhihao | 20% | `05_report/final_draft_zh.docx`, `final_draft_ru.docx` and PDFs | Completed locally — independent execution | Chinese 6 pages, Russian 7 pages; same data, figures, numerical conclusions, limitations, references, contribution statement, and archive index; PDF layout checked |
| 3 | 3.5 | Prepare slides | Cui Zhihao | 20% | `06_defense/slides.pptx`, `slides_preview.pdf` | Completed locally — independent execution | Russian formal deck, 7 slides, 2 native tables, 7 timed note sets with Chinese review notes; planned 425 s (7:05); finalizer and rendered-page QA passed |
| 4 | 4.1 | Liu reviews final draft, especially 13C, data, and Methods | Liu Yixiang | — | `06_defense/review_comments.md` | Prepared locally — external participant pending | Template explicitly says `PENDING`; no contact, comments, or fabricated participation |
| 4 | 4.2 | Cui handles comments and finalizes | Cui Zhihao | — | Chinese, English, and Russian Stage 4 v1 local final wording and QA files | Owner wording decided | `00_admin/stage4_owner_decisions.md`; three `05_report/final_draft_*_stage4_v1.*` sets; local wording fixed, while Liu comments remain absent |
| 4 | 4.3 | Both independently check every calculation and can explain any calculation | Both | — | `06_defense/qa_notes.md`, evidence index, local verification | Prepared locally — both participants pending | Materials prepared; personal independent checking by Cui Zhihao and Liu Yixiang has no completion record |
| 4 | 4.4 | Mock defense with the original presentation split | Both | — | `06_defense/speaker_script_ru.md`, `speaker_script_zh_check.md`, `mock_defense_plan.md` | Prepared locally — actual rehearsal pending | Plan and 7:05 script only; no two-person or formal mock-defense record exists |
| 4 | 4.5 | Final file/reference/contribution/appendix check and submission | Both | — | `06_defense/submission_checklist.md`, manifest/hashes | Prepared locally — submission pending authorization | Local QA complete with three languages, evidence-based contribution wording, and v1 adopted; course template/channel confirmation and authorized contact/submission remain pending. The separately authorized GitHub upload completed in commits `bcef284` and `86b8650`, without being treated as course submission. |

## Stage 3 local completion and verification

**Date:** 2026-12-24
**Actual local executor:** Codex execution agent, acting under Cui Zhihao's
explicit instruction in this round. Cui Zhihao remains the project owner and
retains scientific responsibility. No Stage 3 work is recorded as a Liu
Yixiang submission.
**Collaboration record:** At Stage 3 execution and local completion, no
message, email, chat, or notification was sent to Liu Yixiang or the
instructor. No GitHub push, remote edit, Stage 4 formal submission, receipt
filing, final mock defense, or final external delivery was part of Stage 3.
The method baseline, task plan, nominal division, and 30% / 50% / 20%
proportions were not changed.

### GitHub upload record

After the Stage 3 local completion and verification, the user separately and
explicitly instructed the Stage 2–3 materials to be uploaded. The local Codex
execution agent committed the 113 files as commit `b5cd5b3`
(`Stage 2-3: integrate NMR data and final outputs`) and pushed `main` to
`origin/main`. The pre-commit regression runs were 5,777 Stage 3 checks with
0 failures and 880 Stage 2 checks with 0 failures. This upload did not contact
either collaborator, send an external message, submit the course work, begin
Stage 4, or upload large external ORCA files.

### Stage 3 deliverables

- Final assignments: `04_analysis/assignment_1H.csv` and
  `04_analysis/assignment_13C_stage3.csv`. The original
  `assignment_13C.csv` remains unchanged as Stage 2 evidence.
- Error and calibration tables: `04_analysis/mae.csv`,
  `04_analysis/linear_fit.csv`, and
  `04_analysis/final_shift_sensitivity.csv`.
- Final figures: `final_plot_1H.png`, `final_plot_13C.png`,
  `final_comparison_mae.png`, and `final_shift_sensitivity.png`.
- Reports: `05_report/final_draft_zh.docx`, `final_draft_ru.docx`, and their
  PDF exports.
- Defense: `06_defense/slides.pptx` and `slides_preview.pdf`.
- Reproduction and audit: `04_analysis/scripts/build_stage3_analysis.py`,
  `plot_stage3.py`, `verify_stage3.py`,
  `05_report/scripts/build_final_report.py`,
  `export_word_pdf.ps1`, `06_defense/scripts/build_slides.mjs`,
  `prepare_slide_assets.py`, `export_slides_pdf.ps1`,
  `04_analysis/stage3_protected_hashes.csv`, and
  `04_analysis/stage3_validation_report.md`.

### Primary numerical evidence

At the fixed B3LYP/def2-TZVP gas GIAO level with a same-level four-carbon and
twelve-hydrogen TMS average:

| Nucleus | n | Direct MAE, ppm | Max abs. deviation, ppm | Corrected MAE, ppm | LOO MAE, ppm |
|---|---:|---:|---:|---:|---:|
| 1H | 10 environments (16 H atoms) | 0.106767 | 0.187000 (H12, tentative) | 0.030467 | 0.038824 |
| 13C | 10 atoms | 4.840790 | 15.686400 (C1) | 2.893257 | 3.522392 |

The 1H fit is `a=31.65151062 ppm`, `b=-0.96735772`,
`R2=0.99480866`; the 13C fit is `a=177.99905495 ppm`,
`b=-1.00296368`, `R2=0.99285885`. After calibration, the 13C maximum
absolute deviation is still `11.935595 ppm` (C1). Calibration is sample-in and
is not an independent validation; the leave-one-out MAE is recorded separately.

The 1H numerical rank baseline is A/H13, B/H15, C/H14, D/H12, E/H17, F/H18,
G/H16, J/H19-H21, K/H25-H27, and L/H22-H24. SDBS supplies no atom-specific map,
multiplicity, or integration. F/G share the rounded position 1.370 ppm;
H16/H18 overlap, C8/C9 are a BMRB ambiguity-code-4 pair, and C10 remains
tentative in 1H. For 13C, C2, C5, C6, and C10 are supported by both BMRB and
calculation order; C1/C7 and C3/C4 are BMRB-unique but not calculation-confirmed;
C8/C9 remain unresolved.

The separate matched-level atomic sensitivity values are recorded in
`04_analysis/final_shift_sensitivity.csv`. In particular,
def2-TZVP -> pcSseg-2 changes 13C by mean/max
`1.733990/7.443000 ppm` (maximum C2) and 1H by
`0.023163/0.032900 ppm` (maximum H17). CPCM(chloroform) changes 13C by
`1.638720/8.239000 ppm` (maximum C2) and 1H by
`0.073312/0.182000 ppm` (maximum H25).

### Reproduction and validation record

The actual local commands are recorded in
`04_analysis/stage3_validation_report.md`. The final non-interactive command:

```text
python 04_analysis/scripts/verify_stage3.py
```

returned:

```text
Checks: 5777
Failures: 0
STAGE 3 AUDIT PASS
```

The verifier independently parsed all twelve full external ORCA outputs,
rebuilt matched TMS means and all sigma/delta values, recomputed all assignment
rows, 18 MAE rows, 18 linear fits, leave-one-out values, and 10 sensitivity
rows. It checked complete atom/group coverage, source-peak use, units, n,
confidence enums, empty values, and C8/C9/F-G caveats. It also verified all 259
stable Stage 1/Stage 2/midterm deliverable hashes; the Office lock file
`~$…docx` is excluded because the application deleted it and it is not a
deliverable. The unchanged task-plan SHA-256 is
`DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696`.

The Chinese report has 6 A4 pages and the Russian report 7 A4 pages. The
PowerPoint deck has 7 slides, 2 native tables, speaker notes on all 7 slides,
and a planned duration of 425 s. The finalizer reported zero package/layout
findings, all seven slide renders and all thirteen report pages were visually
reviewed, and the PDF text-bound/encoding checks passed.

## Stage 4 local preparation and verification

**Date:** 2026-12-25
**Actual local executor:** Codex execution agent under Cui Zhihao's explicit
instruction. Cui Zhihao retains project, scientific, attribution, language,
submission, and external-contact responsibility.
**Collaboration record:** No message, email, chat, or notification was sent;
no external review, two-person mock defense, formal submission, remote commit,
or push occurred. The original task plan, method baseline, nominal owners, and
30% / 50% / 20% shares were not changed.

Completed local deliverables:

- `00_admin/stage4_local_task_matrix.md` extracts original Tasks 4.1-4.5 and
  separates completed local preparation from personal, other-participant, and
  external-authorization gates.
- `04_analysis/stage4_consistency_audit.md`,
  `04_analysis/stage4_protected_hashes.csv`,
  `04_analysis/scripts/build_stage4_protected_hashes.py`, and
  `04_analysis/scripts/verify_stage4.py` record and verify the independent
  cross-check, preserved baseline, local corrections, and 2,913-check audit.
- `05_report/final_draft_zh_stage4_v1.docx` / `.pdf` (6 pages),
  `final_draft_ru_stage4_v1.docx` / `.pdf` (7 pages), and
  `final_draft_en_stage4_v1.docx` / `.pdf` (7 pages) are versioned reports;
  original Stage 3 files remain unchanged.
- `06_defense/slides_stage4_v1.pptx` and its 7-page PDF preview retain seven
  slides and two native tables. Slide 3 now labels matched-nucleus sensitivity
  as `mean |Δδ|`, not experimental MAE. Arial policy and package/layout checks
  have zero findings.
- `speaker_script_ru.md`, `speaker_script_zh_check.md`, and the native notes
  align seven verbatim script segments. Times are 35 + 55 + 65 + 65 + 75 + 75
  + 55 = 425 s (7:05); `qa_notes.md` initially contained 23 questions and now
  contains Q24 for the owner-confirmed independent-work/data-provenance
  statement (24 questions total).
- `review_comments.md` remains `PENDING`; `mock_defense_plan.md` is a plan, not
  a rehearsal record; `submission_checklist.md`, `submission_manifest.csv`, and
  `submission_hashes.csv` preserve open human gates.

Commands for the initial Stage 4 package were run from the repository root
with the bundled Python and
`PYTHONPATH=C:\Users\Cui Zhihao\QuantumChem\.pylibs`:

```text
python 04_analysis/scripts/verify_stage2.py
Checks: 880
Failures: 0
STAGE 2 AUDIT PASS

python 04_analysis/scripts/verify_stage3.py
Checks: 5777
Failures: 0
STAGE 3 AUDIT PASS

python 04_analysis/scripts/verify_stage4.py
Checks: 2913
Failures: 0
STAGE 4 AUDIT PASS
```

No ORCA job was rerun. All 21 rendered report/slide preview pages in that
initial package were visually inspected: no clipping, missing glyphs,
unintended overlap, or near-empty accidental page remained. The 274 protected
pre-Stage-4 tracked files matched their frozen hashes. Human confirmation,
Liu Yixiang's review, both participants' independent checks/rehearsal, and
formal submission remain pending.

### Subsequent owner wording decision and final local package

Later on 2026-12-25 Cui Zhihao explicitly instructed the agent that the final
report language set is Chinese, English, and Russian, one version each, and
delegated the remaining listed wording choices to the agent. The decision is
recorded in `00_admin/stage4_owner_decisions.md`. The agent therefore adopted
the evidence-based qualifications and contribution statement in Stage 4 v1,
added the 7-page English report, and revised the Chinese and Russian v1 header
and contribution paragraphs to distinguish this owner decision from external
review or submission. The original Stage 3 reports, PDFs, slides, and all
scientific tables/figures remain protected and unchanged. The previously
generated uncommitted v1 hashes were superseded by the final local hashes; no
earlier v1 artifact was externally distributed.

The same 2026-12-25 decision fixed the local wording on F/G overlap, C8/C9
ambiguity, tentative C10, C1/C7 and C3/C4 experimental uniqueness versus
unconfirmed calculated ordering, in-sample calibration versus independent
prediction, separate LOO reporting, and the three-language version choice.
Liu Yixiang's review, both participants' independent verification and real
rehearsal, instructor confirmation of the exact template/channel, formal
submission, external contact, and Git upload remain not done.

Final local verification after this decision is recorded below. The final
rendered-token audit covers 27 pages: Chinese report 6, English report 7,
Russian report 7, and slide preview 7. All were visually inspected; no
truncation, missing glyph, unintended overlap, or accidental near-empty page
was found.

```text
python 04_analysis/scripts/verify_stage2.py
Checks: 880
Failures: 0
STAGE 2 AUDIT PASS

python 04_analysis/scripts/verify_stage3.py
Checks: 5777
Failures: 0
STAGE 3 AUDIT PASS

python 04_analysis/scripts/verify_stage4.py
Checks: 3255
Failures: 0
STAGE 4 AUDIT PASS
```

The 34-row manifest and 33-file SHA-256 list are regenerated after the final
status edits. The 274 pre-Stage-4 protected files remain unchanged.

### Subsequent independent-work and data-provenance update

Later on 2026-12-25 Cui Zhihao explicitly confirmed that all current outputs
must identify the work as his independent work and state that, except for
explicitly cited public SDBS/BMRB and literature data, all project data, code,
calculations, and derived results came from him. He also confirmed that as of
that date his email had received no project-related code or calculation
results. This mailbox statement is recorded as the owner's confirmation; no
automated tool inspected the mailbox.

The agent added the standalone trilingual `DATA_PROVENANCE.md`, with the
public repository link, a provenance row on page 1 of all three reports, and a
visible provenance/email/GitHub declaration on every one of the seven slides.
README, owner decisions, contribution log, both speaker materials, Q24 in the
24-question bank, the checklist, manifest, hashes, and the Stage 4 verifier
were synchronized. No scientific value, method, calculation output, figure,
CSV, protected Stage 3 report, slide count, or 425-second script time changed.
All three revised reports and seven final slides were rendered and visually
inspected; the final Stage 4 audit is the 3,255-check / 0-failure result shown
above.

### Subsequent Stage 4 GitHub upload instruction

Later on 2026-12-25 Cui Zhihao explicitly instructed the Stage 4 package to be
uploaded to the public GitHub repository. This separate instruction authorizes
only the local commit and push of the verified Stage 4 package to
`origin/main`. It does not authorize contact with Liu Yixiang or the
instructor, external messages, formal course submission, or any fabricated
review/rehearsal record. The actual commit identifier and push outcome are
recorded after the Git operation succeeds.

After connectivity/DNS retries without any force push, the upload succeeded.
The support records, audit, scripts, 24-question bank, provenance statement,
and manifest/hashes were committed as
`bcef28499fc46fd7e50f885ca02d743f4bce18e2` and pushed to `origin/main`. The
three-language DOCX/PDF reports and final PPTX/PDF slides were committed as
`86b865091dfae37bb3dfe28f58ed459304be3944` and pushed to the same branch.
The successful push used HTTP/1.1 with an explicit GitHub address override;
GitHub reported fast-forward updates from `fde8569` to `bcef284`, then to
`86b8650`. No remote history was rewritten. This upload did not contact
anyone, send external messages, create a course-submission receipt, or mark
Liu Yixiang's review or either participant's rehearsal as completed.

## Stage 2 local completion and verification

**Date:** 2026-12-17
**Execution:** Cui Zhihao, independently on this computer
**Collaboration record:** No contact, email, chat, or notification was sent to
Liu Yixiang. No work in this section is recorded as a Liu Yixiang submission.
No GitHub push or other remote change was made. Nominal owners, task shares,
method settings, and the Word task plan were not changed.

Completed deliverables:

- Stage 2A experimental tables and notes:
  `03_experiment/exp_1H.csv` (10 SDBS-4329 assigned entries),
  `sdbs_1H_raw_peaks.csv` (28 raw SDBS rows), `exp_13C.csv` (10 BMRB
  bmse001230 rows), `refs.md`, and `numbering_check.md`.
- Stage 2B calculations and summaries:
  `02_calcs/pbe0/`, `02_calcs/tpssh/`, and `02_calcs/cpcm/`, plus
  `04_analysis/functional.csv` (78 rows) and `04_analysis/solvent.csv`
  (52 rows). Conditional task 2B.4 is N/A because every required job completed
  at `def2-TZVP`.
- Stage 2C analysis: `04_analysis/assignment_13C.csv` (10 rows),
  `04_analysis/plot_13C.png`, and `05_report/section_2C.md`.
- Evidence: six small job directories under the three method folders, two smoke
  directories under `02_calcs/test/stage2_smoke/`, `02_calcs/stage2_evidence.csv`,
  `02_calcs/test/stage2_smoke/task_evidence.csv`, and eight new rows in
  `02_calcs/EXTERNAL_DATA.md`.

Key calculated values:

| Model | Matched 13C TMS mean / ppm | Matched 1H TMS mean / ppm | Camphor energy / Ha | Camphor SCF cycles | Camphor / TMS wall / s |
|---|---:|---:|---:|---:|---:|
| PBE0/def2-TZVP gas | 186.280000 | 31.431500 | -465.543294080976 | 10 | 42.208 / 15.209 |
| TPSSh/def2-TZVP gas | 185.966750 | 31.658917 | -466.126678314034 | 10 | 53.488 / 16.570 |
| B3LYP/def2-TZVP CPCM(chloroform) | 182.570750 | 31.577000 | -465.795363898703 | 10 | 55.308 / 14.282 |

All six production jobs used ORCA
`Program Version 6.1.1  -  RELEASE   -`, returned code 0, ended with
`ORCA TERMINATED NORMALLY`, produced 27 camphor / 17 TMS shielding rows, and
had zero-byte `.err`. Actual output checks confirm `def2-TZVP`, GIAO,
PBE/PBE or TPSS/TPSS or B88/LYP as appropriate, gas phase for PBE0/TPSSh, and
`CPCM SOLVATION MODEL` / `CHLOROFORM` for the solvent jobs. Each TMS reference was
recomputed at the same functional, basis, phase/solvent, and fixed geometry;
the four carbon and twelve hydrogen shieldings were averaged separately.

Reproducible verification:

```text
python 04_analysis/scripts/build_stage2_tables.py
python 04_analysis/scripts/build_assignment_13C.py
python 04_analysis/scripts/plot_assignment_13C.py
python 04_analysis/scripts/verify_stage2.py
```

The independent Stage 2 verifier made **880 checks with 0 failures**. It checked
all six production jobs and two smoke jobs against the original full outputs,
the 10-carbon/16-hydrogen camphor domain, the 4-carbon/12-hydrogen TMS domain,
sigma and delta values in every summary row, energy/SCF/wall evidence, hashes,
empty stderr, fixed geometries, experimental row domains, assignment
deviations, evidence paths, and the PNG signature.

Two scientific limits remain explicit:

1. The official SDBS endpoint timed out on 2026-12-17. Its 1H numeric table was
   transcribed from an accessible mirror, while its mirrored 13C page supplied
   only an image. No SDBS 13C peak positions were digitized or invented.
   `exp_13C.csv` therefore uses the traceable BMRB CDCl3/500 MHz dataset alone;
   the SDBS and BMRB datasets were not merged.
2. BMRB ambiguity code 4 keeps project C8/C9 unresolved as a pair. The
   B3LYP/def2-TZVP gas calculation also exchanges adjacent ranks for C1/C7 and
   C3/C4, and its C1 deviation is +15.6864 ppm. `assignment_13C.csv` preserves
   the experimental mapping rather than relabeling atoms to improve the plot.

### Stage 2 independent recheck

On 2026-12-17 the six Stage 2 production outputs and two smoke outputs were
re-read from the external full outputs, without relying on the generated
summary values. All energies, SCF counts, shieldings, timing records, input and
output hashes, fixed-geometry checks, matched TMS means, sigma values, deltas,
functional rows, solvent rows, and 13C assignment deviations reproduced. The
eight rows in `02_calcs/EXTERNAL_DATA.md` matched the full output hashes.
The exact input `geometry.xyz` files matched the fixed Stage 1 references. The
evidence copies named `final_geometry.xyz` were reconstructed from ORCA's
printed Cartesian block, which is rounded to eight decimal places; their
largest coordinate difference from the exact input is below `5.0e-7` Angstrom,
and no production job requested a geometry optimization. The outputs also
confirm ORCA's default RIJCOSX treatment for both SCF and GIAO, the same default
present in the Stage 1 NMR outputs; no new RI keyword was introduced.

The BMRB `bmse001230` NMR-STAR file was downloaded again at review time
(SHA-256 `5F44E6BD41798621436A133DC13FBD9987FB6413D99E65A7B7D05BCA3FF6C00A`).
Its ten 13C shifts, CDCl3/500 MHz/298 K/TMS conditions, ambiguity codes, proton
ambiguities, and heavy-atom connectivity again matched the repository tables.
The complete heavy-atom graph has exactly two automorphisms: identity and the
exchange of the two methyl carbons BMRB C1/C2 mapped to project C8/C9. The
official SDBS endpoint still timed out, so no source value or source choice was
changed.

The recheck corrected two presentation/evidence issues without changing any
calculated shielding, TMS mean, delta, energy, timing, or assignment value.
The expanded 13C inset axes were increased from 62 to 66 ppm so the C1 point
and label are fully visible. The evidence `warnings` columns now record ORCA's
standard automatic `Def2/J` auxiliary-basis notice for all eight Stage 2 jobs
and the normal TPSSh meta-GGA GIAO `tau = Dobson` note. The method READMEs now
distinguish ORCA total time from the process wall time used in the tables.

After regeneration, the SHA-256 values of `functional.csv`, `solvent.csv`,
`assignment_13C.csv`, and all three method `summary.csv` files were unchanged.
Only the evidence CSV files and `plot_13C.png` changed, together with their
scripts and documentation. The Stage 2 verifier now makes 880 checks with
0 failures.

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
| 2026-12-25 | `05_report/final_draft_zh_stage4_v1.docx` / `.pdf` | Stage 4 v1 | Versioned copy of the preserved Stage 3 Chinese report; updates Stage 2–3 upload/Stage 4 baseline and Stage 4 archive index, then records the owner's three-language/v1 decision and evidence-based contribution wording | Owner-approved local final wording; 6 pages; science and conclusions unchanged; external review and formal submission pending | Source clone recorded in `05_report/scripts/build_stage4_report_versions.py`; `00_admin/stage4_owner_decisions.md`; hash in `06_defense/submission_hashes.csv` |
| 2026-12-25 | `05_report/final_draft_ru_stage4_v1.docx` / `.pdf` | Stage 4 v1 | Versioned copy of the preserved Stage 3 Russian report; updates Stage 2–3 upload/Stage 4 baseline and Stage 4 archive index, then records the owner's three-language/v1 decision and evidence-based contribution wording | Owner-approved local final wording; 7 pages; science and conclusions unchanged; external review and formal submission pending | Source clone recorded in `05_report/scripts/build_stage4_report_versions.py`; `00_admin/stage4_owner_decisions.md`; hash in `06_defense/submission_hashes.csv` |
| 2026-12-25 | `05_report/final_draft_en_stage4_v1.docx` / `.pdf` | Stage 4 v1 | English version cloned from the same report structure and protected Stage 3 evidence; all 7 tables, figures, numbers, qualifications, references, contribution statement, and archive index translated/retained | Owner-approved local final wording; 7 pages; external review and formal submission pending | `05_report/scripts/build_stage4_report_versions.py`; `00_admin/stage4_owner_decisions.md`; hash in `06_defense/submission_hashes.csv` |
| 2026-12-25 | `06_defense/slides_stage4_v1.pptx` / `slides_preview_stage4_v1.pdf` | Stage 4 v1 | Preserves the seven-slide design; changes matched-nucleus “MAE” labels on slide 3 to `mean |Δδ|`, updates the date/source reference, and appends the exact per-slide Russian script to native speaker notes | Owner-adopted local v1 deck; Artifact Tool finalizer 0 package/layout findings; rehearsal/review/submission pending | `06_defense/scripts/build_slides_stage4_v1.mjs`; `speaker_script_ru.md`; hash in `06_defense/submission_hashes.csv` |

## Stage 0 external confirmations / Внешние подтверждения этапа 0

This table is separate from task status. Use `Recorded` only when a concrete
record exists; otherwise keep `Pending`.

| Item | Responsible | Status | Evidence |
|---|---|---|---|
| Liu Yixiang has read the Stage 0 documents | Liu Yixiang | Pending | Written confirmation by email |
| Liu Yixiang's fixed sender email address | Liu Yixiang | Pending | Written confirmation; record in `submissions/liu/` |
| Instructor confirms exact template/channel (owner fixed the local zh/en/ru set) | Cui Zhihao | Pending | Course sheet fixes structure and page limits; owner decision is recorded in `stage4_owner_decisions.md`, while instructor template/channel confirmation is not recorded |
| Instructor's grading principle: actual contribution | Cui Zhihao | Recorded (owner) | Owner record, 2026-11-29; no written confirmation in this repository |
| Corrected task plan v1.3 resent to Liu Yixiang and the instructor | Cui Zhihao | Pending | Word v1.3 prepared and stored; no resend record yet |

## Email submission evidence

For each Liu Yixiang submission, record:

- original `.eml` path;
- attachment names;
- SHA-256 file path;
- commit hash;
- short description of the content.

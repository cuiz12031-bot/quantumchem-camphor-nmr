# Project Charter / Паспорт проекта

**Status:** Draft v1.0, Stage 0 confirmation pending  
**Project:** 10. NMR spectrum of an organic molecule: 1H and 13C chemical shifts and signal assignment  
**Course:** Quantum-chemical methods for describing properties of molecular and crystalline systems

## Identification

| Field | Value |
|---|---|
| Molecule | Camphor, C10H16O, 11 heavy atoms, one conformer |
| Preferred structure | Natural (1R,4R)-(+)-camphor |
| Participants | Cui Zhihao (Цуй Чжихао); Liu Yixiang (Лю Исян) |
| Instructor | Собалев Сергей Александрович |
| Repository | <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr> (public, read-only for visitors) |
| Repository owner | Cui Zhihao (Цуй Чжихао), full write and administration control |
| Submission email | <cuiz12031@gmail.com> |

## Research question

How accurately does DFT predict 1H and 13C chemical shifts for camphor, and can
the calculated shifts unambiguously assign the experimental SDBS spectrum?

## Scope

The project covers:

- one camphor conformer;
- B3LYP-D3/def2-SVP geometry optimization and frequency calculation;
- TMS reference at the same level;
- GIAO shielding calculations at B3LYP/def2-TZVP;
- basis-set convergence: def2-SVP, def2-TZVP, pcSseg-2;
- functional comparison: B3LYP, PBE0, TPSSh;
- CPCM(chloroform) solvent calculation;
- comparison with SDBS 1H/13C data in CDCl3;
- MAE, maximum deviation, linear correction, and final signal assignment.

Out of scope: relativistic effects, full vibrational averaging, 2D NMR
experiments, and conformer search beyond the single camphor conformer.

## Deliverables

- Final report, 6–10 pages, with Computational details, convergence table,
  results, comparison, conclusions, contribution statement, and appendix.
- Intermediate report, 1–2 pages, after Stages 1–3 are partially complete.
- Defense: 7–8 minutes, 6–8 slides, questions to each participant.
- This repository: inputs, scripts, small data tables, figures, report, and
  original submission evidence.

## Work breakdown

| Part | Owner | Share | Content |
|---|---|---:|---|
| Stage 0 | Cui Zhihao | — | Repository, project charter, method baseline, contribution log, task plan; Liu confirms in writing |
| Stage 1 | Cui Zhihao | 30% | Structure, B3LYP-D3/def2-SVP optimization and frequencies, TMS, B3LYP/def2-TZVP NMR, first basis check |
| Stage 2A | Liu Yixiang | 10% | SDBS 1H/13C data, literature, numbering check |
| Stage 2B | Liu Yixiang | 20% | PBE0, TPSSh, CPCM, TMS for those calculations |
| Stage 2C | Liu Yixiang | 20% | 13C assignment, 13C plot, report sections |
| Stage 3 | Cui Zhihao | 20% | 1H assignment, MAE, linear correction, final report and slides |
| Stage 4 | Both | — | Cross-check, mock defense, submission |

Stage 0 is owned by Cui Zhihao; Liu Yixiang confirms the Stage 0 documents but
does not perform Stage 0 tasks. Stages 1 and 3 are structured for end-to-end
Codex execution, with Cui Zhihao responsible for final scientific checks. Liu
Yixiang's Stage 2A-2C work is completed and submitted by him personally.

The instructor has confirmed that grading will consider each participant's
actual contribution. The contribution record must match the files actually
submitted.

## Evidence and data rules

- The GitHub repository replaces the shared folder and is the official uploaded
  record. Only Cui Zhihao can modify it; Liu Yixiang has read-only access.
- Liu Yixiang submits each completed task from his fixed email address to
  `cuiz12031@gmail.com`.
- The original `.eml`, attachments, and `SHA256SUMS.txt` are stored under
  `submissions/liu/`.
- Original files are not edited. Analysis is stored separately.
- Large ORCA outputs are stored externally and indexed in
  `02_calcs/EXTERNAL_DATA.md`.
- Commit history and tags are part of the provenance record.

## Stage 0 acceptance

Stage 0 is complete when:

- this charter exists;
- `README.md` and the directory structure exist;
- `method_baseline.md` exists and Liu Yixiang has reviewed it;
- `contribution_log.md` exists with Stage 0 rows;
- both participants can access the repository or the read-only link;
- Liu Yixiang confirms in writing that he has read the Stage 0 documents.

## Open items

- Liu Yixiang's written confirmation of the Stage 0 documents.
- Confirm report language and template with the instructor.
- Confirm the exact SDBS records and solvent conditions before analysis.

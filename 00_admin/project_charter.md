# Project Charter / Паспорт проекта

**Status:** v1.3 — owner-side Stage 0 record complete; external confirmations pending
**Prepared / updated:** 2026-11-29
**Owner / maintainer:** Cui Zhihao (Цуй Чжихао)
**Project:** 10. NMR spectrum of an organic molecule: 1H and 13C chemical shifts and signal assignment
**Course:** Quantum-chemical methods for describing properties of molecular and crystalline systems

## Identification

| Field | Value |
|---|---|
| Project topic | 10. NMR spectrum of an organic molecule |
| Molecule | Camphor, C10H16O, 11 heavy atoms, one conformer |
| Working stereoisomer | Natural (1R,4R)-(+)-camphor; verify against the SDBS record in Stage 2A |
| Molecule confirmation | Confirmed with the instructor (owner record, 2026-11-29) |
| Grading principle | Instructor confirmed that each participant is graded on actual contribution (owner record, 2026-11-29; no written confirmation is stored in this repository) |
| Participants | Cui Zhihao (Цуй Чжихао); Liu Yixiang (Лю Исян) |
| Instructor | Собалев Сергей Александрович |
| Repository | <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr> (public, read-only for visitors) |
| Repository owner | Cui Zhihao (Цуй Чжихао), full write and administration control |
| Submission email | <cuiz12031@gmail.com> |

## Requirements source / Источник требований

| Item | Value |
|---|---|
| Course project sheet | `Проекты_пошаговые_планы.pdf`, 7 pages, Part 1 and Topic 10 |
| Task plan for the group | `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx`, v1.3 (2026-12-04); 2B.4 marked conditional with a notes page; Russian aligned with Chinese; Liu checks and comments only; task shares unchanged; resend pending; SHA-256 `DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696` |
| Repository | <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr> |
| Supersession rule | If this charter conflicts with the course sheet, the course sheet prevails |

The course sheet fixes the final report at 6–10 pages, the intermediate report
at 1–2 pages, and the defense at 7–8 minutes with 6–8 slides. It also requires
a numbered structure, 1H/13C assignment tables, a calculated-vs-experimental
plot, a method/basis–MAE table, a solvent comparison, and a justified final
assignment.

课程文件规定最终报告 6–10 页、中间报告 1–2 页、答辩 7–8 分钟/6–8 张幻灯片；
主题 10 还要求编号结构、1H/13C 归属表、计算-实验对比图、方法/基组–MAE 表、
溶剂比较和最终归属理由。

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

- Final report: PDF, 6–10 pages, with the question, Computational details,
  convergence table, results, comparison/discussion, conclusions, contribution
  statement, and an appendix with inputs and scripts.
- Intermediate report: 1–2 pages after the first three steps and the first main
  result; include the convergence table, the first result, remaining work, and a
  time estimate.
- Defense: 7–8 minutes, 6–8 slides; both participants answer questions.
- Report language and exact template: to be confirmed with the instructor; the
  course sheet already fixes the section structure and page limits.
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

## Stage 0 acceptance / Приёмка этапа 0

Stage 0 has two separate layers: owner-side deliverables and external
confirmations. Do not mark an external confirmation as complete without a
record.

Owner-side work is complete when:

- this charter, `README.md`, the directory tree, `method_baseline.md`, and
  `contribution_log.md` exist;
- the task plan is stored in `00_admin/`;
- the repository is public, visitors have read-only access, and the owner has
  full control;
- `00_admin/stage0_status.md` records the verified facts and evidence.

External confirmations, which are not owner deliverables:

- Liu Yixiang confirms in writing that he has read the Stage 0 documents;
- Liu Yixiang confirms his fixed sender email address;
- the instructor confirms the report language and exact template (the course
  sheet already fixes the structure and page limits).

As of 2026-12-04, the owner-side file work is complete; the corrected task plan
v1.3 still has to be resent, and the external confirmations are pending. If a
confirmation is missing, `contribution_log.md` records it as pending and the
owner decides whether to proceed.

截至 2026-12-04，崔智豪负责的阶段 0 文件与仓库工作已完成；任务清单 v1.3 仍需
重新发送，外部确认仍待完成。缺少确认时，在 `contribution_log.md` 中记为 pending，
由崔智豪决定是否继续。

## Stage 0 evidence / Доказательства этапа 0

- `00_admin/stage0_status.md` — verified facts, file hashes, and pending items.
- GitHub `main` commit `972a74d` (2026-12-03) — public repository state after
  the Stage 0 synchronization; the earlier commit `0ee6f29` (2026-11-26)
  remains in history.
- Course sheet SHA-256:
  `002E5F092E447654464E38F96DD8EC7C83D3FE67494BAF0868755226F9F14E7B`.
- Task plan SHA-256 (v1.3):
  `DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696`.

## Open items / Открытые вопросы

- Liu Yixiang's written confirmation that he has read the Stage 0 documents.
- Liu Yixiang's fixed sender email address; the recipient is
  `cuiz12031@gmail.com`.
- Instructor confirmation of the report language and exact template; the course
  sheet already fixes the structure and page limits.
- `main` branch protection is enabled: force pushes and deletion are blocked,
  while the owner can still upload normally. The collaborator check shows only
  the owner, with no outside collaborators or pending invitations.
- The corrected task plan v1.3 is prepared and stored in the repository; it
  still has to be resent to Liu Yixiang and the instructor.
- Verify that natural (1R,4R)-(+)-camphor matches the SDBS record and solvent
  used in Stage 2A.
- Confirm the exact SDBS record and spectrometer frequency in Stage 2A.

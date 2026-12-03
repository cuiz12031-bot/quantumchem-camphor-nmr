# Stage 0 Status / Статус этапа 0

**Status / Статус:** owner-side work complete locally; remote upload and external confirmations pending
**Audit / Проверка:** 2026-11-29, rechecked 2026-12-03
**Owner / Владелец:** Cui Zhihao (Цуй Чжихао)
**Repository / Репозиторий:** <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr>
**Branch / Ветка:** `main`
**Remote commit at last check / Последний commit:** `0ee6f29649e22ec9edc2da56a67ca5539c042141` (2026-11-26)

This file separates three different things: what exists locally, what has been
published to GitHub, and what still needs another person's confirmation. Do not
merge these categories.

本文件把三件事分开记录：本地已经存在什么、GitHub 上已经发布什么、以及还需要
别人确认什么。不要把这三类混在一起。

## 1. Stage 0 tasks / Задачи этапа 0

| ID | Task | Owner | Local status | Evidence / remaining |
|---|---|---|---|---|
| 0.1 | Confirm project, molecule, report format, grading principle | Cui Zhihao | Owner complete | Topic 10 and camphor confirmed with the instructor (owner record, 2026-11-29); grading by actual contribution recorded; course sheet fixes 6–10 pages, 1–2-page intermediate report, 7–8-minute defense; report language and exact template still pending |
| 0.2 | Create repository structure, templates, and naming rules | Cui Zhihao | Owner complete | Public repository exists; 52 local project files at audit; eight folders and templates present; naming rules in `README.md` and the task plan |
| 0.3 | Write method baseline | Cui Zhihao | Owner complete | `00_admin/method_baseline.md`; ORCA 6.1.1, ASE 3.29.0, Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1 verified; Liu review pending |
| 0.4 | Create contribution log | Cui Zhihao | Owner complete | `00_admin/contribution_log.md`; Stage 0 rows and external-confirmation table added |

## 2. What is complete / Что уже сделано

- The local repository scaffold is complete: `00_admin`, `01_structure`,
  `02_calcs`, `03_experiment`, `04_analysis`, `05_report`, `06_defense`, and
  `submissions`.
- The public GitHub repository exists, its default branch is `main`, and
  visitors have read-only access through the public link.
- The bilingual task plan is prepared and stored in
  `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx`.
- The course requirements for the report, intermediate report, defense, and
  Topic 10 content are recorded in `README.md` and `project_charter.md`.
- The method baseline is fixed for Stage 1, with verified software versions and
  a change-control rule.
- The contribution log records Stage 0 ownership, deliverables, and the
  distinction between owner work and external confirmation.
- The local and remote trees were compared file by file on 2026-11-29: 44 files
  were identical, 8 files had local revisions not yet uploaded, and the remote
  contained one extra `_upload_placeholder.txt`.

## 3. What is not complete / Что ещё не сделано

### 3.1 Remote publication is behind local

The GitHub `main` branch is still at commit `0ee6f29` from 2026-11-26. The
following locally revised files have not been uploaded:

- `README.md`
- `HOW_TO_UPLOAD.md`
- `00_admin/README.md`
- `00_admin/project_charter.md`
- `00_admin/method_baseline.md`
- `00_admin/contribution_log.md`
- `00_admin/github_owner_checklist.md`
- `submissions/liu/README.md`

This `stage0_status.md` is also new and not uploaded. The repository is therefore
not yet a complete public record of the Stage 0 audit.

### 3.2 External confirmations are pending

- Liu Yixiang has not yet confirmed in writing that he has read the Stage 0
  documents.
- Liu Yixiang's fixed sender email address is not yet recorded.
- The instructor's confirmation of the report language and exact template is
  not yet recorded; the course sheet already fixes the structure and page limits.

### 3.3 GitHub settings were not verifiable without login

The public API confirms that the repository is public and uses `main`, but it
does not expose the collaborator list or branch-protection settings. The
authenticated settings page returned a sign-in page in the available browser
session. These checks remain:

- `Settings → Collaborators`: confirm Liu Yixiang is not a collaborator.
- `Settings → Rules` or `Settings → Branches`: confirm `main` is protected
  against force pushes and deletion.
- Open the repository in a private window and confirm a visitor can view and
  download but cannot edit.

### 3.4 A wording issue in the Word task plan

Section 3.1 of the Word task plan currently says that the structure, numbering,
and ORCA/ASE test have already been confirmed. They have not. The section reads
like a pre-calculation checklist but is written as a statement of completed
checks. Decide whether to reissue the Word file with those lines rewritten as
required checks.

### 3.5 Stage 1 has not started

No camphor structure, numbering figure, ORCA input, optimization, frequency,
TMS, GIAO NMR, basis-convergence run, or Stage 1 handover exists yet. The
contribution log correctly marks Stage 1 tasks as `Not started`.

## 4. Verified environment / Проверенная среда

| Item | Value |
|---|---|
| ORCA | 6.1.1, `C:/ORCA_6.1.1/orca.exe` |
| ORCA registry evidence | `DisplayName = ORCA 6.1.1`, `DisplayVersion = 6.1.1` |
| Python | 3.12.14 |
| ASE | 3.29.0 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| ORCA smoke test | Not run; Stage 1 task 1.2 |

## 5. File hashes at this audit / Хеши файлов

SHA-256 values are uppercase. They identify the exact local versions that must
be uploaded.

| File | Bytes | SHA-256 |
|---|---:|---|
| `README.md` | 11476 | `F1F03A47FE45C07AEEC7B787589B9F8D843DC2AF04CD93A3DA88298308A40FCE` |
| `00_admin/project_charter.md` | 8220 | `A608838171D9C97585E297E728F12743516AB8EAB8A84AD81FEA9BC241678AAD` |
| `00_admin/method_baseline.md` | 5032 | `C53AB7ED712C9C0816CEBFC1027F6A3819C8D982FB85F9A902BAA62A923BC17B` |
| `00_admin/contribution_log.md` | 5290 | `4BF3AFBEB3DC799DDD20C8C32D3F8D257BA4CFC4C65447672AD3123FB86757D7` |
| `00_admin/README.md` | 947 | `9CBD87873DECEB5681A5B49FA16C02DD15F7001B28BAF55F1E6CBB2ABB7AB44C` |
| `00_admin/github_owner_checklist.md` | 3702 | `E8CB310A62B1A7B3B9520BD6B5663B3E01B0CF99A0930C340421E05AAE1DB9FC` |
| `HOW_TO_UPLOAD.md` | 4732 | `534114768F45459CF34B66552508B00CAE28D0AD4628E9EAAF49ABEDA7A95DF5` |
| `submissions/liu/README.md` | 1347 | `5AFA1146DDD1F5DD476237354BA49C551179D09BEC6ED4D7B60875B6D9A6B379` |
| `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` | 78561 | `64E86A4D61B5C53F7E16EF921FF1C76C81A76B00C28BE6E6AF18885D79826CE6` |
| Course sheet `Проекты_пошаговые_планы.pdf` (outside repo) | 202942 | `002E5F092E447654464E38F96DD8EC7C83D3FE67494BAF0868755226F9F14E7B` |

## 6. Pending owner decisions / Решения владельца

1. Upload the eight revised files and this `stage0_status.md` to GitHub, or
   provide a GitHub token/authorization for a command-line push.
2. Log in to GitHub and verify the collaborator list and branch protection.
3. Obtain Liu Yixiang's written confirmation and fixed sender email address.
4. Confirm the report language and exact template with the instructor.
5. Decide whether to reissue the Word task plan with section 3.1 rewritten.
6. Confirm that natural (1R,4R)-(+)-camphor matches the SDBS record and solvent
   used in Stage 2A.
7. Start Stage 1 after the above items that affect the handover are settled.

## 7. What is not claimed / Что не утверждается

- No ORCA production calculation has been run.
- No camphor geometry, stereochemistry, numbering, or frequency result has been
  verified.
- No Liu Yixiang review or submission exists.
- No instructor written acceptance or signature exists.
- No report language or exact template has been confirmed.
- No GitHub collaborator or branch-protection check has been completed.

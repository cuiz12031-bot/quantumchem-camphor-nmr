# Stage 0 Status / Статус этапа 0

**Status / Статус:** owner-side file work complete; remote synchronized; task plan v1.1 prepared; resend and external confirmations pending
**Audit / Проверка:** 2026-11-29, rechecked and updated 2026-12-03
**Owner / Владелец:** Cui Zhihao (Цуй Чжихао)
**Repository / Репозиторий:** <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr>
**Branch / Ветка:** `main`
**Remote synchronization / Синхронизация:** `main`, 2026-12-03; audit commit `972a74d`, followed by documentation/hash commits, including Word task plan v1.1

This file separates three different things: what exists locally, what has been
published to GitHub, and what still needs another person's confirmation. Do not
merge these categories.

本文件把三件事分开记录：本地已经存在什么、GitHub 上已经发布什么、以及还需要
别人确认什么。不要把这三类混在一起。

## 1. Stage 0 tasks / Задачи этапа 0

| ID | Task | Owner | Local status | Evidence / remaining |
|---|---|---|---|---|
| 0.1 | Confirm project, molecule, report format, grading principle | Cui Zhihao | Owner complete | Topic 10 and camphor confirmed with the instructor (owner record, 2026-11-29); grading by actual contribution recorded; course sheet fixes 6–10 pages, 1–2-page intermediate report, 7–8-minute defense; report language and exact template still pending |
| 0.2 | Create repository structure, templates, and naming rules | Cui Zhihao | Owner complete | Public repository exists; 54 tracked project files after this audit; eight folders and templates present; naming rules in `README.md` and the task plan |
| 0.3 | Write method baseline | Cui Zhihao | Owner complete | `00_admin/method_baseline.md`; ORCA 6.1.1, ASE 3.29.0, Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1 verified; Liu review pending |
| 0.4 | Create contribution log | Cui Zhihao | Owner complete | `00_admin/contribution_log.md`; Stage 0 rows and external-confirmation table added |

## 2. What is complete / Что уже сделано

- The local repository scaffold is complete: `00_admin`, `01_structure`,
  `02_calcs`, `03_experiment`, `04_analysis`, `05_report`, `06_defense`, and
  `submissions`.
- The public GitHub repository exists, its default branch is `main`, and
  visitors have read-only access through the public link.
- The GitHub collaborator API shows exactly one collaborator, the owner
  `cuiz12031-bot`; there are no outside collaborators and no pending
  invitations. Liu Yixiang has no write access.
- `main` branch protection is enabled: force pushes and branch deletion are
  blocked; administrators are not forced to use pull requests, so the owner can
  still upload normally.
- The bilingual task plan v1.1 (2026-12-03) is prepared and stored in
  `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx`. It corrects only the wording of
  section 3.1, turning completed-check statements into required pre-calculation
  checks. A note in the document states that task ownership and the
  30% / 50% / 20% shares are unchanged. The corrected file has not yet been
  resent to Liu Yixiang or the instructor.
- The course requirements for the report, intermediate report, defense, and
  Topic 10 content are recorded in `README.md` and `project_charter.md`.
- The method baseline is fixed for Stage 1, with verified software versions and
  a change-control rule.
- The contribution log records Stage 0 ownership, deliverables, and the
  distinction between owner work and external confirmation.
- The administrative files and Word task plan v1.1 were uploaded to GitHub on
  2026-12-03; Git history records the exact commit hashes. Local and remote
  trees match at the latest `main` after that update.

## 3. What remains / Что ещё не сделано

### 3.1 External confirmations are pending

- Liu Yixiang has not yet confirmed in writing that he has read the Stage 0
  documents.
- Liu Yixiang's fixed sender email address is not yet recorded.
- The instructor's confirmation of the report language and exact template is
  not yet recorded; the course sheet already fixes the structure and page limits.

### 3.2 Optional read-only check remains

The collaborator and branch-protection checks passed. One optional check
remains: open the repository in a private window and confirm that a visitor can
view and download but cannot edit. GitHub's public-repository permission model
already makes visitor access read-only.

### 3.3 Task plan v1.1 is prepared; resend pending

Section 3.1 of the Word task plan previously described pre-calculation checks
as if they had already been completed. This is corrected in v1.1: the structure,
stereochemistry, and atom numbering must be confirmed before calculations, and
the ORCA/ASE test calculation must be completed and timed before production
calculations. A gray note records that only the section 3.1 wording changed;
task ownership and the 30% / 50% / 20% shares are unchanged. The corrected file
is stored in the repository, but it has not yet been resent to Liu Yixiang or
the instructor.

### 3.4 Stage 1 has not started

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

SHA-256 values are uppercase. They identify the synchronized versions on `main`
after the 2026-12-03 status update.

| File | Bytes | SHA-256 |
|---|---:|---|
| `README.md` | 11989 | `49C12ADFD4FF22F1C8BA9777319F0D10884BAEFA81B332B0EF8C0DBDE0C83679` |
| `00_admin/project_charter.md` | 8698 | `BF292F9FF912E932262A487ACBB3824D5691BA2D50D5DD2E306F5CBA34D34EFD` |
| `00_admin/method_baseline.md` | 5026 | `AD450176D34C058D4045BD57F1E745D7FDDE29AA90683FA417AD8406C88B66BF` |
| `00_admin/contribution_log.md` | 6092 | `5D0EAD459A60C57CBB4625BD54B3B201726BC075E7785A35CED07D0153996634` |
| `00_admin/README.md` | 1024 | `DB9421CE2FB64734BD2A24AF211C9BEC18075ECD70CB382218082A71AD56ABCB` |
| `00_admin/github_owner_checklist.md` | 3870 | `E5B51D413383025764A9F8D5210EE4A4C77E4B45E6A5F2FF554F141F90A05743` |
| `HOW_TO_UPLOAD.md` | 4990 | `A5D5EEFBF2AE5E7E27C8CE39E582BC77BE499170CBF92F234A6308F097F7CC9A` |
| `submissions/liu/README.md` | 1347 | `5AFA1146DDD1F5DD476237354BA49C551179D09BEC6ED4D7B60875B6D9A6B379` |
| `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` | 57719 | `4701DD1D3A1668B836284BEBA197676E8074C75C899E9EA4A74A995D34CC919B` |
| Course sheet `Проекты_пошаговые_планы.pdf` (outside repo) | 202942 | `002E5F092E447654464E38F96DD8EC7C83D3FE67494BAF0868755226F9F14E7B` |

## 6. Pending actions and decisions / Ожидаемые действия и решения

1. Resend the corrected task plan v1.1 to Liu Yixiang and the instructor.
2. Optionally run the private-window read-only check.
3. Obtain Liu Yixiang's written confirmation and fixed sender email address.
4. Confirm the report language and exact template with the instructor.
5. Confirm that natural (1R,4R)-(+)-camphor matches the SDBS record and solvent
   used in Stage 2A.
6. Start Stage 1 after the above items that affect the handover are settled.

## 7. What is not claimed / Что не утверждается

- No ORCA production calculation has been run.
- No camphor geometry, stereochemistry, numbering, or frequency result has been
  verified.
- No Liu Yixiang review or submission exists.
- No instructor written acceptance or signature exists.
- No report language or exact template has been confirmed.
- Branch protection is enabled; no force pushes or deletions are allowed.

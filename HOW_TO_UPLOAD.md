# How to upload this folder to GitHub / 如何上传到 GitHub

This folder is already prepared as a clean repository. Upload only
`C:\Users\Cui Zhihao\QuantumChem\github\QuantumChem`, not the parent folder
`C:\Users\Cui Zhihao\QuantumChem`, because the parent contains large ORCA files
that must not enter Git.

**Current state / 当前状态:** Initial publication was completed on 2026-11-26.
The Stage 0 audit, administrative updates, and Word task plan v1.1 were
synchronized on 2026-12-03; Git history records the exact commits. The
repository is public and contains the project scaffold. The instructions below
are kept as a record and for later updates.

**当前状态：** 初次发布已于 2026-11-26 完成；阶段 0 审计、管理文档更新和
Word 任务清单 v1.1 已于 2026-12-03 同步；具体提交见 Git 历史。仓库公开并包含
项目骨架。以下步骤保留作为记录和后续更新说明。

## Option A: pure web browser, no software

Use Microsoft Edge or Google Chrome. GitHub's web upload supports dragging
folders and preserves their internal paths.

### 1. Open the existing remote repository

1. Open <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr>.
2. Confirm that the repository is public and that you are signed in as the owner.
3. Do not create another repository. Upload this prepared folder into the
   existing repository.
4. Do not add a website README, `.gitignore`, or license; this local folder
   already contains them and another copy would cause a conflict.

### 2. Prepare the local folder

1. Open `C:\Users\Cui Zhihao\QuantumChem\github\QuantumChem` in File Explorer.
2. The files `.gitattributes` and `.gitignore` are visible in File Explorer;
   they are ordinary files whose names begin with a dot.
3. Select the eight folders and six root files (four ordinary files plus the two
   dotfiles):
   - `00_admin`
   - `01_structure`
   - `02_calcs`
   - `03_experiment`
   - `04_analysis`
   - `05_report`
   - `06_defense`
   - `submissions`
   - `.gitattributes`
   - `.gitignore`
   - `AUTHORS.md`
   - `HOW_TO_UPLOAD.md`
   - `NOTICE`
   - `README.md`
4. Never upload the hidden `.git` folder. If hidden items are enabled, do not
   press `Ctrl+A`; select the 14 items manually.

### 3. Upload through the browser

1. On the repository page, use `Add file → Upload files`.
2. Drag the selected folders and files from File Explorer into the browser.
3. Wait until GitHub shows all paths. For a full re-upload, the expected total
   is 52 project files; a normal update only uploads the changed files.
4. Check that paths such as `00_admin/README.md` and
   `02_calcs/pbe0/README.md` remain nested, not flattened at the root.
5. Commit message:
   `Stage 0: add project charter, method baseline, task plan and repository scaffold`
6. Click `Commit changes`.

For the 2026-11-29 Stage 0 status update, use a specific message such as:
`Stage 0: add status audit and update contribution evidence`.

### 4. Verify

- Open the repository home page and confirm that `README.md`, `00_admin/`,
  `02_calcs/`, and `submissions/` are visible.
- Open `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` and confirm that it downloads.
- Confirm that no `.gbw`, `.densities`, `.traj`, or full `.out` files appear.
- Test the link in a private/incognito window. A visitor can view and download,
  but cannot edit.

## Later updates

1. Open the relevant folder on GitHub.
2. Use `Add file → Upload files` to upload the new or changed file.
3. Keep the same destination path so GitHub records a modification rather than
   creating a duplicate.
4. Write a specific commit message, for example:
   `Stage 1: add B3LYP optimization input`.
5. Commit directly to `main`.

For a small text correction, `Add file → Create new file` or the pencil icon is
also acceptable. Every web edit creates a dated commit.

## Access control

- Do not invite Liu Yixiang as a collaborator.
- Send him the public repository link for read-only viewing and downloading.
- Do not share the GitHub password, personal access token, or SSH key.
- In `Settings → Branches` or `Settings → Rules`, protect `main` against force
  pushes and deletion when those options are available.

## Limits and cautions

- A web upload accepts at most 100 files at once and 25 MB per file. This
  repository is far below both limits.
- Empty folders cannot be uploaded. Every planned folder already contains a
  `README.md`, so this is not a problem.
- A ZIP archive is not unpacked by GitHub. Do not upload a ZIP and expect a
  folder tree.
- Do not delete and recreate the repository to update it; deleting it would
  destroy the public history that serves as evidence.
- Do not use `force push` or rewrite history after work has been submitted.

## Optional: GitHub Desktop

GitHub Desktop is not required. It is useful only if later you want one-click
commits and pushes from the local folder. The web-only workflow above is
sufficient for this course project.

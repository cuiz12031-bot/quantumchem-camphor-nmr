# QuantumChem — Camphor NMR Project / Проект по ЯМР камфоры

**Курс / Course:** Квантово-химические методы описания свойств молекулярных и кристаллических систем  
**Проект / Project:** 10. ЯМР-спектр органической молекулы: химические сдвиги 1H и 13C и отнесение сигналов  
**Молекула / Molecule:** камфора, C10H16O, 11 тяжелых атомов, один конформер  
**Преподаватель / Instructor:** Собалев Сергей Александрович

**Участники / Participants:**

- Цуй Чжихао (崔智豪) — maintainer, этапы 0, 1 и 3
- Лю Исян (刘译翔) — этапы 2A, 2B, 2C

**Репозиторий / 仓库:** <https://github.com/cuiz12031-bot/quantumchem-camphor-nmr>  
**Владелец / 所有者:** Цуй Чжихао (崔智豪), полный контроль / full control  
**Доступ / 访问:** Public; visitors have read-only access; Liu Yixiang is not a collaborator  
**Приём работ / 工作提交邮箱:** <cuiz12031@gmail.com>

## Вопрос проекта / 项目问题

С какой точностью DFT предсказывает химические сдвиги 1H и 13C и можно ли по расчету однозначно отнести сигналы экспериментального спектра?

DFT 对 1H 和 13C 化学位移的预测精度如何，能否根据计算唯一地归属实验谱峰？

## Назначение репозитория / 仓库用途

This repository is the public, versioned record of the camphor NMR project. It stores project documents, calculation inputs, analysis scripts, small tables, figures, the report, and the original evidence of each participant's submissions.

这个仓库用于公开、可追溯地保存樟脑 NMR 项目：项目文件、计算输入、分析脚本、小型数据表、图、报告，以及每位成员提交工作的原始证据。公开可见是为了留下时间线和证明材料，不代表授予他人复用权；权利声明见 `NOTICE`。

The GitHub repository replaces the former shared folder. Only Cui Zhihao can
upload or change repository content. Liu Yixiang has read-only access through
the public link. After completing each task, Liu Yixiang sends the original
files from his fixed email address to `cuiz12031@gmail.com`; Cui Zhihao checks
the submission and uploads it to GitHub.

GitHub 仓库取代原来的共享文件夹。仓库内容只能由崔智豪上传或修改，刘译翔通过
公开链接只读访问。刘译翔每完成一项任务，须从固定邮箱发送原始文件到
`cuiz12031@gmail.com`，由崔智豪核验后上传到仓库。

## Структура / 目录结构

| Папка / 目录 | Содержание / 内容 |
|---|---|
| `00_admin/` | Project charter, method baseline, task plan, contribution log |
| `01_structure/` | Camphor structure, numbering figure, structure notes |
| `02_calcs/` | ORCA inputs, scripts, selected small outputs, external-data index |
| `03_experiment/` | SDBS peak tables, literature notes, numbering check |
| `04_analysis/` | Shielding tables, chemical shifts, MAE, linear fits, figures |
| `05_report/` | Report drafts, final report, contribution statement |
| `06_defense/` | Slides, Q&A notes, mock-defense records |
| `submissions/` | Original submissions, especially Liu Yixiang's email evidence |

## Правила данных / 数据规则

- Large ORCA files such as `*.gbw`, `*.densities`, `*.traj`, and full `*.out` files are not committed. Store them externally and record the location in `02_calcs/EXTERNAL_DATA.md`.
- Only texts, inputs, scripts, small CSV files, selected outputs, figures, and report files belong in Git.
- Liu Yixiang submits each completed task from his fixed email address to `cuiz12031@gmail.com`. Cui Zhihao verifies the original `.eml`, attachments, and `SHA256SUMS.txt` under `submissions/liu/` before uploading it to GitHub.
- Only Cui Zhihao has write and administration rights. Liu Yixiang has read-only access and must not be added as a collaborator.
- Original submissions are not edited. Analysis of those files is stored separately under `04_analysis/`.
- Course PDFs, SDBS screenshots, and other third-party copyrighted material are not redistributed here; use citations and links instead.

## Распределение задач / 任务分工

| Этап / 阶段 | Ответственный / 负责人 | Доля / 占比 | Работа / 工作 | Исполнение / 执行方式 |
|---|---|---:|---|---|
| 0 | Цуй Чжихао / 崔智豪 | — | Project charter, repository, method baseline, contribution log | Documents and repository files can be generated in Codex; Cui Zhihao verifies them |
| 1 | Цуй Чжихао / 崔智豪 | 30% | Structure, B3LYP-D3/def2-SVP opt+freq, TMS, B3LYP/def2-TZVP GIAO NMR, first basis check, handover | End-to-end Codex pipeline: inputs, ORCA/ASE runs, parsing, tables, handover; Cui Zhihao checks the results |
| 2A | Лю Исян / 刘译翔 | 10% | SDBS 1H/13C data, literature, numbering check | Liu Yixiang completes and submits to `cuiz12031@gmail.com` by email |
| 2B | Лю Исян / 刘译翔 | 20% | PBE0, TPSSh, CPCM(chloroform), TMS | Liu Yixiang completes and submits to `cuiz12031@gmail.com` by email |
| 2C | Лю Исян / 刘译翔 | 20% | 13C assignment, 13C plot, report sections | Liu Yixiang completes and submits to `cuiz12031@gmail.com` by email |
| 3 | Цуй Чжихао / 崔智豪 | 20% | 1H assignment, MAE, maximum deviation, linear correction, final report, slides | End-to-end Codex pipeline: merge, analysis, figures, DOCX/PPTX generation; Cui Zhihao checks the result |
| 4 | Оба / 两人 | — | Cross-check, mock defense, final submission | Personal participation is required; Codex may prepare materials only |

Stage 0 belongs to Cui Zhihao. Liu Yixiang confirms in writing that he has read
the Stage 0 documents before Stage 1 starts; he does not perform Stage 0 tasks.
The 30% / 50% / 20% distribution for Stages 1, 2A-2C, and 3 is unchanged.

阶段 0 由崔智豪负责；刘译翔只需在阶段 1 开始前书面确认已阅读阶段 0 文件，
不承担阶段 0 任务。阶段 1、2A-2C、阶段 3 的 30% / 50% / 20% 比例不变。

Stage 0, Stage 1, and Stage 3 are structured so that Cui Zhihao can execute the
technical work end-to-end in Codex: generate the repository and documents,
prepare and run ORCA/ASE jobs, parse outputs, calculate errors, draw figures,
and assemble the report and slides. Final scientific checks, submission, and
the defense remain his responsibility. Liu Yixiang's Stage 2A-2C work is not
delegated to Codex or to Cui Zhihao; he completes it himself, submits it by
email, and Cui Zhihao verifies and uploads it.

阶段 0、1、3 已按“可由崔智豪使用 Codex 端到端执行”来安排：生成仓库与文档、
准备并运行 ORCA/ASE 计算、解析输出、计算误差、绘图、整合报告和幻灯片。
最终科学判断、提交和答辩仍由崔智豪本人负责。刘译翔的 2A-2C 工作不由
Codex 或崔智豪代做，仍由其本人完成并通过邮件提交到 `cuiz12031@gmail.com`，
再由崔智豪核验后上传。

## Доказательства / 证据链

- GitHub commit history and tags record when files entered the repository.
- `00_admin/contribution_log.md` records the owner, deliverable, status, and evidence for every task.
- Email submissions preserve the sender, time, Message-ID, attachments, and SHA-256 hashes.
- Do not rewrite history or force-push after submission. Keep a local backup of the repository.

## Текущий статус / 当前状态

Stage 0 documents are created. Liu Yixiang's confirmation of the Stage 0 documents is pending. Stage 1 has not started.

阶段 0 文件已建立，等待刘译翔确认；阶段 1 尚未开始。

## Основные файлы / 主要文件

- `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` — bilingual task plan
- `00_admin/project_charter.md` — project scope and division
- `00_admin/method_baseline.md` — calculation settings
- `00_admin/contribution_log.md` — contribution and evidence log
- `00_admin/github_owner_checklist.md` — GitHub setup and access control
- `submissions/liu/README.md` — email submission rules

## Шаблоны / 模板

- `03_experiment/templates/` — templates for the SDBS 1H and 13C peak tables
- `04_analysis/templates/` — templates for shielding, convergence, assignment,
  MAE, and linear-fit tables
- `00_admin/stage1_handover_template.md` — Stage 1 handover
- `submissions/liu/submission_notes_template.md` — evidence record for an email submission

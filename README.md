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

## Требования курса / 课程要求

Source: `Проекты_пошаговые_планы.pdf`, Part 1 and Topic 10.

- Final report: 6–10 pages, PDF; sections for the question, Computational
  details, convergence check, results, comparison/discussion, conclusions,
  contribution statement, and an appendix with inputs and scripts.
- Intermediate report: 1–2 pages after the first three steps and the first main
  result; include the convergence table, the first result, remaining work, and a
  time estimate.
- Defense: 7–8 minutes, 6–8 slides; both participants answer questions.
- Topic-specific content: numbered structure; atom–σ–δcalc–δexp–deviation tables
  for 1H and 13C; calculated-vs-experimental plot with a fit; method/basis–MAE
  table; solvent comparison; final assignment with reasons for ambiguous signals.

来源：`Проекты_пошаговые_планы.pdf` 第一部分与主题 10。

- 最终报告：6–10 页，PDF；含问题、计算方法、收敛性检验、结果、对比与讨论、结论、
  贡献声明，以及输入文件和脚本附录。
- 中间报告：1–2 页，完成前 3 步并得到第一个主结果后提交；含收敛表、第一个结果、
  剩余工作和耗时估计。
- 答辩：7–8 分钟，6–8 张幻灯片；两人都要回答问题。
- 主题必含内容：带编号的结构；1H 和 13C 的“原子–σ–δcalc–δexp–偏差”表；
  计算-实验对比图与拟合；方法/基组–MAE 表；溶剂比较；最终归属及争议信号的理由。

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

Stage 0 was audited on 2026-11-29 and synchronized to GitHub `main` on
2026-12-03. Word task plan v1.3 was prepared on 2026-12-04 and uploaded with its
administrative update; Git history records the exact commit hashes. The
repository is public, and visitors have read-only access. Local and remote
trees match at the latest `main`.

Owner-side Stage 0 file work is complete; the corrected Word file still has to
be resent. External confirmations remain pending:
Liu Yixiang's written confirmation that he has read the Stage 0 documents, his
fixed sender email address, and the instructor's confirmation of the report
language and exact template. The corrected task plan v1.3 keeps the Russian
text aligned with the Chinese text, marks 2B.4 as a conditional task, and adds
a notes page with the low-resource fallback rule. It also makes clear that Liu
Yixiang only checks the draft and gives comments; he does not approve it. Task
ownership and the 30% / 50% / 20% shares are unchanged. It still has to be
resent to Liu Yixiang and the instructor. Stage 1 started and completed on 2026-12-05: the
structure and initial numbering checks are complete, and the ORCA/ASE smoke
test passed for optimization, frequencies, and GIAO NMR at def2-SVP, def2-TZVP,
and pcSseg-2. The camphor B3LYP-D3(BJ)/def2-SVP optimization and frequency run
is complete with zero imaginary frequencies, and the TMS plus camphor
B3LYP/def2-TZVP GIAO NMR production pass is complete. ORCA 6.1.1 implements the `D3` simple keyword with
Becke-Johnson damping; the method baseline records the Stage 1 level as
B3LYP-D3(BJ)/def2-SVP. The functional, basis, task ownership, and the
30% / 50% / 20% shares are unchanged. The first basis-set convergence pass is
also complete: TMS and camphor GIAO NMR were run at def2-SVP, def2-TZVP, and
pcSseg-2 on the fixed optimized geometries, and the 78-row table is stored in
`04_analysis/basis_convergence.csv`. The 1H shifts are close to convergence at
def2-TZVP, while the 13C shifts are not yet fully converged; the production
table remains B3LYP/def2-TZVP. The Stage 1 handover is complete in
`00_admin/stage1_handover.md`.

An independent audit on 2026-12-06 reran all five smoke tests and all ten
production jobs. Every final energy, frequency, shielding, and optimized
geometry reproduced exactly, with no change to any production table. The only
correction was documentation wording for ORCA's standard optimization
auto-start warning; see `04_analysis/stage1_audit_2026-12-06.md`.

2026-11-29 完成阶段 0 审计，2026-12-03 已同步到 GitHub `main`。Word 任务清单
v1.3 已于 2026-12-04 准备并连同管理文档更新上传；具体提交哈希见 Git 历史。
仓库公开，访客只读；本地与远端在最新 `main` 上逐文件一致。

阶段 0 中由崔智豪负责的仓库与文件工作已完成。仍需外部确认：刘译翔书面确认已阅读
阶段 0 文件、其固定发件邮箱，以及老师对报告语言和具体模板的确认。任务清单 v1.3
已使俄文与中文一致，将 2B.4 标为条件任务，并在文末备注页写明低配置替代方案；
同时明确刘译翔只进行检查和提出建议，不承担审核或批准职责；任务分工和
30% / 50% / 20% 比例不变。该版本仍需重新发送给刘译翔和老师。
阶段 1 已于 2026-12-05 开始并完成：结构与初始编号检查已完成，ORCA/ASE 烟测已在
def2-SVP、def2-TZVP 和 pcSseg-2 上通过优化、频率与 GIAO NMR。
樟脑的 B3LYP-D3(BJ)/def2-SVP 优化与频率计算已完成，虚频数为 0。
TMS 与樟脑的 B3LYP/def2-TZVP GIAO NMR 生产计算也已完成并生成屏蔽/位移表。
ORCA 6.1.1 的 `D3` 简写采用 Becke-Johnson 阻尼，方法基线因此将阶段 1 级别
记为 B3LYP-D3(BJ)/def2-SVP；泛函、基组、任务分工与 30% / 50% / 20% 比例均未改变。
第一轮基组收敛也已完成：TMS 与樟脑在固定优化几何上分别用 def2-SVP、
def2-TZVP 和 pcSseg-2 做了 GIAO NMR，78 行结果保存在
`04_analysis/basis_convergence.csv`。1H 在 def2-TZVP 已接近收敛，13C 尚未完全
收敛；生产表仍采用 B3LYP/def2-TZVP。阶段 1 交接文档已完成，见
`00_admin/stage1_handover.md`。

2026-12-06 的独立审计重新运行了 5 个烟测和 10 个生产任务，所有最终能量、频率、
屏蔽常数和优化几何均精确复现，生产表无需改动。唯一修正是文档中关于 ORCA
优化自动启动标准警告的措辞；详见 `04_analysis/stage1_audit_2026-12-06.md`。

On 2026-12-17 Cui Zhihao independently completed Stages 2A-2C locally on this
computer. This round did not contact Liu Yixiang, did not record a Liu Yixiang
submission, and did not push or otherwise change the remote repository. The
local Stage 2 evidence and caveats are recorded in
`00_admin/contribution_log.md` and `05_report/section_2C.md`.

2026-12-17，崔智豪在本机独立完成了阶段 2A–2C。本轮未联系刘译翔，未将任何工作
记作刘译翔的提交，也未 push 或改变远程仓库。阶段 2 的证据、限制和已知问题见
`00_admin/contribution_log.md` 与 `05_report/section_2C.md`。

On 2026-12-24 Stage 3 was completed locally by the Codex execution agent under
Cui Zhihao's explicit instruction. The final 1H/13C tables, MAE and
sample-in/LOO comparisons, four final figures, bilingual Chinese/Russian
reports, and seven-slide Russian defense deck are available in `04_analysis/`,
`05_report/`, and `06_defense/`. The independent verifier passed **5777 checks
with 0 failures**. After that local completion, the user separately instructed
the GitHub upload; commit `b5cd5b3` contains the Stage 2–3 materials and was
pushed to `origin/main`. No contact, email, formal Stage 4 submission, receipt
filing, final mock defense, or external delivery was performed. The nominal
task division and the 30% / 50% / 20% shares are unchanged.

2026-12-24，阶段 3 已由崔智豪明确委托的本地 Codex 执行代理完成。最终 1H/13C
归属、MAE 与样本内/LOO 比较、四张最终图、中文和俄文报告及 7 页俄文答辩稿已生成；
独立验证器通过 5777 项检查、0 失败。阶段 3 本地完成后，用户另行明确指示上传
GitHub；提交 `b5cd5b3` 包含阶段 2–3 材料，并已推送到 `origin/main`。未联系
任何人、未发邮件、未开始阶段 4 的正式提交、回执整理、最终模拟答辩或外发。
原任务分工和 30% / 50% / 20% 比例未改动。

Detailed evidence / 详细证据: `00_admin/stage0_status.md`,
`00_admin/stage1_handover.md`, and
`04_analysis/stage1_audit_2026-12-06.md`.

## Основные файлы / 主要文件

- `00_admin/Camphor_NMR_Task_Plan_CN_RU.docx` — bilingual task plan, v1.3
  (2026-12-04); 2B.4 marked conditional; notes page added; Liu checks and
  comments only; task shares unchanged
- `00_admin/project_charter.md` — project scope and division
- `00_admin/method_baseline.md` — calculation settings
- `00_admin/contribution_log.md` — contribution and evidence log
- `00_admin/stage0_status.md` — Stage 0 checklist, verified facts, and pending items
- `00_admin/stage1_handover.md` — completed Stage 1 handover and Stage 2 reuse data
- `00_admin/github_owner_checklist.md` — GitHub setup and access control
- `submissions/liu/README.md` — email submission rules

## Шаблоны / 模板

- `03_experiment/templates/` — templates for the SDBS 1H and 13C peak tables
- `04_analysis/templates/` — templates for shielding, convergence, assignment,
  MAE, and linear-fit tables
- `00_admin/stage1_handover_template.md` — Stage 1 handover
- `submissions/liu/submission_notes_template.md` — evidence record for an email submission

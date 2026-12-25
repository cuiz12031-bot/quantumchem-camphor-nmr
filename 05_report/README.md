# 05_report

Report drafts, final report, and contribution statement.

## Stage 3 final drafts

The local Stage 3 final drafts are `final_draft_zh.docx` and
`final_draft_ru.docx`, with matching rendered PDFs
`final_draft_zh.pdf` (6 A4 pages) and `final_draft_ru.pdf` (7 A4 pages).
They use the same ten 1H and ten 13C observations, four source figures,
metrics, fitting coefficients, limitations, confidence statement, references,
contribution statement, and archive index. `scripts/build_final_report.py`
generates both DOCX files; `scripts/export_word_pdf.ps1` renders the PDFs.

These are Stage 3 local drafts only. They have not been submitted or sent
externally. `section_2C.md` remains the preserved pre-Stage-3 record.

## Stage 4 owner-approved local final language versions

- `final_draft_zh_stage4_v1.docx` / `.pdf` — 6-page Chinese local final wording.
- `final_draft_en_stage4_v1.docx` / `.pdf` — 7-page English local final wording.
- `final_draft_ru_stage4_v1.docx` / `.pdf` — 7-page Russian local final wording.
- `scripts/build_stage4_report_versions.py` clones the preserved Stage 3 files,
  updates status/contribution wording and the archive index, adds the English
  translation, and keeps all scientific tables, figures, metrics, and
  conclusions unchanged.
- `scripts/export_word_pdf_stage4.ps1` recreates the three PDFs.

On 2026-12-25 Cui Zhihao explicitly selected Chinese, English, and Russian as
the three parallel final report languages and delegated the remaining retained
wording decisions to the local agent; see
`00_admin/stage4_owner_decisions.md`. The three versions distinguish the
GitHub upload `b5cd5b3` and Stage 4 baseline `fde8569` from still-pending
external review, rehearsal, template/channel confirmation, and formal
submission. They are owner-approved local final wording, not a sent or
submitted version.

Each report's first-page metadata table also carries Cui Zhihao's
owner-confirmed independent-work/data-provenance statement, the email status
as of 2026-12-25, the public GitHub URL, and the distinction that explicitly
cited SDBS/BMRB values are public references. The umbrella statement is
`DATA_PROVENANCE.md`.

## Expected files

- `final_draft.docx` — working draft.
- `final_report.pdf` — final rendered report.
- `figures/` — report figures.
- `tables/` — exported tables.
- `contribution_statement.md` — final contribution statement consistent with
  `00_admin/contribution_log.md`.

## Report structure

1. Problem statement and research question.
2. Computational details.
3. Convergence and settings check.
4. Results: structures, tables, calculated vs experimental plots.
5. Comparison and discussion.
6. Conclusions with numbers and reliability statement.
7. Contribution statement.
8. Appendix: input files and scripts.

## Word-file rule

Only one person edits a `.docx` file at a time. Keep versions as
`final_draft_v1.docx`, `final_draft_v2.docx`, and merge deliberately.

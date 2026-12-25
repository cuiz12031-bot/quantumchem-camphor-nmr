# 06_defense

Presentation and defense materials.

## Stage 3 deck

- `slides.pptx` — seven-slide Russian formal deck for a planned 7:05 talk
  (six to eight minutes).
- `slides_preview.pdf` — seven-page PDF export for layout inspection.
- `scripts/build_slides.mjs` — source deck builder; each slide contains speaker
  notes with planned time, talking points, and a Chinese review summary.
- `scripts/prepare_slide_assets.py` — creates the slide-only numbered-structure
  crop without modifying the Stage 1 figure.
- `scripts/export_slides_pdf.ps1` — exports the PDF preview.

The final Stage 3 deck passed the presentation finalizer with zero package/
layout findings, and all seven rendered slides were reviewed. Stage 4 mock
defense records and external review have not started.

## Stage 4 local defense package

- `slides_stage4_v1.pptx` / `slides_preview_stage4_v1.pdf` — seven-slide
  owner-adopted versioned local deck. The preserved original `slides.pptx`
  remains unchanged.
- `scripts/build_slides_stage4_v1.mjs` rebuilds the deck with Artifact Tool;
  it changes the atomic shift-sensitivity label from “MAE” to `mean |Δδ|` and
  appends the verbatim script to each native speaker-notes page.
- `speaker_script_ru.md` — 425-second Russian script with per-slide time, thesis,
  mandatory values, overclaim boundary, and verbatim notes line.
- `speaker_script_zh_check.md` — Chinese review of the Russian script; it is not
  a submitted Chinese presentation.
- `qa_notes.md` — 24 bilingual-key defense questions with evidence, recommended
  answers, Russian phrases, and claims to avoid.
- `mock_defense_plan.md` — plan for a real two-person rehearsal; it is not a
  completed mock-defense record.
- `review_comments.md` — explicitly `PENDING` template for Liu Yixiang's 4.1
  review; no comments or participation have been fabricated.
- `submission_checklist.md`, `submission_manifest.csv`, and
  `submission_hashes.csv` — local handoff and manual release gates.

The Stage 4 v1 deck has 7 slides, 2 native tables, 7 aligned notes pages, and
a planned duration of 7:05. Every slide displays the owner-confirmed
independent-work/data-provenance statement and public GitHub URL. The owner's
language/wording/version decision is recorded in
`00_admin/stage4_owner_decisions.md`; external review, two-person rehearsal,
instructor template/channel confirmation, and formal submission remain
pending.

## Expected files

- `slides.pptx` — 6–8 slides for a 7–8 minute presentation.
- `qa_notes.md` — questions and answers prepared by both participants.
- `mock_defense.md` — record of the rehearsal and who answered what.
- `review_comments.md` — comments from the internal review.

## Rules

- Both participants must be able to explain any calculation, not only their own
  part.
- Cui Zhihao presents Stages 1 and 3 and the 1H assignment.
- Liu Yixiang presents Stages 2A, 2B, 2C and the 13C assignment.
- Both answer general questions about method, basis, solvent, and error sources.

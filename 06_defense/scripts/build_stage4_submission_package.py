"""Write the Stage 4 handoff directory manifest and local-final SHA-256 list."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFENSE = ROOT / "06_defense"
MANIFEST = DEFENSE / "submission_manifest.csv"
HASHES = DEFENSE / "submission_hashes.csv"

ROWS = [
    {
        "category": "report_local_final",
        "relative_path": "05_report/final_draft_zh_stage4_v1.pdf",
        "purpose": "Chinese owner-approved local final report rendered from the versioned DOCX",
        "required_for_course_submission": "part_of_three_language_final_set",
        "local_status": "owner_approved_local_final",
        "human_action": "Use as part of the three-language set; check course template/channel and submit only with separate authorization",
    },
    {
        "category": "report_local_final",
        "relative_path": "05_report/final_draft_en_stage4_v1.pdf",
        "purpose": "English owner-approved local final report rendered from the versioned DOCX",
        "required_for_course_submission": "part_of_three_language_final_set",
        "local_status": "owner_approved_local_final",
        "human_action": "Use as part of the three-language set; check course template/channel and submit only with separate authorization",
    },
    {
        "category": "report_local_final",
        "relative_path": "05_report/final_draft_ru_stage4_v1.pdf",
        "purpose": "Russian owner-approved local final report rendered from the versioned DOCX",
        "required_for_course_submission": "part_of_three_language_final_set",
        "local_status": "owner_approved_local_final",
        "human_action": "Use as part of the three-language set; check course template/channel and submit only with separate authorization",
    },
    {
        "category": "report_editable_source",
        "relative_path": "05_report/final_draft_zh_stage4_v1.docx",
        "purpose": "Editable source for the Chinese local final report",
        "required_for_course_submission": "retain_source",
        "local_status": "owner_approved_local_final",
        "human_action": "Preserve this version if any later human edit is made",
    },
    {
        "category": "report_editable_source",
        "relative_path": "05_report/final_draft_en_stage4_v1.docx",
        "purpose": "Editable source for the English local final report",
        "required_for_course_submission": "retain_source",
        "local_status": "owner_approved_local_final",
        "human_action": "Preserve this version if any later human edit is made",
    },
    {
        "category": "report_editable_source",
        "relative_path": "05_report/final_draft_ru_stage4_v1.docx",
        "purpose": "Editable source for the Russian local final report",
        "required_for_course_submission": "retain_source",
        "local_status": "owner_approved_local_final",
        "human_action": "Preserve this version if any later human edit is made",
    },
    {
        "category": "defense_local_final",
        "relative_path": "06_defense/slides_stage4_v1.pptx",
        "purpose": "Seven-slide owner-adopted Stage 4 v1 deck with corrected terminology and aligned notes",
        "required_for_course_submission": "yes_if_defense_uses_slides",
        "local_status": "owner_adopted_ready_for_rehearsal",
        "human_action": "Rehearse with the actual participants and verify the final course channel",
    },
    {
        "category": "defense_preview",
        "relative_path": "06_defense/slides_preview_stage4_v1.pdf",
        "purpose": "Rendered seven-page preview for layout and backup review",
        "required_for_course_submission": "supporting_only",
        "local_status": "ready",
        "human_action": "Inspect if a PDF backup is required by the course",
    },
    {
        "category": "defense_material",
        "relative_path": "06_defense/speaker_script_ru.md",
        "purpose": "Per-slide Russian verbatim script, 425 seconds total",
        "required_for_course_submission": "supporting_only",
        "local_status": "ready_for_personal_rehearsal",
        "human_action": "Time the spoken delivery; text timing is not a rehearsal record",
    },
    {
        "category": "defense_material",
        "relative_path": "06_defense/speaker_script_zh_check.md",
        "purpose": "Chinese review of meaning, numbers, and claim limits",
        "required_for_course_submission": "supporting_only",
        "local_status": "ready_for_personal_review",
        "human_action": "Cui Zhihao reads and understands the script before the real rehearsal",
    },
    {
        "category": "defense_material",
        "relative_path": "06_defense/qa_notes.md",
        "purpose": "24-question defense bank with evidence and bilingual key phrases",
        "required_for_course_submission": "supporting_only",
        "local_status": "ready_for_personal_review",
        "human_action": "Both participants independently check and practice answers",
    },
    {
        "category": "human_gate",
        "relative_path": "06_defense/mock_defense_plan.md",
        "purpose": "Plan only for a real two-person rehearsal",
        "required_for_course_submission": "supporting_only",
        "local_status": "actual_rehearsal_pending",
        "human_action": "Run and, if appropriate, create a truthful dated record",
    },
    {
        "category": "human_gate",
        "relative_path": "06_defense/review_comments.md",
        "purpose": "Explicitly pending template for Liu Yixiang's 4.1 review",
        "required_for_course_submission": "supporting_only",
        "local_status": "pending_reviewer",
        "human_action": "Do not send before authorization and do not mark complete without a record",
    },
    {
        "category": "human_gate",
        "relative_path": "06_defense/submission_checklist.md",
        "purpose": "Local completed checks and unchecked personal/external release gates",
        "required_for_course_submission": "must_complete_before_submission",
        "local_status": "human_gates_open",
        "human_action": "Cui Zhihao completes every required unchecked item",
    },
    {
        "category": "qa_evidence",
        "relative_path": "04_analysis/stage4_consistency_audit.md",
        "purpose": "Independent final consistency audit and version-change rationale",
        "required_for_course_submission": "supporting_only",
        "local_status": "local_audit_complete",
        "human_action": "Retain with project evidence",
    },
    {
        "category": "qa_automation",
        "relative_path": "04_analysis/scripts/verify_stage4.py",
        "purpose": "Non-interactive Stage 4 local verifier",
        "required_for_course_submission": "supporting_only",
        "local_status": "ready",
        "human_action": "Rerun after any human edit",
    },
    {
        "category": "qa_evidence",
        "relative_path": "04_analysis/stage4_protected_hashes.csv",
        "purpose": "Pre-Stage-4 protected baseline hashes",
        "required_for_course_submission": "supporting_only",
        "local_status": "ready",
        "human_action": "Do not regenerate from post-edit content",
    },
    {
        "category": "package_index",
        "relative_path": "06_defense/submission_manifest.csv",
        "purpose": "This directory and handoff manifest",
        "required_for_course_submission": "supporting_only",
        "local_status": "ready",
        "human_action": "Update only after a real status change",
    },
]

EXTRA_MANIFEST_ROWS = [
    ("metadata_index", "README.md", "Root project status, Stage 4 upload authorization, and external-action boundary", "supporting_only", "ready", "Keep current status truthful"),
    ("provenance_statement", "DATA_PROVENANCE.md", "Unified trilingual owner-confirmed independent-work, data-source, email-status, and public-repository statement", "supporting_only", "ready", "Keep the mailbox statement attributed to the owner confirmation; do not claim automated mailbox inspection"),
    ("metadata_index", "00_admin/contribution_log.md", "Actual-executor contribution and validation record", "supporting_only", "ready", "Do not mark external steps complete without evidence"),
    ("metadata_index", "00_admin/stage4_owner_decisions.md", "Owner decision fixing three languages, scientific wording, evidence-based contribution wording, and v1 adoption", "supporting_only", "ready", "Keep owner wording decisions separate from external review or submission"),
    ("local_task_matrix", "00_admin/stage4_local_task_matrix.md", "Original Stage 4 Tasks 4.1-4.5 and pending-role matrix", "supporting_only", "ready", "Use as the local/personal/external status index"),
    ("metadata_index", "04_analysis/README.md", "Analysis directory Stage 4 index", "supporting_only", "ready", "Keep file paths current"),
    ("metadata_index", "04_analysis/scripts/README.md", "Reproduction and verification command index", "supporting_only", "ready", "Keep commands current"),
    ("qa_automation", "04_analysis/scripts/build_stage4_protected_hashes.py", "One-time protected-baseline freezing utility", "supporting_only", "ready", "Do not rerun after edits to regenerate a weaker baseline"),
    ("metadata_index", "05_report/README.md", "Report version and three-language owner-decision index", "supporting_only", "ready", "Keep version and local-status wording explicit"),
    ("report_source", "05_report/scripts/build_stage4_report_versions.py", "Builds the three versioned Stage 4 reports from unchanged Stage 3 sources", "supporting_only", "ready", "Rerun only when rebuilding the declared v1 local-final set"),
    ("report_source", "05_report/scripts/export_word_pdf_stage4.ps1", "Exports the three Stage 4 DOCX reports to PDF with Word", "supporting_only", "ready", "Rerun after any accepted report edit and re-audit"),
    ("metadata_index", "06_defense/README.md", "Defense package and status index", "supporting_only", "ready", "Keep actual-versus-planned participation explicit"),
    ("defense_source", "06_defense/scripts/build_slides_stage4_v1.mjs", "Artifact Tool builder for the corrected versioned seven-slide deck", "supporting_only", "ready", "Rerun with the recorded runtime and finalize again"),
    ("defense_source", "06_defense/scripts/export_slides_pdf_stage4.ps1", "Exports the Stage 4 PPTX to its seven-page preview PDF", "supporting_only", "ready", "Rerun after any accepted slide edit"),
    ("package_source", "06_defense/scripts/build_stage4_submission_package.py", "Regenerates this manifest and the final-local hash list", "supporting_only", "ready", "Run last after final file/status edits"),
    ("package_index", "06_defense/submission_hashes.csv", "SHA-256 and byte-size list for all other manifest entries", "supporting_only", "generated_after_final_edits", "Regenerate after every final edit; this file cannot hash itself"),
]

for category, relative_path, purpose, requirement, status, action in EXTRA_MANIFEST_ROWS:
    ROWS.append(
        {
            "category": category,
            "relative_path": relative_path,
            "purpose": purpose,
            "required_for_course_submission": requirement,
            "local_status": status,
            "human_action": action,
        }
    )

EXTRA_HASHED_FILES = [
    "README.md",
    "DATA_PROVENANCE.md",
    "00_admin/contribution_log.md",
    "00_admin/stage4_owner_decisions.md",
    "00_admin/stage4_local_task_matrix.md",
    "04_analysis/README.md",
    "04_analysis/scripts/README.md",
    "04_analysis/scripts/build_stage4_protected_hashes.py",
    "05_report/README.md",
    "05_report/scripts/build_stage4_report_versions.py",
    "05_report/scripts/export_word_pdf_stage4.ps1",
    "06_defense/README.md",
    "06_defense/scripts/build_slides_stage4_v1.mjs",
    "06_defense/scripts/export_slides_pdf_stage4.ps1",
    "06_defense/scripts/build_stage4_submission_package.py",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    with MANIFEST.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "order",
                "category",
                "relative_path",
                "purpose",
                "required_for_course_submission",
                "local_status",
                "human_action",
            ],
            lineterminator="\n",
        )
        writer.writeheader()
        for order, row in enumerate(ROWS, 1):
            writer.writerow({"order": order, **row})

    paths = sorted(
        {
            row["relative_path"]
            for row in ROWS
            if row["relative_path"] != HASHES.relative_to(ROOT).as_posix()
        }
        | set(EXTRA_HASHED_FILES)
    )
    with HASHES.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["relative_path", "sha256", "bytes"],
            lineterminator="\n",
        )
        writer.writeheader()
        for relative_path in paths:
            path = ROOT / relative_path
            if not path.is_file():
                raise FileNotFoundError(relative_path)
            writer.writerow(
                {
                    "relative_path": relative_path,
                    "sha256": sha256(path),
                    "bytes": path.stat().st_size,
                }
            )
    print(
        f"Wrote {MANIFEST.relative_to(ROOT)} ({len(ROWS)} rows) and "
        f"{HASHES.relative_to(ROOT)} ({len(paths)} rows)"
    )


if __name__ == "__main__":
    main()

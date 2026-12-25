"""Non-interactive audit of the locally prepared Stage 4 package."""

from __future__ import annotations

import csv
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from docx import Document
from PIL import Image, ImageStat
from pptx import Presentation
from pypdf import PdfReader

from verify_stage3 import (
    Audit,
    assignment_text,
    pptx_text,
    read_csv,
    sha256,
    shape_text,
    validate_docx_structure,
    validate_pdf_layout,
)


ROOT = Path(__file__).resolve().parents[2]
ADMIN = ROOT / "00_admin"
ANALYSIS = ROOT / "04_analysis"
REPORT = ROOT / "05_report"
DEFENSE = ROOT / "06_defense"
BUILD = ROOT.parents[1] / "_stage4_build" / "stage4_verify"


TEXT_FILES = [
    "README.md",
    "DATA_PROVENANCE.md",
    "00_admin/contribution_log.md",
    "00_admin/stage4_owner_decisions.md",
    "00_admin/stage4_local_task_matrix.md",
    "04_analysis/README.md",
    "04_analysis/scripts/README.md",
    "04_analysis/scripts/build_stage4_protected_hashes.py",
    "04_analysis/scripts/verify_stage4.py",
    "04_analysis/stage4_consistency_audit.md",
    "05_report/README.md",
    "05_report/scripts/build_stage4_report_versions.py",
    "05_report/scripts/export_word_pdf_stage4.ps1",
    "06_defense/README.md",
    "06_defense/mock_defense_plan.md",
    "06_defense/qa_notes.md",
    "06_defense/review_comments.md",
    "06_defense/scripts/build_slides_stage4_v1.mjs",
    "06_defense/scripts/export_slides_pdf_stage4.ps1",
    "06_defense/scripts/build_stage4_submission_package.py",
    "06_defense/speaker_script_ru.md",
    "06_defense/speaker_script_zh_check.md",
    "06_defense/submission_checklist.md",
]

BINARY_FILES = [
    "05_report/final_draft_zh_stage4_v1.docx",
    "05_report/final_draft_zh_stage4_v1.pdf",
    "05_report/final_draft_en_stage4_v1.docx",
    "05_report/final_draft_en_stage4_v1.pdf",
    "05_report/final_draft_ru_stage4_v1.docx",
    "05_report/final_draft_ru_stage4_v1.pdf",
    "06_defense/slides_stage4_v1.pptx",
    "06_defense/slides_preview_stage4_v1.pdf",
]

CSV_FILES = [
    "04_analysis/stage4_protected_hashes.csv",
    "06_defense/submission_manifest.csv",
    "06_defense/submission_hashes.csv",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def f4(value: str | float) -> str:
    return f"{float(value):.4f}"


def f5(value: str | float) -> str:
    return f"{float(value):.5f}"


def f6(value: str | float) -> str:
    return f"{float(value):.6f}"


def f8(value: str | float) -> str:
    return f"{float(value):.8f}"


def language_tokens(values: list[str], russian: bool) -> list[str]:
    return [value.replace(".", ",") if russian else value for value in values]


def require_tokens(audit: Audit, text: str, tokens: list[str], label: str) -> None:
    for token in tokens:
        audit.check(token in text, f"{label}: required CSV-derived value {token}")


def validate_text_file(audit: Audit, path: Path, label: str) -> str:
    audit.check(path.is_file(), f"{label}: file exists")
    if not path.is_file():
        return ""
    audit.check(path.stat().st_size > 0, f"{label}: non-empty file")
    try:
        text = read_text(path)
        decoded = True
    except UnicodeDecodeError:
        text = ""
        decoded = False
    audit.check(decoded, f"{label}: valid UTF-8")
    audit.check("\ufffd" not in text, f"{label}: no replacement character")
    audit.check(
        not any(ord(char) < 32 and char not in "\n\r\t" for char in text),
        f"{label}: no text control characters",
    )
    audit.check(any(char.isalpha() for char in text), f"{label}: readable text")
    return text


def validate_binary_file(audit: Audit, path: Path, label: str) -> None:
    audit.check(path.is_file(), f"{label}: file exists")
    if not path.is_file():
        return
    audit.check(path.stat().st_size > 20_000, f"{label}: substantial binary size")
    header = path.read_bytes()[:8]
    if path.suffix in {".docx", ".pptx"}:
        audit.check(header.startswith(b"PK"), f"{label}: OOXML ZIP signature")
        try:
            with zipfile.ZipFile(path) as archive:
                bad_member = archive.testzip()
        except zipfile.BadZipFile:
            bad_member = "invalid-zip"
        audit.check(bad_member is None, f"{label}: ZIP members pass CRC")
    elif path.suffix == ".pdf":
        audit.check(header.startswith(b"%PDF-"), f"{label}: PDF signature")


def validate_csv(audit: Audit, path: Path, label: str) -> list[dict[str, str]]:
    rows = read_csv(path)
    audit.check(bool(rows), f"{label}: has data rows")
    for row_index, row in enumerate(rows, 2):
        for column, value in row.items():
            audit.check(
                column is not None
                and value is not None
                and value.strip() != ""
                and "\ufffd" not in value,
                f"{label}: non-empty clean {column} on line {row_index}",
            )
    return rows


def run_existing_verifier(
    audit: Audit,
    script: Path,
    expected_checks: int,
    expected_pass: str,
) -> None:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT.parents[1] / ".pylibs")
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    output = result.stdout + "\n" + result.stderr
    match = re.search(r"Checks:\s*(\d+)\s*\nFailures:\s*(\d+)", output)
    audit.check(result.returncode == 0, f"{script.name}: exit code 0")
    audit.check(match is not None, f"{script.name}: checks/failures summary present")
    if match:
        audit.check(int(match.group(1)) == expected_checks, f"{script.name}: {expected_checks} checks")
        audit.check(int(match.group(2)) == 0, f"{script.name}: zero failures")
    audit.check(expected_pass in output, f"{script.name}: {expected_pass}")


def render_pdf(audit: Audit, pdf_path: Path, label: str) -> None:
    executable = shutil.which("pdftoppm")
    audit.check(executable is not None, f"{label}: pdftoppm available")
    if executable is None:
        return
    render_dir = BUILD / "rendered"
    render_dir.mkdir(parents=True, exist_ok=True)
    prefix = render_dir / re.sub(r"[^a-zA-Z0-9]+", "_", label)
    for old in render_dir.glob(prefix.name + "-*.png"):
        old.unlink()
    result = subprocess.run(
        [executable, "-png", "-r", "72", str(pdf_path), str(prefix)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    audit.check(result.returncode == 0, f"{label}: Poppler render exits 0")
    images = sorted(render_dir.glob(prefix.name + "-*.png"))
    expected_pages = len(PdfReader(str(pdf_path)).pages)
    audit.check(len(images) == expected_pages, f"{label}: one PNG per PDF page")
    for image_path in images:
        try:
            with Image.open(image_path) as image:
                audit.check(image.width >= 500 and image.height >= 300, f"{label}: readable render size {image_path.name}")
                grayscale = image.convert("L")
                low, high = grayscale.getextrema()
                deviation = ImageStat.Stat(grayscale).stddev[0]
                audit.check(high - low >= 20 and deviation > 2.0, f"{label}: nonblank render {image_path.name}")
        except Exception as error:  # pragma: no cover - reported as audit failure
            audit.check(False, f"{label}: image opens {image_path.name}: {error}")


def main() -> None:
    audit = Audit()
    BUILD.mkdir(parents=True, exist_ok=True)

    for relative_path in TEXT_FILES:
        validate_text_file(audit, ROOT / relative_path, relative_path)
    for relative_path in BINARY_FILES:
        validate_binary_file(audit, ROOT / relative_path, relative_path)
    csv_rows = {
        relative_path: validate_csv(audit, ROOT / relative_path, relative_path)
        for relative_path in CSV_FILES
    }

    run_existing_verifier(
        audit,
        ANALYSIS / "scripts" / "verify_stage2.py",
        880,
        "STAGE 2 AUDIT PASS",
    )
    run_existing_verifier(
        audit,
        ANALYSIS / "scripts" / "verify_stage3.py",
        5777,
        "STAGE 3 AUDIT PASS",
    )

    protected_rows = csv_rows["04_analysis/stage4_protected_hashes.csv"]
    audit.check(len(protected_rows) == 274, "protected manifest has 274 pre-Stage-4 rows")
    protected_paths = set()
    for row in protected_rows:
        relative_path = row["relative_path"]
        protected_paths.add(relative_path)
        audit.check(
            row["category"] == "pre_stage4_tracked_baseline",
            f"protected category: {relative_path}",
        )
        path = ROOT / relative_path
        audit.check(path.is_file(), f"protected file exists: {relative_path}")
        if path.is_file():
            audit.check(
                sha256(path) == row["sha256"],
                f"protected hash unchanged: {relative_path}",
            )
    for critical in (
        "04_analysis/assignment_1H.csv",
        "04_analysis/assignment_13C_stage3.csv",
        "04_analysis/mae.csv",
        "04_analysis/linear_fit.csv",
        "04_analysis/final_shift_sensitivity.csv",
        "04_analysis/scripts/verify_stage2.py",
        "04_analysis/scripts/verify_stage3.py",
        "05_report/final_draft_zh.docx",
        "05_report/final_draft_zh.pdf",
        "05_report/final_draft_ru.docx",
        "05_report/final_draft_ru.pdf",
        "06_defense/slides.pptx",
        "06_defense/slides_preview.pdf",
    ):
        audit.check(critical in protected_paths, f"critical pre-Stage-4 file is protected: {critical}")

    assignment_1h = read_csv(ANALYSIS / "assignment_1H.csv")
    assignment_13c = read_csv(ANALYSIS / "assignment_13C_stage3.csv")
    mae_rows = read_csv(ANALYSIS / "mae.csv")
    fit_rows = read_csv(ANALYSIS / "linear_fit.csv")
    sensitivity_rows = read_csv(ANALYSIS / "final_shift_sensitivity.csv")
    audit.check(len(assignment_1h) == 10, "assignment_1H has ten MAE environments")
    audit.check(len(assignment_13c) == 10, "assignment_13C_stage3 has ten carbons")
    audit.check(len(mae_rows) == 18, "mae.csv has eighteen rows")
    audit.check(len(fit_rows) == 18, "linear_fit.csv has eighteen rows")
    audit.check(len(sensitivity_rows) == 10, "sensitivity CSV has ten rows")

    main_metrics = {
        row["nucleus"]: row
        for row in mae_rows
        if row["comparison"] == "main" and row["dataset"] == "main:B3LYP/def2-TZVP:gas"
    }
    main_fits = {
        row["nucleus"]: row
        for row in fit_rows
        if row["comparison"] == "main" and row["dataset"] == "main:B3LYP/def2-TZVP:gas"
    }
    sensitivity = {
        (row["nucleus"], row["contrast"]): row for row in sensitivity_rows
    }
    audit.check(set(main_metrics) == {"1H", "13C"}, "main MAE has 1H and 13C")
    audit.check(set(main_fits) == {"1H", "13C"}, "main fits have 1H and 13C")

    metric_values = [
        f4(main_metrics["1H"]["mae_before_ppm"]),
        f4(main_metrics["13C"]["mae_before_ppm"]),
        f4(main_metrics["1H"]["max_abs_dev_ppm"]),
        f4(main_metrics["13C"]["max_abs_dev_ppm"]),
        f4(main_metrics["1H"]["mae_after_ppm"]),
        f4(main_metrics["13C"]["mae_after_ppm"]),
        f4(main_metrics["1H"]["loo_mae_after_ppm"]),
        f4(main_metrics["13C"]["loo_mae_after_ppm"]),
        f4(main_metrics["13C"]["max_abs_dev_after_ppm"]),
    ]
    fit_values_rounded = [
        f5(main_fits["1H"]["a_ppm"]),
        f5(abs(float(main_fits["1H"]["b"]))),
        f5(main_fits["1H"]["r2"]),
        f5(main_fits["13C"]["a_ppm"]),
        f5(abs(float(main_fits["13C"]["b"]))),
        f5(main_fits["13C"]["r2"]),
    ]
    fit_values_full = [
        f8(main_fits["1H"]["a_ppm"]),
        f8(abs(float(main_fits["1H"]["b"]))),
        f8(main_fits["1H"]["r2"]),
        f8(main_fits["13C"]["a_ppm"]),
        f8(abs(float(main_fits["13C"]["b"]))),
        f8(main_fits["13C"]["r2"]),
    ]
    sensitivity_values = [
        f4(sensitivity[("1H", "def2-TZVP -> pcSseg-2")]["mean_abs_change_ppm"]),
        f4(sensitivity[("1H", "def2-TZVP -> pcSseg-2")]["max_abs_change_ppm"]),
        f4(sensitivity[("13C", "def2-TZVP -> pcSseg-2")]["mean_abs_change_ppm"]),
        f4(sensitivity[("13C", "def2-TZVP -> pcSseg-2")]["max_abs_change_ppm"]),
        f4(sensitivity[("1H", "gas -> CPCM(chloroform)")]["mean_abs_change_ppm"]),
        f4(sensitivity[("13C", "gas -> CPCM(chloroform)")]["mean_abs_change_ppm"]),
        f4(sensitivity[("13C", "gas -> CPCM(chloroform)")]["max_abs_change_ppm"]),
    ]
    core_values = metric_values + fit_values_rounded + sensitivity_values
    c8 = next(row for row in assignment_13c if row["atom_assignment"] == "C8")
    c9 = next(row for row in assignment_13c if row["atom_assignment"] == "C9")
    c8_swapped = float(c8["delta_calc_ppm"]) - float(c9["delta_exp_ppm"])
    c9_swapped = float(c9["delta_calc_ppm"]) - float(c8["delta_exp_ppm"])
    c1_pair = ["62.4818", "46.7954"]
    swapped_values = [
        f4(c8_swapped),
        f4(c9_swapped),
    ]
    extended_values = core_values + swapped_values + c1_pair
    audit_values = metric_values + fit_values_full + sensitivity_values + swapped_values
    qa_values = (
        [f6(main_metrics["1H"]["mae_before_ppm"]),
         f6(main_metrics["13C"]["mae_before_ppm"]),
         f6(main_metrics["1H"]["max_abs_dev_ppm"]),
         f6(main_metrics["13C"]["max_abs_dev_ppm"]),
         f6(main_metrics["1H"]["mae_after_ppm"]),
         f6(main_metrics["13C"]["mae_after_ppm"]),
         f6(main_metrics["1H"]["loo_mae_after_ppm"]),
         f6(main_metrics["13C"]["loo_mae_after_ppm"]),
         f6(main_metrics["13C"]["max_abs_dev_after_ppm"])]
        + fit_values_full
        + sensitivity_values
        + swapped_values
        + c1_pair
    )

    audit_text = read_text(ANALYSIS / "stage4_consistency_audit.md")
    qa_text = read_text(DEFENSE / "qa_notes.md")
    script_ru = read_text(DEFENSE / "speaker_script_ru.md")
    script_zh = read_text(DEFENSE / "speaker_script_zh_check.md")
    task_text = read_text(ADMIN / "stage4_local_task_matrix.md")
    checklist_text = read_text(DEFENSE / "submission_checklist.md")
    review_text = read_text(DEFENSE / "review_comments.md")
    rehearsal_text = read_text(DEFENSE / "mock_defense_plan.md")
    contribution_text = read_text(ADMIN / "contribution_log.md")
    decision_text = read_text(ADMIN / "stage4_owner_decisions.md")
    provenance_text = read_text(ROOT / "DATA_PROVENANCE.md")
    readme_text = read_text(ROOT / "README.md")
    public_repository = "https://github.com/cuiz12031-bot/quantumchem-camphor-nmr"

    require_tokens(audit, audit_text, audit_values, "Stage 4 audit")
    require_tokens(audit, qa_text, qa_values, "Q&A bank")
    require_tokens(audit, script_ru, language_tokens(extended_values, True), "Russian script")
    require_tokens(audit, script_zh, extended_values, "Chinese script check")
    for phrase in ("TZVP→pcSseg-2", "mean_abs_change_ppm", "mean |Δδ|"):
        audit.check(phrase in audit_text, f"Stage 4 audit identifies sensitivity terminology: {phrase}")
    provenance_flat = " ".join(provenance_text.split())
    for token in (
        "independent work of Cui Zhihao",
        "all project data",
        "supplied or produced by Cui Zhihao",
        "had received no",
        "explicit owner confirmation",
        "旁观者和老师查阅",
        "самостоятельной работой",
        "не поступили",
        public_repository,
    ):
        audit.check(token in provenance_flat, f"trilingual provenance statement contains: {token}")
    audit.check(
        provenance_text.count(public_repository) == 4,
        "trilingual provenance statement links the public repository in all three languages",
    )

    zh_docx = REPORT / "final_draft_zh_stage4_v1.docx"
    en_docx = REPORT / "final_draft_en_stage4_v1.docx"
    ru_docx = REPORT / "final_draft_ru_stage4_v1.docx"
    zh_pdf = REPORT / "final_draft_zh_stage4_v1.pdf"
    en_pdf = REPORT / "final_draft_en_stage4_v1.pdf"
    ru_pdf = REPORT / "final_draft_ru_stage4_v1.pdf"
    validate_docx_structure(audit, zh_docx, "Stage 4 Chinese DOCX")
    validate_docx_structure(audit, en_docx, "Stage 4 English DOCX")
    validate_docx_structure(audit, ru_docx, "Stage 4 Russian DOCX")
    zh_pages, zh_pdf_text = validate_pdf_layout(
        audit,
        zh_pdf,
        "Stage 4 Chinese PDF",
        min_pages=6,
        max_pages=10,
    )
    en_pages, en_pdf_text = validate_pdf_layout(
        audit,
        en_pdf,
        "Stage 4 English PDF",
        min_pages=6,
        max_pages=10,
    )
    ru_pages, ru_pdf_text = validate_pdf_layout(
        audit,
        ru_pdf,
        "Stage 4 Russian PDF",
        min_pages=6,
        max_pages=10,
    )
    audit.check(zh_pages == 6, f"Stage 4 Chinese report is 6 pages: {zh_pages}")
    audit.check(en_pages == 7, f"Stage 4 English report is 7 pages: {en_pages}")
    audit.check(ru_pages == 7, f"Stage 4 Russian report is 7 pages: {ru_pages}")
    zh_text = " ".join(assignment_text(zh_docx).split())
    en_text = " ".join(assignment_text(en_docx).split())
    ru_text = " ".join(assignment_text(ru_docx).split())
    zh_pdf_text = " ".join(zh_pdf_text.split())
    en_pdf_text = " ".join(en_pdf_text.split())
    ru_pdf_text = " ".join(ru_pdf_text.split())
    zh_pdf_compact = re.sub(r"\s+", "", zh_pdf_text)
    require_tokens(audit, zh_text, core_values, "Stage 4 Chinese DOCX")
    require_tokens(audit, zh_pdf_text, core_values, "Stage 4 Chinese PDF")
    require_tokens(audit, en_text, core_values, "Stage 4 English DOCX")
    require_tokens(audit, en_pdf_text, core_values, "Stage 4 English PDF")
    require_tokens(audit, ru_text, language_tokens(core_values, True), "Stage 4 Russian DOCX")
    require_tokens(audit, ru_pdf_text, language_tokens(core_values, True), "Stage 4 Russian PDF")
    for token in ("b5cd5b3", "fde8569", "2026-12-25", "stage4_consistency_audit.md"):
        audit.check(token in zh_text and token in zh_pdf_text, f"Chinese Stage 4 status/index token {token}")
    for token in ("b5cd5b3", "fde8569", "2026-12-25", "stage4_consistency_audit.md"):
        audit.check(token in en_text and token in en_pdf_text, f"English Stage 4 status/index token {token}")
    for token in ("b5cd5b3", "fde8569", "25.12.2026", "stage4_consistency_audit.md"):
        audit.check(token in ru_text and token in ru_pdf_text, f"Russian Stage 4 status/index token {token}")
    decision_flat = " ".join(decision_text.split())
    for token in (
        "独立工作与数据来源",
        "本报告为崔智豪的独立工作结果",
        "均来源于崔智豪",
        "仍未收到任何与本项目相关的代码或计算结果",
        public_repository,
    ):
        audit.check(token in zh_text and token in zh_pdf_compact, f"Chinese provenance statement: {token}")
    for token in (
        "Independent work and data provenance",
        "independent work",
        "provided by Cui Zhihao",
        "email had still received no",
        "Public repository",
        public_repository,
    ):
        audit.check(token in en_text and token in en_pdf_text, f"English provenance statement: {token}")
    for token in (
        "Самостоятельная работа и данные",
        "результатом самостоятельной работы",
        "получены от Цуй Чжихао",
        "электронную почту не поступили",
        public_repository,
    ):
        audit.check(token in ru_text and token in ru_pdf_text, f"Russian provenance statement: {token}")
    audit.check(len(Document(str(zh_docx)).tables) == 7, "Chinese local final report keeps seven tables")
    audit.check(len(Document(str(en_docx)).tables) == 7, "English report keeps seven tables")
    audit.check(len(Document(str(ru_docx)).tables) == 7, "Russian local final report keeps seven tables")
    for language, path in (
        ("Chinese", zh_docx),
        ("English", en_docx),
        ("Russian", ru_docx),
    ):
        audit.check(
            len(Document(str(path)).tables[0].rows) == 8,
            f"{language} metadata table includes the provenance row",
        )
    for phrase in (
        "Owner-approved local wording",
        "Chinese, English, and Russian",
        "records only work supported by evidence",
        "in-sample calibration",
        "leave-one-out",
    ):
        audit.check(phrase in en_text and phrase in en_pdf_text, f"English owner-decision wording: {phrase}")
    audit.check(
        "Quantum-chemical methods for molecular and crystalline systems" in en_pdf_text,
        "English PDF has the English running header",
    )
    audit.check(
        "量子化学方法描述分子与晶体体系性质" not in en_pdf_text,
        "English PDF has no Chinese running header",
    )

    for pdf_path, label in (
        (zh_pdf, "Stage 4 Chinese report"),
        (en_pdf, "Stage 4 English report"),
        (ru_pdf, "Stage 4 Russian report"),
    ):
        render_pdf(audit, pdf_path, label)

    script_replicas = re.findall(r"^Реплика: (.+)$", script_ru, re.MULTILINE)
    audit.check(len(script_replicas) == 7, "Russian script has seven verbatim replicas")
    script_words = sum(
        len(re.findall(r"[A-Za-zА-Яа-яЁё0-9¹²³]+", replica))
        for replica in script_replicas
    )
    audit.check(600 <= script_words <= 900, f"Russian script length is plausible for 7-8 minutes: {script_words}")
    audit.check(script_ru.count("**Обязательные данные:**") == 7, "Russian script gives mandatory data per slide")
    audit.check(script_ru.count("**Не переусердствовать:**") == 7, "Russian script gives overclaim boundary per slide")
    audit.check(len(re.findall(r"^## Слайд [1-7] — ", script_ru, re.MULTILINE)) == 7, "Russian script has seven slide sections")
    audit.check(len(re.findall(r"^## 第 [1-7] 页", script_zh, re.MULTILINE)) == 7, "Chinese check has seven slide sections")
    audit.check(script_zh.count("**不可越界：**") == 7, "Chinese check gives overclaim boundary per slide")

    slides_path = DEFENSE / "slides_stage4_v1.pptx"
    presentation = Presentation(slides_path)
    slide_count = len(presentation.slides)
    audit.check(slide_count == 7, f"Stage 4 PPTX has seven slides: {slide_count}")
    slide_text, slide_texts = pptx_text(presentation)
    notes_texts = [slide.notes_slide.notes_text_frame.text for slide in presentation.slides]
    combined_slide_text = slide_text + "\n" + "\n".join(notes_texts)
    native_tables = sum(
        1
        for slide in presentation.slides
        for shape in slide.shapes
        if getattr(shape, "has_table", False)
    )
    audit.check(native_tables == 2, "Stage 4 PPTX retains two native tables")
    audit.check("25.12.2026" in slide_text, "Stage 4 cover date is versioned")
    audit.check("final_draft_ru_stage4_v1.docx" in slide_text, "Stage 4 slide source points to versioned report")
    audit.check("MAE 1,7340" not in slide_text, "slide 3 no longer calls atomic shift change experimental MAE")
    audit.check("MAE 0,0232" not in slide_text, "slide 3 proton callout no longer uses MAE label")
    audit.check("mean |Δδ|" in slide_text and "mean|Δδ|" not in slide_text, "slide 3 displays mean |Δδ|")
    require_tokens(audit, combined_slide_text, language_tokens(extended_values, True), "Stage 4 PPTX text/notes")

    expected_times = [35, 55, 65, 65, 75, 75, 55]
    parsed_times: list[int] = []
    recognized_note_prefixes = re.compile(
        r"^(Время:|Тезис:|Числа:|Риски|Сравнение:|Неоднозначност[ьи]|中文备注|Источник:|Реплика:)"
    )
    slide_width = presentation.slide_width
    slide_height = presentation.slide_height
    for slide_number, (slide, note, replica) in enumerate(
        zip(presentation.slides, notes_texts, script_replicas),
        1,
    ):
        audit.check("\ufffd" not in note, f"slide {slide_number} notes encoding")
        audit.check("Время:" in note, f"slide {slide_number} notes timing label")
        audit.check("Тезис:" in note, f"slide {slide_number} notes thesis label")
        audit.check("中文备注" in note, f"slide {slide_number} notes Chinese check")
        audit.check(f"Реплика: {replica}" in note, f"slide {slide_number} notes exact verbatim script")
        note_lines = [line.strip() for line in note.splitlines() if line.strip()]
        audit.check(len(note_lines) >= 5, f"slide {slide_number} notes have structured bullet paragraphs")
        audit.check(
            all(recognized_note_prefixes.match(line) for line in note_lines),
            f"slide {slide_number} notes use only complete labelled bullet paragraphs",
        )
        match = re.search(r"Время:\s*(\d+):(\d+)", note)
        audit.check(match is not None, f"slide {slide_number} planned time is parseable")
        if match:
            parsed_times.append(int(match.group(1)) * 60 + int(match.group(2)))
        text_shapes = []
        for shape in slide.shapes:
            audit.check(
                shape.left >= -100
                and shape.top >= -100
                and shape.left + shape.width <= slide_width + 100
                and shape.top + shape.height <= slide_height + 100,
                f"slide {slide_number} shape inside page: {shape.name}",
            )
            if shape_text(shape):
                text_shapes.append(shape)
        overlaps = []
        for index, left in enumerate(text_shapes):
            for right in text_shapes[index + 1 :]:
                overlap_x = min(left.left + left.width, right.left + right.width) - max(
                    left.left, right.left
                )
                overlap_y = min(left.top + left.height, right.top + right.height) - max(
                    left.top, right.top
                )
                if overlap_x > 9144 and overlap_y > 9144:
                    overlaps.append((left.name, right.name))
        audit.check(not overlaps, f"slide {slide_number} text shapes do not overlap: {overlaps}")
        audit.check("\ufffd" not in slide_texts[slide_number - 1], f"slide {slide_number} visible text encoding")
        visible_text = slide_texts[slide_number - 1]
        visible_lower = visible_text.lower()
        audit.check(
            "самостоятельная работа" in visible_lower,
            f"slide {slide_number} declares Cui Zhihao independent work",
        )
        audit.check(
            "Цуй Чжихао" in visible_text
            and "данные проекта" in visible_lower
            and "код и результаты" in visible_lower,
            f"slide {slide_number} declares Cui Zhihao data/code/results provenance",
        )
        audit.check(
            "25.12.2026" in visible_text and "не поступили" in visible_lower,
            f"slide {slide_number} records owner-confirmed email status",
        )
        audit.check(
            "SDBS" in visible_text and "BMRB" in visible_text,
            f"slide {slide_number} distinguishes cited public sources",
        )
        audit.check(
            public_repository in visible_text,
            f"slide {slide_number} shows the public GitHub repository",
        )
    audit.check(parsed_times == expected_times, f"slide times match script: {parsed_times}")
    audit.check(sum(parsed_times) == 425, f"speaker notes total 425 seconds: {sum(parsed_times)}")
    audit.check(420 <= sum(parsed_times) <= 480, "speaker notes stay within 7-8 minutes")

    slide_pdf = DEFENSE / "slides_preview_stage4_v1.pdf"
    preview_pages, preview_text = validate_pdf_layout(
        audit,
        slide_pdf,
        "Stage 4 slide preview PDF",
        min_pages=7,
        max_pages=7,
    )
    audit.check(preview_pages == 7 and len(preview_text) > 1000, "slide preview has seven text pages")
    render_pdf(audit, slide_pdf, "Stage 4 slide preview")

    for item in ("4.1", "4.2", "4.3", "4.4", "4.5"):
        audit.check(f"| {item} |" in task_text, f"task matrix extracts original Stage 4 item {item}")
    for pending_phrase in (
        "Pending — 另一位参与者",
        "Owner wording decided — 4.1 意见尚未形成",
        "Local preparation complete — 待两人本人",
        "实际彩排未发生",
        "正式提交待本人/外部授权",
    ):
        audit.check(pending_phrase in task_text, f"task matrix keeps pending state: {pending_phrase}")
    audit.check("STATUS: PENDING" in review_text, "review comments remain explicitly pending")
    audit.check("No review comments have been received" in review_text, "no fabricated review comments")
    audit.check("尚未进行双人预答辩" in rehearsal_text, "rehearsal plan is not recorded as completed")
    audit.check(not (DEFENSE / "mock_defense.md").exists(), "no fabricated final mock-defense record")
    audit.check(checklist_text.count("- [ ]") >= 10, "submission checklist has open human gates")
    audit.check(checklist_text.count("- [x]") >= 7, "submission checklist records local/owner completed checks")
    for token in (
        "中文、英文、俄文各一份本地定稿",
        "科学限定语和贡献声明已按现有证据定稿",
        "阶段 4 v1",
        "三语报告首页和 7 张幻灯片的每一页",
        public_repository,
    ):
        audit.check(token in checklist_text, f"submission checklist records owner decision: {token}")
    audit.check(
        "## Q24. 谁完成了当前输出" in qa_text
        and public_repository in qa_text
        and "邮箱仍未收到任何与本项目相关的" in qa_text
        and "不是自动工具检查邮箱所得" in qa_text,
        "Q&A bank includes the owner-confirmed provenance and email-status question",
    )
    for stage4_id in ("4.1", "4.2", "4.3", "4.4", "4.5"):
        audit.check(f"| 4 | {stage4_id} |" in contribution_text, f"contribution log has Stage 4 task {stage4_id}")
    audit.check(
        "Prepared locally — personal/external action pending" in contribution_text,
        "contribution log separates local preparation from personal/external action",
    )
    row_42 = next(
        (line for line in contribution_text.splitlines() if line.startswith("| 4 | 4.2 |")),
        "",
    )
    audit.check(
        "Owner wording decided" in row_42
        and "stage4_owner_decisions.md" in row_42
        and "| Completed |" not in row_42,
        "contribution log records the owner wording decision without falsely closing 4.2",
    )
    row_45 = next(
        (line for line in contribution_text.splitlines() if line.startswith("| 4 | 4.5 |")),
        "",
    )
    audit.check(
        "Prepared locally — submission pending authorization" in row_45
        and "| Submitted |" not in row_45
        and "| Accepted |" not in row_45,
        "Stage 4 submission is not marked submitted/accepted",
    )
    for version_name in (
        "final_draft_zh_stage4_v1.docx",
        "final_draft_en_stage4_v1.docx",
        "final_draft_ru_stage4_v1.docx",
        "slides_stage4_v1.pptx",
    ):
        audit.check(version_name in contribution_text, f"document revision record includes {version_name}")
    for token in (
        "中文、英文、俄文",
        "BMRB 实验编号",
        "计算排序不确认",
        "样本内校准与留一验证分开",
        "30% / 50% / 20% 比例不改",
        "不联系刘译翔或教师",
        "不进行正式提交",
        "独立工作与数据来源声明",
        public_repository,
        "不是自动工具检查邮箱",
    ):
        audit.check(token in decision_flat, f"owner decision record contains: {token}")
    audit.check(
        "At the time of local completion" in readme_text
        and "remained local and uncommitted/unpushed" in readme_text
        and "explicitly instructed the Stage 4 package" in readme_text
        and "it does not authorize contact" in readme_text
        and "formal course submission" in readme_text,
        "root README records historical local-only completion and separate upload authorization",
    )
    audit.check(
        "Chinese, English, and Russian, one version each" in readme_text,
        "root README records the owner's three-language decision",
    )
    audit.check("fde8569972eb7b0fd1a6a7abb7fb9b012104dbc3" in readme_text, "root README records Stage 4 baseline commit")
    audit.check(
        "Independent work and data provenance" in readme_text
        and "业主确认，2026-12-25" in readme_text
        and "DATA_PROVENANCE.md" in readme_text
        and public_repository in readme_text,
        "root README prominently records the owner-confirmed provenance statement and public repository",
    )

    manifest_rows = csv_rows["06_defense/submission_manifest.csv"]
    hash_rows = csv_rows["06_defense/submission_hashes.csv"]
    audit.check(len(manifest_rows) == 34, "submission manifest has thirty-four indexed items")
    audit.check(len(hash_rows) == 33, "submission hash list has thirty-three files")
    manifest_by_path = {row["relative_path"]: row for row in manifest_rows}
    for pending_path, pending_status in (
        ("06_defense/review_comments.md", "pending_reviewer"),
        ("06_defense/mock_defense_plan.md", "actual_rehearsal_pending"),
        ("06_defense/submission_checklist.md", "human_gates_open"),
    ):
        audit.check(
            manifest_by_path[pending_path]["local_status"] == pending_status,
            f"submission manifest preserves pending status: {pending_path}",
        )
    for final_report in (
        "05_report/final_draft_zh_stage4_v1.pdf",
        "05_report/final_draft_en_stage4_v1.pdf",
        "05_report/final_draft_ru_stage4_v1.pdf",
        "05_report/final_draft_zh_stage4_v1.docx",
        "05_report/final_draft_en_stage4_v1.docx",
        "05_report/final_draft_ru_stage4_v1.docx",
    ):
        audit.check(
            manifest_by_path[final_report]["local_status"] == "owner_approved_local_final",
            f"submission manifest marks owner-approved local final wording: {final_report}",
        )
    audit.check(
        manifest_by_path["00_admin/stage4_owner_decisions.md"]["local_status"] == "ready",
        "submission manifest indexes the owner decision record",
    )
    audit.check(
        manifest_by_path["DATA_PROVENANCE.md"]["category"] == "provenance_statement"
        and manifest_by_path["DATA_PROVENANCE.md"]["local_status"] == "ready",
        "submission manifest indexes the unified provenance statement",
    )
    hash_paths = set()
    for row in hash_rows:
        relative_path = row["relative_path"]
        hash_paths.add(relative_path)
        path = ROOT / relative_path
        audit.check(path.is_file(), f"submission hash path exists: {relative_path}")
        if path.is_file():
            audit.check(
                sha256(path) == row["sha256"],
                f"submission hash matches: {relative_path}",
            )
            audit.check(
                int(row["bytes"]) == path.stat().st_size,
                f"submission byte count matches: {relative_path}",
            )
    for row in manifest_rows:
        relative_path = row["relative_path"]
        if relative_path != "06_defense/submission_hashes.csv":
            audit.check(relative_path in hash_paths, f"manifest entry is hashed: {relative_path}")

    print(f"Checks: {audit.checks}")
    print(f"Failures: {len(audit.failures)}")
    for failure in audit.failures[:80]:
        print(f"FAIL: {failure}")
    if audit.failures:
        raise SystemExit(1)
    print("STAGE 4 AUDIT PASS")


if __name__ == "__main__":
    main()

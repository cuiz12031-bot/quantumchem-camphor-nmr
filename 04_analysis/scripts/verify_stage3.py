"""Non-interactive audit of all locally completed Stage 3 analysis outputs."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import statistics
import sys
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[2]
QUANTUMCHEM_ROOT = ROOT.parents[1]
PYTHON_LIBS = QUANTUMCHEM_ROOT / ".pylibs"
if str(PYTHON_LIBS) not in sys.path:
    sys.path.insert(0, str(PYTHON_LIBS))

import pdfplumber
from docx import Document
from PIL import Image
from pptx import Presentation
from pypdf import PdfReader


ANALYSIS = ROOT / "04_analysis"
EXPERIMENT = ROOT / "03_experiment"
REPORT = ROOT / "05_report"
DEFENSE = ROOT / "06_defense"
EXTERNAL_ROOT = QUANTUMCHEM_ROOT / "external_data" / "camphor_nmr"
STAGE1_PRODUCTION = EXTERNAL_ROOT / "stage1" / "production"
STAGE2_PRODUCTION = EXTERNAL_ROOT / "stage2" / "production"


C_ENVIRONMENTS = [
    ("C1", (1,), "C1"),
    ("C2", (2,), "C2"),
    ("C3", (3,), "C3"),
    ("C4", (4,), "C4"),
    ("C5", (5,), "C5"),
    ("C6", (6,), "C6"),
    ("C7", (7,), "C7"),
    ("C8", (8,), "C8"),
    ("C9", (9,), "C9"),
    ("C10", (10,), "C10"),
]

H_ENVIRONMENTS = [
    ("H12", (12,), "C3"),
    ("H13", (13,), "C3"),
    ("H14", (14,), "C4"),
    ("H15", (15,), "C5"),
    ("H16", (16,), "C5"),
    ("H17", (17,), "C6"),
    ("H18", (18,), "C6"),
    ("H19+H20+H21", (19, 20, 21), "C8"),
    ("H22+H23+H24", (22, 23, 24), "C9"),
    ("H25+H26+H27", (25, 26, 27), "C10"),
]

MAIN_1H_DATASET = "main:B3LYP/def2-TZVP:gas"
MAIN_13C_DATASET = "main:B3LYP/def2-TZVP:gas"


class Audit:
    def __init__(self) -> None:
        self.checks = 0
        self.failures: list[str] = []

    def check(self, condition: bool, message: str) -> None:
        self.checks += 1
        if not condition:
            self.failures.append(message)

    def near(
        self,
        actual: float,
        expected: float,
        tolerance: float,
        message: str,
    ) -> None:
        self.check(
            math.isfinite(actual)
            and math.isfinite(expected)
            and abs(actual - expected) <= tolerance,
            f"{message}: actual={actual!r}, expected={expected!r}, tol={tolerance:g}",
        )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def protected_path(relative_path: str) -> Path:
    repository_path = ROOT / relative_path
    if repository_path.exists() or not relative_path.startswith("deliverables/"):
        return repository_path
    return QUANTUMCHEM_ROOT / relative_path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def require_table_shape(
    audit: Audit,
    name: str,
    rows: list[dict[str, str]],
    expected_rows: int,
    required_columns: Iterable[str],
) -> None:
    audit.check(len(rows) == expected_rows, f"{name}: expected {expected_rows} rows")
    required = list(required_columns)
    for column in required:
        audit.check(
            bool(rows) and column in rows[0],
            f"{name}: missing column {column}",
        )
    for row_index, row in enumerate(rows, 2):
        for column in required:
            audit.check(
                column in row and row[column] is not None and row[column].strip() != "",
                f"{name}: empty {column} on CSV line {row_index}",
            )


def output_field(text: str, prefix: str) -> str | None:
    for line in text.splitlines():
        if line.strip().startswith(prefix) and "...." in line:
            return line.split("....", 1)[1].strip()
    return None


def output_shieldings(text: str) -> list[tuple[int, str, float, float]]:
    start = text.rfind("CHEMICAL SHIELDING SUMMARY")
    if start < 0:
        return []
    rows: list[tuple[int, str, float, float]] = []
    pattern = re.compile(
        r"^\s*(\d+)\s+([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$"
    )
    for line in text[start:].splitlines():
        match = pattern.match(line)
        if match:
            rows.append(
                (
                    int(match.group(1)) + 1,
                    match.group(2),
                    float(match.group(3)),
                    float(match.group(4)),
                )
            )
        elif rows:
            break
    return rows


def read_xyz(path: Path) -> tuple[list[str], list[tuple[float, float, float]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    atom_count = int(lines[0])
    symbols: list[str] = []
    coordinates: list[tuple[float, float, float]] = []
    for line in lines[2 : 2 + atom_count]:
        fields = line.split()
        symbols.append(fields[0])
        coordinates.append(tuple(float(value) for value in fields[1:4]))
    return symbols, coordinates


def same_geometry(left: Path, right: Path) -> bool:
    if not left.exists() or not right.exists():
        return False
    left_symbols, left_coordinates = read_xyz(left)
    right_symbols, right_coordinates = read_xyz(right)
    if left_symbols != right_symbols or len(left_coordinates) != len(right_coordinates):
        return False
    return max(
        abs(a - b)
        for left_xyz, right_xyz in zip(left_coordinates, right_coordinates)
        for a, b in zip(left_xyz, right_xyz)
    ) <= 1.0e-8


def read_orca_job(
    audit: Audit,
    directory: Path,
    *,
    keywords: str,
    basis: str,
    components: tuple[str, str],
    gas: bool,
    shieldings_expected: int,
    reference_geometry: Path,
) -> dict[str, object]:
    metadata_path = directory / "metadata.json"
    audit.check(metadata_path.exists(), f"{directory.name}: metadata exists")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    job = metadata["job_name"]
    input_path = directory / f"{job}.inp"
    output_path = directory / f"{job}.out"
    error_path = directory / f"{job}.err"
    geometry_path = directory / "geometry.xyz"

    for path in (input_path, output_path, error_path, geometry_path):
        audit.check(path.exists(), f"{job}: missing {path.name}")
    output_text = output_path.read_text(encoding="utf-8", errors="replace")
    input_lines = [
        line.strip()
        for line in input_path.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("!")
    ]
    parsed = output_shieldings(output_text)
    metadata_rows = [
        (
            int(row["atom_id"]),
            row["element"],
            float(row["sigma_ppm"]),
            float(row["anisotropy_ppm"]),
        )
        for row in metadata.get("shieldings", [])
    ]
    cycles = [
        int(value)
        for value in re.findall(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", output_text)
    ]

    audit.check(metadata.get("return_code") == 0, f"{job}: metadata return code")
    audit.check(metadata.get("normal_termination") is True, f"{job}: normal termination metadata")
    audit.check("ORCA TERMINATED NORMALLY" in output_text, f"{job}: normal termination output")
    audit.check(error_path.stat().st_size == 0, f"{job}: stderr is not empty")
    audit.check(metadata.get("simple_keywords") == keywords, f"{job}: metadata keywords")
    audit.check(input_lines == [f"! {keywords}"], f"{job}: input keywords")
    audit.check(
        f"Your calculation utilizes the basis: {basis}" in output_text,
        f"{job}: actual basis {basis}",
    )
    audit.check(
        output_field(output_text, "Exchange Functional") == components[0],
        f"{job}: exchange functional",
    )
    audit.check(
        output_field(output_text, "Correlation Functional") == components[1],
        f"{job}: correlation functional",
    )
    audit.check(
        re.search(r"Choice of magnetic origin\s+\.+\s+GIAO", output_text) is not None,
        f"{job}: GIAO magnetic origin",
    )
    if gas:
        audit.check("CPCM SOLVATION MODEL" not in output_text, f"{job}: unexpected CPCM")
    else:
        audit.check("CPCM SOLVATION MODEL" in output_text, f"{job}: missing CPCM")
        audit.check(
            re.search(r"Solvent:\s+\.+\s+CHLOROFORM\s*$", output_text, re.MULTILINE)
            is not None,
            f"{job}: chloroform solvent",
        )
    audit.check(len(parsed) == shieldings_expected, f"{job}: shielding count")
    audit.check(len(metadata_rows) == shieldings_expected, f"{job}: metadata shieldings")
    audit.check(parsed == metadata_rows, f"{job}: output/metadata shielding mismatch")
    audit.check(bool(cycles) and cycles[-1] > 0, f"{job}: SCF cycle record")
    audit.check(sha256(input_path) == metadata.get("input_sha256"), f"{job}: input SHA-256")
    audit.check(sha256(output_path) == metadata.get("output_sha256"), f"{job}: output SHA-256")
    audit.check(
        "Program Version 6.1.1  -  RELEASE   -" in output_text,
        f"{job}: ORCA version",
    )
    audit.check(
        same_geometry(geometry_path, reference_geometry),
        f"{job}: fixed reference geometry changed",
    )
    return {"job": job, "rows": parsed}


def tms_means(rows: list[tuple[int, str, float, float]]) -> dict[str, float]:
    carbon = [sigma for _, element, sigma, _ in rows if element == "C"]
    hydrogen = [sigma for _, element, sigma, _ in rows if element == "H"]
    if len(carbon) != 4 or len(hydrogen) != 12:
        raise ValueError("TMS must contain four C and twelve H nuclei")
    return {"13C": statistics.mean(carbon), "1H": statistics.mean(hydrogen)}


def calculation_result(
    camphor_rows: list[tuple[int, str, float, float]],
    tms_rows: list[tuple[int, str, float, float]],
) -> dict[str, dict[tuple[str, int], float]]:
    means = tms_means(tms_rows)
    sigmas: dict[tuple[str, int], float] = {}
    deltas: dict[tuple[str, int], float] = {}
    for atom_id, element, sigma, _ in camphor_rows:
        if element not in {"C", "H"}:
            continue
        nucleus = "13C" if element == "C" else "1H"
        sigmas[(nucleus, atom_id)] = sigma
        deltas[(nucleus, atom_id)] = means[nucleus] - sigma
    return {"sigma": sigmas, "delta": deltas}


def validate_group_table(
    audit: Audit,
    name: str,
    rows: list[dict[str, str]],
    group_key: str,
    groups: list[str],
    expected: dict[str, dict[str, dict[tuple[str, int], float]]],
) -> None:
    require_table_shape(
        audit,
        name,
        rows,
        len(groups) * 26,
        [group_key, "nucleus", "atom", "sigma_ppm", "delta_ppm"],
    )
    seen: set[tuple[str, str, int]] = set()
    for row in rows:
        group = row[group_key]
        nucleus = row["nucleus"]
        atom_id = int(row["atom"])
        key = (group, nucleus, atom_id)
        seen.add(key)
        audit.check(group in expected, f"{name}: unexpected group {group}")
        shift_key = (nucleus, atom_id)
        audit.check(
            shift_key in expected[group]["sigma"]
            and shift_key in expected[group]["delta"],
            f"{name}: unexpected nucleus {key}",
        )
        stored_sigma = float(row["sigma_ppm"])
        stored_delta = float(row["delta_ppm"])
        audit.check(
            math.isfinite(stored_sigma) and math.isfinite(stored_delta),
            f"{name}: non-finite value {key}",
        )
        audit.near(
            stored_sigma,
            expected[group]["sigma"][shift_key],
            6.5e-5,
            f"{name}: sigma {key}",
        )
        audit.near(
            stored_delta,
            expected[group]["delta"][shift_key],
            6.5e-5,
            f"{name}: delta {key}",
        )
    wanted = {
        (group, nucleus, atom_id)
        for group in groups
        for nucleus, atom_ids in (
            ("13C", range(1, 11)),
            ("1H", range(12, 28)),
        )
        for atom_id in atom_ids
    }
    audit.check(seen == wanted, f"{name}: complete C1-C10/H12-H27 domain")


def table_shift_set(
    rows: list[dict[str, str]],
    group_key: str,
    group: str,
) -> dict[str, dict[tuple[str, int], float]]:
    sigma: dict[tuple[str, int], float] = {}
    delta: dict[tuple[str, int], float] = {}
    for row in rows:
        if row.get(group_key) != group:
            continue
        key = (row["nucleus"], int(row["atom"]))
        sigma[key] = float(row["sigma_ppm"])
        delta[key] = float(row["delta_ppm"])
    return {"sigma": sigma, "delta": delta}


def grouped_observations(
    audit: Audit,
    table_name: str,
    shifts: dict[str, dict[tuple[str, int], float]],
    nucleus: str,
    peak_by_environment: dict[str, str],
    experimental_by_peak: dict[str, dict[str, str]],
) -> list[dict[str, object]]:
    environments = C_ENVIRONMENTS if nucleus == "13C" else H_ENVIRONMENTS
    observations: list[dict[str, object]] = []
    for label, atom_ids, _ in environments:
        shift_keys = [(nucleus, atom_id) for atom_id in atom_ids]
        sigma_values = [shifts["sigma"][key] for key in shift_keys]
        delta_values = [shifts["delta"][key] for key in shift_keys]
        sigma = statistics.mean(sigma_values)
        delta_calc = statistics.mean(delta_values)
        peak_id = peak_by_environment[label]
        peak = experimental_by_peak[peak_id]
        delta_exp = float(peak["shift_ppm"])
        audit.check(
            all(math.isfinite(value) for value in sigma_values + delta_values),
            f"{table_name}: finite grouped shifts {label}",
        )
        observations.append(
            {
                "environment": label,
                "peak_id": peak_id,
                "sigma": sigma,
                "delta_calc": delta_calc,
                "delta_exp": delta_exp,
            }
        )
    return observations


def linear_fit(
    x_values: list[float],
    y_values: list[float],
) -> tuple[float, float, float]:
    if len(x_values) != len(y_values) or len(x_values) < 2:
        raise ValueError("linear fit requires paired observations")
    x_mean = statistics.mean(x_values)
    y_mean = statistics.mean(y_values)
    sxx = sum((value - x_mean) ** 2 for value in x_values)
    syy = sum((value - y_mean) ** 2 for value in y_values)
    sxy = sum(
        (x_value - x_mean) * (y_value - y_mean)
        for x_value, y_value in zip(x_values, y_values)
    )
    if sxx <= 0 or syy <= 0:
        raise ValueError("degenerate linear fit")
    slope = sxy / sxx
    intercept = y_mean - slope * x_mean
    r_squared = (sxy * sxy) / (sxx * syy)
    return intercept, slope, r_squared


def calculate_metrics(
    observations: list[dict[str, object]],
) -> tuple[dict[str, object], dict[str, object]]:
    sigma_values = [float(row["sigma"]) for row in observations]
    experimental = [float(row["delta_exp"]) for row in observations]
    calculated = [float(row["delta_calc"]) for row in observations]
    intercept, slope, r_squared = linear_fit(experimental, sigma_values)
    corrected = [(sigma - intercept) / slope for sigma in sigma_values]
    raw_residuals = [
        calc - exp for calc, exp in zip(calculated, experimental)
    ]
    corrected_residuals = [
        calc - exp for calc, exp in zip(corrected, experimental)
    ]
    maximum_index = max(
        range(len(raw_residuals)),
        key=lambda index: abs(raw_residuals[index]),
    )
    loo_residuals: list[float] = []
    for held_out in range(len(observations)):
        training = [index for index in range(len(observations)) if index != held_out]
        train_intercept, train_slope, _ = linear_fit(
            [experimental[index] for index in training],
            [sigma_values[index] for index in training],
        )
        predicted = (sigma_values[held_out] - train_intercept) / train_slope
        loo_residuals.append(predicted - experimental[held_out])
    metrics = {
        "n": len(observations),
        "mae_before_ppm": statistics.mean(abs(value) for value in raw_residuals),
        "max_abs_dev_ppm": abs(raw_residuals[maximum_index]),
        "max_abs_entity": observations[maximum_index]["environment"],
        "mae_after_ppm": statistics.mean(
            abs(value) for value in corrected_residuals
        ),
        "max_abs_dev_after_ppm": max(abs(value) for value in corrected_residuals),
        "loo_mae_after_ppm": statistics.mean(abs(value) for value in loo_residuals),
    }
    fit = {
        "n": len(observations),
        "a_ppm": intercept,
        "b": slope,
        "r2": r_squared,
    }
    return metrics, fit


def assignment_text(path: Path) -> str:
    document = Document(path)
    parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)


def pptx_text(presentation: Presentation) -> tuple[str, list[str]]:
    slide_texts: list[str] = []
    for slide in presentation.slides:
        parts: list[str] = []
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False) and shape.text.strip():
                parts.append(shape.text)
            if getattr(shape, "has_table", False):
                for row in shape.table.rows:
                    parts.extend(cell.text for cell in row.cells)
        slide_texts.append("\n".join(parts))
    return "\n".join(slide_texts), slide_texts


def shape_text(shape) -> str:
    if getattr(shape, "has_text_frame", False):
        return shape.text.strip()
    if getattr(shape, "has_table", False):
        return " ".join(
            cell.text.strip()
            for row in shape.table.rows
            for cell in row.cells
        ).strip()
    return ""


def validate_docx_structure(audit: Audit, path: Path, label: str) -> Document:
    document = Document(path)
    section = document.sections[0]
    available_width = section.page_width - section.left_margin - section.right_margin
    audit.check(len(document.inline_shapes) == 3, f"{label}: three embedded figures")
    for index, shape in enumerate(document.inline_shapes, 1):
        audit.check(
            shape.width <= available_width + 100,
            f"{label}: inline image {index} exceeds text width",
        )
    for table_index, table in enumerate(document.tables, 1):
        audit.check(len(table.rows) >= 2, f"{label}: table {table_index} has content")
        for row_index, row in enumerate(table.rows, 1):
            total_width = sum(
                cell.width for cell in row.cells if cell.width is not None
            )
            audit.check(
                total_width <= available_width + 1000,
                f"{label}: table {table_index} row {row_index} exceeds text width",
            )
    return document


def validate_pdf_layout(
    audit: Audit,
    path: Path,
    label: str,
    *,
    min_pages: int,
    max_pages: int,
) -> tuple[int, str]:
    reader = PdfReader(str(path))
    page_count = len(reader.pages)
    audit.check(
        min_pages <= page_count <= max_pages,
        f"{label}: page count {page_count} outside {min_pages}-{max_pages}",
    )
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    audit.check(len(text) > 1000, f"{label}: substantial text extraction")
    audit.check("\ufffd" not in text, f"{label}: replacement character in extracted text")
    audit.check(
        not any(ord(char) < 32 and char not in "\n\r\t" for char in text),
        f"{label}: control character in extracted text",
    )
    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, 1):
            words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
            audit.check(bool(words), f"{label}: page {page_number} contains text")
            out_of_bounds = []
            for word in words:
                if (
                    word["x0"] < -0.2
                    or word["x1"] > page.width + 0.2
                    or word["top"] < -0.2
                    or word["bottom"] > page.height + 0.2
                ):
                    out_of_bounds.append(word["text"])
            audit.check(
                not out_of_bounds,
                f"{label}: page {page_number} has text outside page",
            )
            latin_words = [
                word
                for word in words
                if word["text"].isascii()
                and len(word["text"]) >= 3
                and any(char.isalpha() for char in word["text"])
            ]
            overlaps: list[tuple[str, str]] = []
            for index, left in enumerate(latin_words):
                for right in latin_words[index + 1 :]:
                    overlap_x = min(left["x1"], right["x1"]) - max(
                        left["x0"], right["x0"]
                    )
                    overlap_y = min(left["bottom"], right["bottom"]) - max(
                        left["top"], right["top"]
                    )
                    if overlap_x > 1.2 and overlap_y > 1.2:
                        overlaps.append((left["text"], right["text"]))
            audit.check(
                not overlaps,
                f"{label}: page {page_number} overlaps Latin words {overlaps[:3]}",
            )
    return page_count, text


def main() -> None:
    audit = Audit()

    job_specs = {
        "svp": {
            "folder": STAGE1_PRODUCTION / "camphor_nmr_b3lyp_def2svp_v1",
            "tms_folder": STAGE1_PRODUCTION / "tms_nmr_b3lyp_def2svp_v1",
            "keywords": "B3LYP def2-SVP NMR",
            "basis": "def2-SVP",
            "components": ("B88", "LYP"),
            "gas": True,
        },
        "tzvp": {
            "folder": STAGE1_PRODUCTION / "camphor_nmr_b3lyp_def2tzvp_v1",
            "tms_folder": STAGE1_PRODUCTION / "tms_nmr_b3lyp_def2tzvp_v1",
            "keywords": "B3LYP def2-TZVP NMR",
            "basis": "def2-TZVP",
            "components": ("B88", "LYP"),
            "gas": True,
        },
        "pcsseg2": {
            "folder": STAGE1_PRODUCTION / "camphor_nmr_b3lyp_pcsseg2_v1",
            "tms_folder": STAGE1_PRODUCTION / "tms_nmr_b3lyp_pcsseg2_v1",
            "keywords": "B3LYP pcSseg-2 NMR",
            "basis": "pcSseg-2",
            "components": ("B88", "LYP"),
            "gas": True,
        },
        "pbe0": {
            "folder": STAGE2_PRODUCTION / "CUI_S2B_pbe0_camphor_nmr_v1",
            "tms_folder": STAGE2_PRODUCTION / "CUI_S2B_pbe0_tms_nmr_v1",
            "keywords": "PBE0 def2-TZVP NMR",
            "basis": "def2-TZVP",
            "components": ("PBE", "PBE"),
            "gas": True,
        },
        "tpssh": {
            "folder": STAGE2_PRODUCTION / "CUI_S2B_tpssh_camphor_nmr_v1",
            "tms_folder": STAGE2_PRODUCTION / "CUI_S2B_tpssh_tms_nmr_v1",
            "keywords": "TPSSh def2-TZVP NMR",
            "basis": "def2-TZVP",
            "components": ("TPSS", "TPSS"),
            "gas": True,
        },
        "cpcm": {
            "folder": STAGE2_PRODUCTION / "CUI_S2B_b3lyp_cpcm_chloroform_camphor_nmr_v1",
            "tms_folder": STAGE2_PRODUCTION / "CUI_S2B_b3lyp_cpcm_chloroform_tms_nmr_v1",
            "keywords": "B3LYP def2-TZVP CPCM(chloroform) NMR",
            "basis": "def2-TZVP",
            "components": ("B88", "LYP"),
            "gas": False,
        },
    }

    reconstructed: dict[
        str,
        dict[str, dict[tuple[str, int], float]],
    ] = {}
    for label, spec in job_specs.items():
        camphor = read_orca_job(
            audit,
            spec["folder"],
            keywords=spec["keywords"],
            basis=spec["basis"],
            components=spec["components"],
            gas=spec["gas"],
            shieldings_expected=27,
            reference_geometry=ROOT / "01_structure" / "camphor_opt.xyz",
        )
        tms = read_orca_job(
            audit,
            spec["tms_folder"],
            keywords=spec["keywords"],
            basis=spec["basis"],
            components=spec["components"],
            gas=spec["gas"],
            shieldings_expected=17,
            reference_geometry=ROOT / "02_calcs" / "tms_b3lyp" / "tms_opt.xyz",
        )
        camphor_rows = camphor["rows"]
        tms_rows = tms["rows"]
        element_by_id = {atom_id: element for atom_id, element, _, _ in camphor_rows}
        audit.check(
            [atom_id for atom_id, element, _, _ in camphor_rows if element == "C"]
            == list(range(1, 11)),
            f"{label}: camphor 13C atom-number domain",
        )
        audit.check(
            [atom_id for atom_id, element, _, _ in camphor_rows if element == "H"]
            == list(range(12, 28)),
            f"{label}: camphor 1H atom-number domain",
        )
        audit.check(
            sum(element == "C" for _, element, _, _ in tms_rows) == 4
            and sum(element == "H" for _, element, _, _ in tms_rows) == 12,
            f"{label}: TMS 4 C / 12 H domain",
        )
        audit.check(
            element_by_id == {
                **{atom_id: "C" for atom_id in range(1, 11)},
                11: "O",
                **{atom_id: "H" for atom_id in range(12, 28)},
            },
            f"{label}: camphor elements by atom ID",
        )
        reconstructed[label] = calculation_result(camphor_rows, tms_rows)

    protected_manifest = ANALYSIS / "stage3_protected_hashes.csv"
    protected_rows = read_csv(protected_manifest)
    audit.check(len(protected_rows) == 259, "protected hash manifest has 259 stable entries")
    for row in protected_rows:
        path = protected_path(row["relative_path"])
        audit.check(path.exists(), f"protected file exists: {row['relative_path']}")
        if path.exists():
            audit.check(
                sha256(path) == row["sha256"].upper(),
                f"protected hash unchanged: {row['relative_path']}",
            )
    task_plan = ROOT / "00_admin" / "Camphor_NMR_Task_Plan_CN_RU.docx"
    audit.check(
        sha256(task_plan)
        == "DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696",
        "task plan SHA-256 is unchanged",
    )

    main_rows = read_csv(ANALYSIS / "nmr_b3lyp_tzvp.csv")
    require_table_shape(
        audit,
        "nmr_b3lyp_tzvp.csv",
        main_rows,
        26,
        ["atom", "element", "sigma_ppm", "delta_ppm", "notes"],
    )
    main_seen = {
        ("13C" if row["element"] == "C" else "1H", int(row["atom"]))
        for row in main_rows
    }
    main_expected = {
        *((("13C", atom_id) for atom_id in range(1, 11))),
        *((("1H", atom_id) for atom_id in range(12, 28))),
    }
    audit.check(main_seen == main_expected, "main CSV complete 10 C / 16 H domain")
    for row in main_rows:
        key = ("13C" if row["element"] == "C" else "1H", int(row["atom"]))
        audit.near(
            float(row["sigma_ppm"]),
            reconstructed["tzvp"]["sigma"][key],
            6.5e-5,
            f"main sigma {key}",
        )
        audit.near(
            float(row["delta_ppm"]),
            reconstructed["tzvp"]["delta"][key],
            6.5e-5,
            f"main delta {key}",
        )
        audit.check(
            "TMS " in row["notes"],
            f"main row records matched TMS reference {key}",
        )

    basis_rows = read_csv(ANALYSIS / "basis_convergence.csv")
    validate_group_table(
        audit,
        "basis_convergence.csv",
        basis_rows,
        "basis",
        ["def2-SVP", "def2-TZVP", "pcSseg-2"],
        {
            "def2-SVP": reconstructed["svp"],
            "def2-TZVP": reconstructed["tzvp"],
            "pcSseg-2": reconstructed["pcsseg2"],
        },
    )
    functional_rows = read_csv(ANALYSIS / "functional.csv")
    validate_group_table(
        audit,
        "functional.csv",
        functional_rows,
        "functional",
        ["B3LYP", "PBE0", "TPSSh"],
        {
            "B3LYP": reconstructed["tzvp"],
            "PBE0": reconstructed["pbe0"],
            "TPSSh": reconstructed["tpssh"],
        },
    )
    solvent_rows = read_csv(ANALYSIS / "solvent.csv")
    validate_group_table(
        audit,
        "solvent.csv",
        solvent_rows,
        "model",
        ["gas", "CPCM"],
        {"gas": reconstructed["tzvp"], "CPCM": reconstructed["cpcm"]},
    )

    table_sets = {
        "main:B3LYP/def2-TZVP:gas": {
            "sigma": {
                ("13C" if row["element"] == "C" else "1H", int(row["atom"])): float(
                    row["sigma_ppm"]
                )
                for row in main_rows
            },
            "delta": {
                ("13C" if row["element"] == "C" else "1H", int(row["atom"])): float(
                    row["delta_ppm"]
                )
                for row in main_rows
            },
        },
        "basis:B3LYP/def2-SVP:gas": table_shift_set(
            basis_rows, "basis", "def2-SVP"
        ),
        "basis:B3LYP/def2-TZVP:gas": table_shift_set(
            basis_rows, "basis", "def2-TZVP"
        ),
        "basis:B3LYP/pcSseg-2:gas": table_shift_set(
            basis_rows, "basis", "pcSseg-2"
        ),
        "functional:B3LYP/def2-TZVP:gas": table_shift_set(
            functional_rows, "functional", "B3LYP"
        ),
        "functional:PBE0/def2-TZVP:gas": table_shift_set(
            functional_rows, "functional", "PBE0"
        ),
        "functional:TPSSh/def2-TZVP:gas": table_shift_set(
            functional_rows, "functional", "TPSSh"
        ),
        "solvent:B3LYP/def2-TZVP:gas": table_shift_set(
            solvent_rows, "model", "gas"
        ),
        "solvent:B3LYP/def2-TZVP:CPCM(chloroform)": table_shift_set(
            solvent_rows, "model", "CPCM"
        ),
    }
    duplicate_datasets = [
        "main:B3LYP/def2-TZVP:gas",
        "basis:B3LYP/def2-TZVP:gas",
        "functional:B3LYP/def2-TZVP:gas",
        "solvent:B3LYP/def2-TZVP:gas",
    ]
    for dataset in duplicate_datasets[1:]:
        for kind in ("sigma", "delta"):
            for key in main_expected:
                audit.near(
                    table_sets[dataset][kind][key],
                    table_sets[duplicate_datasets[0]][kind][key],
                    1.0e-8,
                    f"matched B3LYP/TZVP value duplicated across tables {dataset} {kind} {key}",
                )

    exp_1h = read_csv(EXPERIMENT / "exp_1H.csv")
    exp_13c = read_csv(EXPERIMENT / "exp_13C.csv")
    require_table_shape(
        audit,
        "exp_1H.csv",
        exp_1h,
        10,
        ["peak_id", "shift_ppm", "multiplicity", "integration", "source_id"],
    )
    require_table_shape(
        audit,
        "exp_13C.csv",
        exp_13c,
        10,
        ["peak_id", "shift_ppm", "source_id", "notes"],
    )
    exp_1h_by_peak = {row["peak_id"]: row for row in exp_1h}
    exp_13c_by_peak = {row["peak_id"]: row for row in exp_13c}
    audit.check(len(exp_1h_by_peak) == 10, "exp_1H.csv peak IDs are unique")
    audit.check(len(exp_13c_by_peak) == 10, "exp_13C.csv peak IDs are unique")
    audit.check(
        set(exp_1h_by_peak)
        == {
            "SDBS-1H-A",
            "SDBS-1H-B",
            "SDBS-1H-C",
            "SDBS-1H-D",
            "SDBS-1H-E",
            "SDBS-1H-F",
            "SDBS-1H-G",
            "SDBS-1H-J",
            "SDBS-1H-K",
            "SDBS-1H-L",
        },
        "exp_1H.csv complete SDBS A-G/J-L peak domain",
    )
    audit.check(
        set(exp_13c_by_peak) == {f"BMRB-C{i}" for i in range(1, 11)},
        "exp_13C.csv complete BMRB-C1-C10 peak domain",
    )
    audit.check(
        all(row["source_id"] == "SDBS-4329-1H" for row in exp_1h),
        "all 1H experimental peaks cite SDBS-4329-1H",
    )
    audit.check(
        all(row["source_id"] == "BMRB:bmse001230" for row in exp_13c),
        "all 13C experimental peaks cite BMRB:bmse001230",
    )
    for left_index, left in enumerate(exp_1h):
        for right in exp_1h[left_index + 1 :]:
            if abs(float(left["shift_ppm"]) - float(right["shift_ppm"])) < 1.0e-9:
                audit.check(
                    {left["peak_id"], right["peak_id"]}
                    == {"SDBS-1H-F", "SDBS-1H-G"},
                    "1H coincident experimental shifts occur only for F/G",
                )
    carbon_shifts = [float(row["shift_ppm"]) for row in exp_13c]
    audit.check(
        len(set(carbon_shifts)) == len(carbon_shifts),
        "all BMRB 13C experimental shifts are distinct",
    )

    hydrogen_assignment = read_csv(ANALYSIS / "assignment_1H.csv")
    require_table_shape(
        audit,
        "assignment_1H.csv",
        hydrogen_assignment,
        10,
        [
            "peak_id",
            "atom_assignment",
            "atom_group",
            "atom_ids",
            "parent_carbon",
            "group_size",
            "sigma_calc_ppm",
            "delta_calc_ppm",
            "delta_exp_ppm",
            "deviation_ppm",
            "multiplicity",
            "integration",
            "confidence",
            "experimental_status",
            "source_id",
            "notes",
        ],
    )
    atom_mapping = {
        int(row["atom_id"]): row for row in read_csv(ROOT / "01_structure" / "atom_mapping.csv")
    }
    main_shift_set = table_sets[MAIN_1H_DATASET]
    peaks_1h: dict[str, str] = {}
    covered_h_atoms: list[int] = []
    confidence_1h = {
        "tentative_rank_match",
        "ambiguous_overlap",
        "ambiguous_pair",
    }
    for row in hydrogen_assignment:
        peak_id = row["peak_id"]
        label = row["atom_assignment"]
        audit.check(peak_id in exp_1h_by_peak, f"1H assignment peak sourced: {peak_id}")
        audit.check(label not in peaks_1h, f"1H environment unique: {label}")
        peaks_1h[label] = peak_id
        audit.check(row["atom_assignment"] == row["atom_group"], f"1H group label {label}")
        atom_ids = [int(token[1:]) for token in row["atom_ids"].split(",")]
        covered_h_atoms.extend(atom_ids)
        audit.check(
            len(atom_ids) == int(row["group_size"]),
            f"1H group size matches atom_ids: {label}",
        )
        shift_keys = [("1H", atom_id) for atom_id in atom_ids]
        audit.near(
            float(row["sigma_calc_ppm"]),
            statistics.mean(main_shift_set["sigma"][key] for key in shift_keys),
            1.0e-6,
            f"1H grouped sigma {label}",
        )
        audit.near(
            float(row["delta_calc_ppm"]),
            statistics.mean(main_shift_set["delta"][key] for key in shift_keys),
            1.0e-6,
            f"1H grouped delta {label}",
        )
        peak = exp_1h_by_peak[peak_id]
        experiment = float(peak["shift_ppm"])
        audit.near(
            float(row["delta_exp_ppm"]),
            experiment,
            1.0e-9,
            f"1H experimental shift {label}",
        )
        audit.near(
            float(row["deviation_ppm"]),
            float(row["delta_calc_ppm"]) - experiment,
            1.0e-6,
            f"1H deviation {label}",
        )
        audit.check(
            row["multiplicity"] == "not_reported"
            and row["integration"] == "not_reported",
            f"1H unavailable SDBS fields explicitly marked not_reported: {label}",
        )
        audit.check(
            row["source_id"] == peak["source_id"],
            f"1H assignment source matches peak: {label}",
        )
        audit.check(row["confidence"] in confidence_1h, f"1H confidence enum {label}")
        audit.check(
            all(atom_mapping[atom_id]["element"] == "H" for atom_id in atom_ids),
            f"1H atom elements valid: {label}",
        )
        parents = {atom_mapping[atom_id]["parent_carbon"] for atom_id in atom_ids}
        audit.check(
            parents == {row["parent_carbon"]},
            f"1H parent carbon matches atom map: {label}",
        )
        if peak_id in {"SDBS-1H-F", "SDBS-1H-G"}:
            expected_confidence = "ambiguous_overlap"
        elif label in {"H19+H20+H21", "H22+H23+H24"}:
            expected_confidence = "ambiguous_pair"
        else:
            expected_confidence = "tentative_rank_match"
        audit.check(
            row["confidence"] == expected_confidence,
            f"1H confidence status correct: {label}",
        )
        audit.check(
            "not_atom_mapped_in_SDBS" in row["experimental_status"],
            f"1H SDBS lacks atom map: {label}",
        )
        audit.check(
            any(
                caveat in row["notes"].lower()
                for caveat in ("not", "unresolved", "tentative")
            ),
            f"1H caveat recorded: {label}",
        )
    audit.check(
        sorted(covered_h_atoms) == list(range(12, 28)),
        "1H assignment covers H12-H27 exactly once",
    )
    audit.check(set(peaks_1h) == {label for label, _, _ in H_ENVIRONMENTS}, "1H environment domain")
    audit.check(set(peaks_1h.values()) == set(exp_1h_by_peak), "1H each SDBS peak used once")
    audit.near(
        float(exp_1h_by_peak["SDBS-1H-F"]["shift_ppm"]),
        float(exp_1h_by_peak["SDBS-1H-G"]["shift_ppm"]),
        0.0005,
        "1H F/G reported positions coincide",
    )
    calculated_1h_order = sorted(
        hydrogen_assignment,
        key=lambda row: float(row["delta_calc_ppm"]),
        reverse=True,
    )
    experimental_1h_order = sorted(
        exp_1h,
        key=lambda row: float(row["shift_ppm"]),
        reverse=True,
    )
    audit.check(
        [row["peak_id"] for row in calculated_1h_order]
        == [row["peak_id"] for row in experimental_1h_order],
        "1H rank baseline pairs descending calculated and experimental orders",
    )

    carbon_assignment = read_csv(ANALYSIS / "assignment_13C_stage3.csv")
    require_table_shape(
        audit,
        "assignment_13C_stage3.csv",
        carbon_assignment,
        10,
        [
            "peak_id",
            "atom_assignment",
            "atom_group",
            "atom_ids",
            "sigma_calc_ppm",
            "delta_calc_ppm",
            "delta_exp_ppm",
            "deviation_ppm",
            "experimental_status",
            "calculation_confirmation",
            "confidence",
            "source_id",
            "notes",
        ],
    )
    peaks_13c: dict[str, str] = {}
    carbon_atoms: list[int] = []
    for row in carbon_assignment:
        label = row["atom_assignment"]
        peak_id = row["peak_id"]
        atom_id = int(row["atom_ids"][1:])
        carbon_atoms.append(atom_id)
        peaks_13c[label] = peak_id
        audit.check(label == f"C{atom_id}", f"13C label/atom consistent: {label}")
        audit.check(peak_id in exp_13c_by_peak, f"13C assignment peak sourced: {label}")
        shift_key = ("13C", atom_id)
        audit.near(
            float(row["sigma_calc_ppm"]),
            main_shift_set["sigma"][shift_key],
            1.0e-6,
            f"13C sigma {label}",
        )
        audit.near(
            float(row["delta_calc_ppm"]),
            main_shift_set["delta"][shift_key],
            1.0e-6,
            f"13C delta {label}",
        )
        peak = exp_13c_by_peak[peak_id]
        experiment = float(peak["shift_ppm"])
        audit.near(
            float(row["delta_exp_ppm"]),
            experiment,
            1.0e-9,
            f"13C experimental shift {label}",
        )
        audit.near(
            float(row["deviation_ppm"]),
            float(row["delta_calc_ppm"]) - experiment,
            1.0e-6,
            f"13C deviation {label}",
        )
        audit.check(
            row["source_id"] == peak["source_id"],
            f"13C assignment source matches peak: {label}",
        )
        if atom_id in {8, 9}:
            alternative = 19.7778 if atom_id == 8 else 19.1403
            expected_deviation = float(row["delta_calc_ppm"]) - alternative
            audit.check(
                row["experimental_status"]
                == "experimental_ambiguous_pair_BMRB_code_4"
                and row["calculation_confirmation"]
                == "tentative_calculation_order_only"
                and row["confidence"] == "ambiguous_pair",
                f"13C C8/C9 remains tentative code 4 pair: {label}",
            )
            audit.check(
                f"{expected_deviation:+.4f}" in row["notes"],
                f"13C swapped-pair deviation recorded: {label}",
            )
        else:
            audit.check(
                row["experimental_status"] == "experimentally_unique_BMRB_code_1",
                f"13C BMRB uniqueness status code 1: {label}",
            )
            audit.check(
                row["confidence"]
                in {
                    "experimentally_unique_calc_agrees",
                    "experimentally_unique_calc_not_confirming",
                },
                f"13C confidence enum {label}",
            )
    audit.check(
        sorted(carbon_atoms) == list(range(1, 11)),
        "13C assignment covers C1-C10 exactly once",
    )
    audit.check(
        set(peaks_13c) == {f"C{i}" for i in range(1, 11)},
        "13C atom assignment domain",
    )
    audit.check(
        set(peaks_13c.values()) == set(exp_13c_by_peak),
        "13C each BMRB peak used once",
    )
    calc_rank = {
        int(row["atom_ids"][1:]): index
        for index, row in enumerate(
            sorted(
                carbon_assignment,
                key=lambda item: float(item["delta_calc_ppm"]),
                reverse=True,
            ),
            1,
        )
    }
    exp_rank = {
        int(row["atom_ids"][1:]): index
        for index, row in enumerate(
            sorted(
                carbon_assignment,
                key=lambda item: float(item["delta_exp_ppm"]),
                reverse=True,
            ),
            1,
        )
    }
    for row in carbon_assignment:
        atom_id = int(row["atom_ids"][1:])
        if atom_id in {8, 9}:
            continue
        agrees = calc_rank[atom_id] == exp_rank[atom_id]
        audit.check(
            agrees == (atom_id in {2, 5, 6, 10}),
            f"13C calculation rank confirmation classification: C{atom_id}",
        )
        audit.check(
            row["calculation_confirmation"]
            == (
                "calculation_order_agrees"
                if agrees
                else "calculation_order_does_not_confirm"
            ),
            f"13C confirmation enum matches ranks: C{atom_id}",
        )
        audit.check(
            row["confidence"]
            == (
                "experimentally_unique_calc_agrees"
                if agrees
                else "experimentally_unique_calc_not_confirming"
            ),
            f"13C combined confidence matches ranks: C{atom_id}",
        )

    original_carbon = read_csv(ANALYSIS / "assignment_13C.csv")
    audit.check(len(original_carbon) == 10, "preserved Stage 2 assignment has ten rows")
    original_by_atom = {
        int(row["atom_assignment"][1:]): row for row in original_carbon
    }
    for row in carbon_assignment:
        atom_id = int(row["atom_ids"][1:])
        original = original_by_atom[atom_id]
        audit.near(
            float(row["delta_calc_ppm"]),
            float(original["delta_calc_ppm"]),
            1.0e-9,
            f"Stage 3 preserves Stage 2 calculated C{atom_id}",
        )
        audit.near(
            float(row["delta_exp_ppm"]),
            float(original["delta_exp_ppm"]),
            1.0e-9,
            f"Stage 3 preserves Stage 2 experimental C{atom_id}",
        )
        audit.near(
            float(row["deviation_ppm"]),
            float(original["deviation_ppm"]),
            1.0e-9,
            f"Stage 3 preserves Stage 2 deviation C{atom_id}",
        )

    mae_rows = read_csv(ANALYSIS / "mae.csv")
    fit_rows = read_csv(ANALYSIS / "linear_fit.csv")
    require_table_shape(
        audit,
        "mae.csv",
        mae_rows,
        18,
        [
            "nucleus",
            "comparison",
            "dataset",
            "model",
            "n",
            "unit",
            "mae_before_ppm",
            "max_abs_dev_ppm",
            "max_abs_entity",
            "mae_after_ppm",
            "max_abs_dev_after_ppm",
            "loo_mae_after_ppm",
            "correction",
            "notes",
        ],
    )
    require_table_shape(
        audit,
        "linear_fit.csv",
        fit_rows,
        18,
        [
            "nucleus",
            "comparison",
            "dataset",
            "model",
            "n",
            "a_ppm",
            "b",
            "r2",
            "units",
            "mae_before_ppm",
            "mae_after_ppm",
            "loo_mae_after_ppm",
            "notes",
        ],
    )
    mae_by_key = {(row["nucleus"], row["dataset"]): row for row in mae_rows}
    fit_by_key = {(row["nucleus"], row["dataset"]): row for row in fit_rows}
    expected_metric_keys = {
        (nucleus, dataset)
        for nucleus in ("1H", "13C")
        for dataset in table_sets
    }
    audit.check(
        set(mae_by_key) == expected_metric_keys and len(mae_rows) == 18,
        "mae.csv complete nine-dataset x two-nucleus domain",
    )
    audit.check(
        set(fit_by_key) == expected_metric_keys and len(fit_rows) == 18,
        "linear_fit.csv complete nine-dataset x two-nucleus domain",
    )
    recomputed_metrics: dict[tuple[str, str], tuple[dict[str, object], dict[str, object]]] = {}
    for nucleus, dataset in sorted(expected_metric_keys):
        peaks = peaks_1h if nucleus == "1H" else peaks_13c
        experiments = exp_1h_by_peak if nucleus == "1H" else exp_13c_by_peak
        observations = grouped_observations(
            audit,
            f"{nucleus} {dataset}",
            table_sets[dataset],
            nucleus,
            peaks,
            experiments,
        )
        metrics, fit = calculate_metrics(observations)
        recomputed_metrics[(nucleus, dataset)] = (metrics, fit)
        mae = mae_by_key.get((nucleus, dataset))
        fit_row = fit_by_key.get((nucleus, dataset))
        if mae is None or fit_row is None:
            continue
        audit.check(mae["n"] == "10" and int(mae["n"]) == metrics["n"], f"MAE n {nucleus} {dataset}")
        audit.check(mae["unit"] == "ppm", f"MAE unit ppm {nucleus} {dataset}")
        audit.check(
            mae["correction"] == "sample_in_linear_calibration",
            f"MAE correction label {nucleus} {dataset}",
        )
        audit.check(
            "sample" in mae["notes"].lower() or "n=10" in mae["notes"],
            f"MAE notes state counting/calibration basis {nucleus} {dataset}",
        )
        audit.near(
            float(mae["mae_before_ppm"]),
            float(metrics["mae_before_ppm"]),
            2.0e-6,
            f"MAE before {nucleus} {dataset}",
        )
        audit.near(
            float(mae["max_abs_dev_ppm"]),
            float(metrics["max_abs_dev_ppm"]),
            2.0e-6,
            f"MAE maximum before {nucleus} {dataset}",
        )
        audit.check(
            mae["max_abs_entity"] == metrics["max_abs_entity"],
            f"MAE maximum entity {nucleus} {dataset}",
        )
        audit.near(
            float(mae["mae_after_ppm"]),
            float(metrics["mae_after_ppm"]),
            2.0e-6,
            f"MAE after linear correction {nucleus} {dataset}",
        )
        audit.near(
            float(mae["max_abs_dev_after_ppm"]),
            float(metrics["max_abs_dev_after_ppm"]),
            2.0e-6,
            f"MAE corrected maximum {nucleus} {dataset}",
        )
        audit.near(
            float(mae["loo_mae_after_ppm"]),
            float(metrics["loo_mae_after_ppm"]),
            2.0e-6,
            f"LOO MAE {nucleus} {dataset}",
        )
        audit.check(fit_row["n"] == "10", f"fit n {nucleus} {dataset}")
        audit.check(
            fit_row["units"] == "a in ppm; b dimensionless",
            f"fit units {nucleus} {dataset}",
        )
        audit.check(
            "sample-in" in fit_row["notes"].lower()
            and "not an independent" in fit_row["notes"].lower(),
            f"fit table states sample-in limitation {nucleus} {dataset}",
        )
        audit.near(
            float(fit_row["a_ppm"]),
            float(fit["a_ppm"]),
            2.0e-7,
            f"fit intercept {nucleus} {dataset}",
        )
        audit.near(
            float(fit_row["b"]),
            float(fit["b"]),
            2.0e-7,
            f"fit slope {nucleus} {dataset}",
        )
        audit.near(
            float(fit_row["r2"]),
            float(fit["r2"]),
            2.0e-7,
            f"fit R2 {nucleus} {dataset}",
        )
        audit.near(
            float(fit_row["mae_before_ppm"]),
            float(mae["mae_before_ppm"]),
            1.0e-9,
            f"fit and MAE before agree {nucleus} {dataset}",
        )
        audit.near(
            float(fit_row["mae_after_ppm"]),
            float(mae["mae_after_ppm"]),
            1.0e-9,
            f"fit and MAE after agree {nucleus} {dataset}",
        )
        audit.near(
            float(fit_row["loo_mae_after_ppm"]),
            float(mae["loo_mae_after_ppm"]),
            1.0e-9,
            f"fit and LOO MAE agree {nucleus} {dataset}",
        )
        audit.check(
            metrics["n"] == 10 and float(fit["b"]) < 0,
            f"fit/correction uses n=10 and negative sigma-slope {nucleus} {dataset}",
        )

    sensitivity_rows = read_csv(ANALYSIS / "final_shift_sensitivity.csv")
    require_table_shape(
        audit,
        "final_shift_sensitivity.csv",
        sensitivity_rows,
        10,
        [
            "comparison",
            "contrast",
            "nucleus",
            "n",
            "unit",
            "mean_abs_change_ppm",
            "max_abs_change_ppm",
            "max_change_entity",
            "notes",
        ],
    )
    contrasts = [
        (
            "basis",
            "def2-SVP -> def2-TZVP",
            "basis:B3LYP/def2-SVP:gas",
            "basis:B3LYP/def2-TZVP:gas",
        ),
        (
            "basis",
            "def2-TZVP -> pcSseg-2",
            "basis:B3LYP/def2-TZVP:gas",
            "basis:B3LYP/pcSseg-2:gas",
        ),
        (
            "functional",
            "B3LYP -> PBE0",
            "functional:B3LYP/def2-TZVP:gas",
            "functional:PBE0/def2-TZVP:gas",
        ),
        (
            "functional",
            "B3LYP -> TPSSh",
            "functional:B3LYP/def2-TZVP:gas",
            "functional:TPSSh/def2-TZVP:gas",
        ),
        (
            "solvent",
            "gas -> CPCM(chloroform)",
            "solvent:B3LYP/def2-TZVP:gas",
            "solvent:B3LYP/def2-TZVP:CPCM(chloroform)",
        ),
    ]
    sensitivity_by_key = {
        (row["nucleus"], row["contrast"]): row for row in sensitivity_rows
    }
    audit.check(
        len(sensitivity_by_key) == 10,
        "sensitivity rows unique by nucleus and contrast",
    )
    for comparison, contrast, reference_dataset, compared_dataset in contrasts:
        for nucleus in ("13C", "1H"):
            row = sensitivity_by_key.get((nucleus, contrast))
            if row is None:
                audit.check(False, f"sensitivity row present: {nucleus} {contrast}")
                continue
            atom_ids = range(1, 11) if nucleus == "13C" else range(12, 28)
            prefix = "C" if nucleus == "13C" else "H"
            changes = [
                (
                    f"{prefix}{atom_id}",
                    table_sets[compared_dataset]["delta"][(nucleus, atom_id)]
                    - table_sets[reference_dataset]["delta"][(nucleus, atom_id)],
                )
                for atom_id in atom_ids
            ]
            max_entity, signed_max = max(changes, key=lambda item: abs(item[1]))
            expected_n = 10 if nucleus == "13C" else 16
            audit.check(row["comparison"] == comparison, f"sensitivity comparison {nucleus} {contrast}")
            audit.check(row["n"] == str(expected_n), f"sensitivity n {nucleus} {contrast}")
            audit.check(row["unit"] == "ppm", f"sensitivity unit {nucleus} {contrast}")
            audit.near(
                float(row["mean_abs_change_ppm"]),
                statistics.mean(abs(value) for _, value in changes),
                2.0e-6,
                f"sensitivity mean {nucleus} {contrast}",
            )
            audit.near(
                float(row["max_abs_change_ppm"]),
                abs(signed_max),
                2.0e-6,
                f"sensitivity maximum {nucleus} {contrast}",
            )
            audit.check(
                row["max_change_entity"] == max_entity,
                f"sensitivity maximum entity {nucleus} {contrast}",
            )

    section_2c = (REPORT / "section_2C.md").read_text(encoding="utf-8")
    for row in carbon_assignment:
        atom_id = int(row["atom_ids"][1:])
        expected_fragment = (
            f"| C{atom_id} | {float(row['sigma_calc_ppm']):.4f} | "
            f"{float(row['delta_calc_ppm']):.4f} | "
            f"{float(row['delta_exp_ppm']):.4f} | "
            f"{float(row['deviation_ppm']):+.4f} |"
        )
        audit.check(
            expected_fragment in section_2c,
            f"section_2C carbon table matches final Stage 3 source: C{atom_id}",
        )
    audit.check("181.575750 ppm" in section_2c, "section_2C records matched TMS 13C mean")
    audit.check("31.595000 ppm" in section_2c, "section_2C records matched TMS 1H mean")
    audit.check("no fitted slope" in section_2c, "section_2C remains pre-calibration evidence")

    for figure in (
        "final_plot_1H.png",
        "final_plot_13C.png",
        "final_comparison_mae.png",
        "final_shift_sensitivity.png",
    ):
        figure_path = ANALYSIS / figure
        audit.check(figure_path.exists(), f"figure exists: {figure}")
        if figure_path.exists():
            with Image.open(figure_path) as image:
                audit.check(image.format == "PNG", f"figure valid PNG: {figure}")
                audit.check(
                    image.width >= 1200 and image.height >= 1000 or (
                        image.width >= 1200 and figure.startswith("final_plot_")
                    ),
                    f"figure resolution sufficient: {figure}",
                )
                image.verify()
    for script in (
        ANALYSIS / "scripts" / "build_stage3_analysis.py",
        ANALYSIS / "scripts" / "plot_stage3.py",
        ANALYSIS / "scripts" / "verify_stage3.py",
        REPORT / "scripts" / "build_final_report.py",
        REPORT / "scripts" / "export_word_pdf.ps1",
        DEFENSE / "scripts" / "build_slides.mjs",
        DEFENSE / "scripts" / "export_slides_pdf.ps1",
    ):
        audit.check(script.exists() and script.stat().st_size > 100, f"generation script exists: {script.name}")

    main_1h_metrics = recomputed_metrics[("1H", MAIN_1H_DATASET)][0]
    main_13c_metrics = recomputed_metrics[("13C", MAIN_13C_DATASET)][0]
    main_1h_fit = recomputed_metrics[("1H", MAIN_1H_DATASET)][1]
    main_13c_fit = recomputed_metrics[("13C", MAIN_13C_DATASET)][1]
    basis_pc = {
        (row["nucleus"], row["contrast"]): row
        for row in sensitivity_rows
        if row["contrast"] == "def2-TZVP -> pcSseg-2"
    }
    solvent_cpcm = {
        (row["nucleus"], row["contrast"]): row
        for row in sensitivity_rows
        if row["contrast"] == "gas -> CPCM(chloroform)"
    }
    zh_tokens = [
        f"{float(main_1h_metrics['mae_before_ppm']):.4f}",
        f"{float(main_13c_metrics['mae_before_ppm']):.4f}",
        f"{float(main_1h_metrics['max_abs_dev_ppm']):.4f}",
        f"{float(main_13c_metrics['max_abs_dev_ppm']):.4f}",
        f"{float(main_1h_metrics['mae_after_ppm']):.4f}",
        f"{float(main_13c_metrics['mae_after_ppm']):.4f}",
        f"{float(main_1h_metrics['loo_mae_after_ppm']):.4f}",
        f"{float(main_13c_metrics['loo_mae_after_ppm']):.4f}",
        f"{float(main_13c_metrics['max_abs_dev_after_ppm']):.4f}",
        f"{float(main_1h_fit['a_ppm']):.5f}",
        f"{abs(float(main_1h_fit['b'])):.5f}",
        f"{float(main_13c_fit['a_ppm']):.5f}",
        f"{abs(float(main_13c_fit['b'])):.5f}",
        f"{float(main_1h_fit['r2']):.5f}",
        f"{float(main_13c_fit['r2']):.5f}",
        f"{float(basis_pc[('1H', 'def2-TZVP -> pcSseg-2')]['mean_abs_change_ppm']):.4f}",
        f"{float(basis_pc[('13C', 'def2-TZVP -> pcSseg-2')]['mean_abs_change_ppm']):.4f}",
        f"{float(basis_pc[('13C', 'def2-TZVP -> pcSseg-2')]['max_abs_change_ppm']):.4f}",
        f"{float(solvent_cpcm[('1H', 'gas -> CPCM(chloroform)')]['mean_abs_change_ppm']):.4f}",
        f"{float(solvent_cpcm[('13C', 'gas -> CPCM(chloroform)')]['mean_abs_change_ppm']):.4f}",
        f"{float(solvent_cpcm[('13C', 'gas -> CPCM(chloroform)')]['max_abs_change_ppm']):.4f}",
    ]
    ru_tokens = [token.replace(".", ",") for token in zh_tokens]
    zh_docx_path = REPORT / "final_draft_zh.docx"
    ru_docx_path = REPORT / "final_draft_ru.docx"
    validate_docx_structure(audit, zh_docx_path, "Chinese final DOCX")
    validate_docx_structure(audit, ru_docx_path, "Russian final DOCX")
    zh_docx_text = assignment_text(zh_docx_path)
    ru_docx_text = assignment_text(ru_docx_path)
    zh_pdf_pages, zh_pdf_text = validate_pdf_layout(
        audit,
        REPORT / "final_draft_zh.pdf",
        "Chinese final PDF",
        min_pages=6,
        max_pages=10,
    )
    ru_pdf_pages, ru_pdf_text = validate_pdf_layout(
        audit,
        REPORT / "final_draft_ru.pdf",
        "Russian final PDF",
        min_pages=6,
        max_pages=10,
    )
    audit.check(zh_docx_text.count("参考文献") == 1, "Chinese report has one references section")
    audit.check(ru_docx_text.count("Список литературы") == 1, "Russian report has one references section")
    for token in zh_tokens:
        audit.check(token in zh_docx_text, f"Chinese DOCX key number {token}")
        audit.check(token in zh_pdf_text, f"Chinese PDF key number {token}")
    for token in ru_tokens:
        audit.check(token in ru_docx_text, f"Russian DOCX key number {token}")
        audit.check(token in ru_pdf_text, f"Russian PDF key number {token}")
    for phrase in ("C8/C9", "BMRB", "SDBS", "GIAO", "CPCM"):
        audit.check(phrase in zh_docx_text and phrase in zh_pdf_text, f"Chinese report evidence term {phrase}")
        audit.check(phrase in ru_docx_text and phrase in ru_pdf_text, f"Russian report evidence term {phrase}")
    for ambiguity_zh in ("暂定", "歧义", "未确认"):
        audit.check(ambiguity_zh in zh_docx_text, f"Chinese report ambiguity wording {ambiguity_zh}")
    for ambiguity_ru in ("предварител", "неоднознач", "не подтвержд"):
        audit.check(ambiguity_ru in ru_docx_text.lower(), f"Russian report ambiguity wording {ambiguity_ru}")
    audit.check(
        "stage3_protected_hashes.csv" in zh_pdf_text
        and "stage3_protected_hashes.csv" in ru_pdf_text,
        "both report PDFs reach the final archive index",
    )
    audit.check(zh_pdf_pages >= 6 and ru_pdf_pages >= 6, "both report bodies have at least six pages")

    slides_path = DEFENSE / "slides.pptx"
    presentation = Presentation(slides_path)
    slide_count = len(presentation.slides)
    audit.check(6 <= slide_count <= 8, f"slides.pptx has 6-8 slides: {slide_count}")
    slide_text, slide_texts = pptx_text(presentation)
    notes_texts = [slide.notes_slide.notes_text_frame.text for slide in presentation.slides]
    combined_slide_text = slide_text + "\n" + "\n".join(notes_texts)
    native_tables = sum(
        1
        for slide in presentation.slides
        for shape in slide.shapes
        if getattr(shape, "has_table", False)
    )
    audit.check(native_tables == 2, "presentation uses two native tables")
    slide_width = presentation.slide_width
    slide_height = presentation.slide_height
    for slide_number, (slide, note) in enumerate(
        zip(presentation.slides, notes_texts),
        1,
    ):
        audit.check("Время:" in note, f"slide {slide_number} notes give timing")
        audit.check("Тезис:" in note, f"slide {slide_number} notes give talking point")
        audit.check("中文备注" in note, f"slide {slide_number} notes include Chinese review")
        audit.check("\ufffd" not in note, f"slide {slide_number} notes encoding")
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
        audit.check(
            not overlaps,
            f"slide {slide_number} text shapes do not overlap: {overlaps}",
        )
        audit.check(
            "\ufffd" not in slide_texts[slide_number - 1],
            f"slide {slide_number} slide text encoding",
        )
    times = []
    for note in notes_texts:
        match = re.search(r"Время:\s*(\d+):(\d+)", note)
        if match:
            times.append(int(match.group(1)) * 60 + int(match.group(2)))
    audit.check(len(times) == slide_count, "every slide note has parseable planned time")
    audit.check(
        420 <= sum(times) <= 480,
        f"planned presentation time is 7-8 minutes: {sum(times)} seconds",
    )
    for token in ru_tokens:
        audit.check(
            token in combined_slide_text,
            f"presentation key number matches CSV: {token}",
        )
    for reference_term in (
        "C8/C9",
        "F/G",
        "C10",
        "BMRB",
        "SDBS",
        "GIAO",
        "CPCM",
        "LOO",
    ):
        audit.check(reference_term in combined_slide_text, f"presentation includes {reference_term}")
    for mainline_phrase in (
        "Умеет ли DFT",
        "Одна фиксированная цепочка расчета",
        "Настройки меняют сдвиг",
        "MAE мала",
        "C1 — главный выброс",
        "Калибровка снижает MAE",
        "Что можно утверждать",
    ):
        audit.check(mainline_phrase in slide_text, f"presentation mainline: {mainline_phrase}")
    slide_pdf_pages, slide_pdf_text = validate_pdf_layout(
        audit,
        DEFENSE / "slides_preview.pdf",
        "presentation PDF preview",
        min_pages=6,
        max_pages=8,
    )
    audit.check(slide_pdf_pages == slide_count, "slide PDF and PPTX page counts agree")
    for token in [token for token in ru_tokens if token in slide_text]:
        audit.check(token in slide_pdf_text, f"presentation PDF key number {token}")
    audit.check(
        DEFENSE / "assets" / "camphor_numbered_structure.png"
        and (DEFENSE / "assets" / "camphor_numbered_structure.png").exists(),
        "presentation cropped numbering asset exists",
    )

    print(f"Checks: {audit.checks}")
    print(f"Failures: {len(audit.failures)}")
    for failure in audit.failures[:50]:
        print(f"FAIL: {failure}")
    if audit.failures:
        raise SystemExit(1)
    print("STAGE 3 AUDIT PASS")


if __name__ == "__main__":
    main()

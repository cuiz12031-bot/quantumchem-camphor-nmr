"""Validate Stage 2 ORCA jobs and build the local Stage 2 analysis tables."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STAGE2_PRODUCTION = Path(
    r"C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage2\production"
)

PRODUCTION_SPECS = [
    {
        "folder": "pbe0",
        "functional": "PBE0",
        "gas": True,
        "keywords": "PBE0 def2-TZVP NMR",
        "exchange": "PBE",
        "correlation": "PBE",
        "camphor": "CUI_S2B_pbe0_camphor_nmr_v1",
        "tms": "CUI_S2B_pbe0_tms_nmr_v1",
    },
    {
        "folder": "tpssh",
        "functional": "TPSSh",
        "gas": True,
        "keywords": "TPSSh def2-TZVP NMR",
        "exchange": "TPSS",
        "correlation": "TPSS",
        "camphor": "CUI_S2B_tpssh_camphor_nmr_v1",
        "tms": "CUI_S2B_tpssh_tms_nmr_v1",
    },
    {
        "folder": "cpcm",
        "functional": "B3LYP",
        "gas": False,
        "solvent": "chloroform",
        "keywords": "B3LYP def2-TZVP CPCM(chloroform) NMR",
        "exchange": "B88",
        "correlation": "LYP",
        "camphor": "CUI_S2B_b3lyp_cpcm_chloroform_camphor_nmr_v1",
        "tms": "CUI_S2B_b3lyp_cpcm_chloroform_tms_nmr_v1",
    },
]

STAGE1_B3LYP = {
    "folder": "tms_b3lyp",
    "functional": "B3LYP",
    "gas": True,
    "keywords": "B3LYP def2-TZVP NMR",
    "exchange": "B88",
    "correlation": "LYP",
    "camphor": "camphor_nmr_b3lyp_def2tzvp_v1",
    "tms": "tms_nmr_b3lyp_def2tzvp_v1",
}

SMOKE_SPECS = [
    {
        "job": "water_pbe0_def2tzvp_cpcm_chloroform_nmr_v1",
        "functional": "PBE0",
        "gas": False,
        "solvent": "chloroform",
        "keywords": "PBE0 def2-TZVP CPCM(chloroform) NMR",
        "exchange": "PBE",
        "correlation": "PBE",
    },
    {
        "job": "water_tpssh_def2tzvp_cpcm_chloroform_nmr_v1",
        "functional": "TPSSh",
        "gas": False,
        "solvent": "chloroform",
        "keywords": "TPSSh def2-TZVP CPCM(chloroform) NMR",
        "exchange": "TPSS",
        "correlation": "TPSS",
    },
]

EXPECTED_CAMPHOR = {
    "atom_count": 27,
    "elements": {"C": 10, "H": 16, "O": 1},
    "shieldings": 27,
}
EXPECTED_TMS = {
    "atom_count": 17,
    "elements": {"C": 4, "H": 12, "Si": 1},
    "shieldings": 17,
}
EXPECTED_WATER = {
    "atom_count": 3,
    "elements": {"H": 2, "O": 1},
    "shieldings": 3,
}

FUNCTIONAL_ROWS_PATH = ROOT / "04_analysis" / "functional.csv"
SOLVENT_ROWS_PATH = ROOT / "04_analysis" / "solvent.csv"
EVIDENCE_PATH = ROOT / "02_calcs" / "stage2_evidence.csv"
SMOKE_EVIDENCE_PATH = (
    ROOT / "02_calcs" / "test" / "stage2_smoke" / "task_evidence.csv"
)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--external-root",
        type=Path,
        default=DEFAULT_STAGE2_PRODUCTION,
        help="Directory containing the six Stage 2 production job directories.",
    )
    parser.add_argument(
        "--stage1-external-root",
        type=Path,
        default=None,
        help="Stage 1 production root; defaults to the sibling stage1 directory.",
    )
    parser.add_argument(
        "--smoke-root",
        type=Path,
        default=None,
        help="Stage 2 smoke root; defaults to the sibling smoke directory.",
    )
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def read_xyz(path: Path) -> tuple[list[str], list[tuple[float, float, float]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    atom_count = int(lines[0].strip())
    rows = lines[2 : 2 + atom_count]
    if len(rows) != atom_count:
        raise RuntimeError(f"Incomplete XYZ file: {path}")
    symbols = []
    coordinates = []
    for row in rows:
        fields = row.split()
        symbols.append(fields[0])
        coordinates.append(tuple(float(value) for value in fields[1:4]))
    return symbols, coordinates


def assert_same_fixed_geometry(job_geometry: Path, reference_geometry: Path) -> None:
    job_symbols, job_coordinates = read_xyz(job_geometry)
    ref_symbols, ref_coordinates = read_xyz(reference_geometry)
    if job_symbols != ref_symbols:
        raise RuntimeError(
            f"Atom order differs from fixed geometry: {job_geometry} vs {reference_geometry}"
        )
    max_difference = max(
        abs(job_value - ref_value)
        for job_xyz, ref_xyz in zip(job_coordinates, ref_coordinates)
        for job_value, ref_value in zip(job_xyz, ref_xyz)
    )
    if max_difference > 1.0e-8:
        raise RuntimeError(
            f"Geometry differs from fixed reference by {max_difference:.3e} A: "
            f"{job_geometry}"
        )


def parse_shieldings(text: str) -> list[dict]:
    start = text.rfind("CHEMICAL SHIELDING SUMMARY")
    if start < 0:
        return []
    shieldings = []
    pattern = re.compile(
        r"^\s*(\d+)\s+([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$"
    )
    for line in text[start:].splitlines():
        match = pattern.match(line)
        if match:
            shieldings.append(
                {
                    "nucleus_index_0based": int(match.group(1)),
                    "atom_id": int(match.group(1)) + 1,
                    "element": match.group(2),
                    "sigma_ppm": float(match.group(3)),
                    "anisotropy_ppm": float(match.group(4)),
                }
            )
        elif shieldings:
            break
    return shieldings


def component_value(text: str, prefix: str) -> str | None:
    for line in text.splitlines():
        if line.strip().startswith(prefix) and "...." in line:
            return line.split("....", 1)[1].strip()
    return None


def parse_job(
    job_directory: Path,
    *,
    expected_keywords: str,
    expected_nprocs: int,
    expected_maxcore: int,
    expected_function: str,
    expected_exchange: str,
    expected_correlation: str,
    expected_gas: bool,
    expected_solvent: str | None,
    molecule: str,
    reference_geometry: Path | None = None,
) -> dict:
    metadata_path = job_directory / "metadata.json"
    if not metadata_path.exists():
        raise RuntimeError(f"Missing metadata: {metadata_path}")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    job_name = metadata["job_name"]
    input_path = job_directory / f"{job_name}.inp"
    output_path = job_directory / f"{job_name}.out"
    error_path = job_directory / f"{job_name}.err"
    geometry_path = job_directory / "geometry.xyz"

    for path in (input_path, output_path, error_path, geometry_path):
        if not path.exists():
            raise RuntimeError(f"Missing job file: {path}")
    if metadata.get("simple_keywords") != expected_keywords:
        raise RuntimeError(f"Unexpected keywords in metadata: {metadata_path}")
    if metadata.get("nprocs") != expected_nprocs:
        raise RuntimeError(f"Unexpected process count: {metadata_path}")
    if metadata.get("maxcore_mb_per_process") != expected_maxcore:
        raise RuntimeError(f"Unexpected maxcore: {metadata_path}")
    if metadata.get("return_code") != 0 or not metadata.get("normal_termination"):
        raise RuntimeError(f"Job did not terminate normally: {metadata_path}")
    if error_path.stat().st_size != 0:
        raise RuntimeError(f"Non-empty stderr: {error_path}")

    input_text = input_path.read_text(encoding="utf-8")
    first_keyword_line = next(
        (line.strip() for line in input_text.splitlines() if line.strip().startswith("!")),
        "",
    )
    if first_keyword_line != f"! {expected_keywords}":
        raise RuntimeError(f"Input keyword line does not match baseline: {input_path}")
    if sha256(input_path) != metadata.get("input_sha256"):
        raise RuntimeError(f"Input hash mismatch: {metadata_path}")
    if sha256(output_path) != metadata.get("output_sha256"):
        raise RuntimeError(f"Output hash mismatch: {metadata_path}")
    if sha256(error_path) != metadata.get("error_sha256"):
        raise RuntimeError(f"Error hash mismatch: {metadata_path}")

    expected = {
        "camphor": EXPECTED_CAMPHOR,
        "tms": EXPECTED_TMS,
        "water": EXPECTED_WATER,
    }[molecule]
    symbols, _ = read_xyz(geometry_path)
    element_counts = {element: symbols.count(element) for element in set(symbols)}
    if len(symbols) != expected["atom_count"] or element_counts != expected["elements"]:
        raise RuntimeError(f"Unexpected input geometry composition: {geometry_path}")
    if molecule == "camphor" and symbols != ["C"] * 10 + ["O"] + ["H"] * 16:
        raise RuntimeError(f"Camphor atom order is not C1-C10,O11,H12-H27: {geometry_path}")
    if reference_geometry is not None:
        assert_same_fixed_geometry(geometry_path, reference_geometry)

    output_text = output_path.read_text(encoding="utf-8", errors="replace")
    if "ORCA TERMINATED NORMALLY" not in output_text:
        raise RuntimeError(f"Missing normal-termination marker: {output_path}")
    version_lines = re.findall(
        r"^.*Program Version.*$", output_text, flags=re.MULTILINE
    )
    if len(version_lines) != 1 or version_lines[0].strip() != (
        "Program Version 6.1.1  -  RELEASE   -"
    ):
        raise RuntimeError(f"Unexpected ORCA version: {output_path}")
    basis_matches = re.findall(
        r"Your calculation utilizes the basis: ([^\r\n]+)", output_text
    )
    if basis_matches != ["def2-TZVP"]:
        raise RuntimeError(f"Actual basis is not def2-TZVP: {output_path}")
    if component_value(output_text, "Exchange Functional") != expected_exchange:
        raise RuntimeError(f"Unexpected exchange functional: {output_path}")
    if component_value(output_text, "Correlation Functional") != expected_correlation:
        raise RuntimeError(f"Unexpected correlation functional: {output_path}")
    if not re.search(
        r"Choice of magnetic origin\s+\.+\s+GIAO", output_text, flags=re.IGNORECASE
    ):
        raise RuntimeError(f"Actual GIAO marker missing: {output_path}")

    cpcm_present = "CPCM SOLVATION MODEL" in output_text
    if expected_gas:
        if cpcm_present:
            raise RuntimeError(f"Gas-phase job unexpectedly used CPCM: {output_path}")
        actual_solvent = "none"
    else:
        if not cpcm_present or "Epsilon function type" not in output_text:
            raise RuntimeError(f"CPCM marker missing: {output_path}")
        match = re.search(r"^\s*Solvent:\s+\.+\s+([A-Z0-9()_-]+)\s*$", output_text, re.MULTILINE)
        actual_solvent = match.group(1).lower() if match else None
        if actual_solvent != expected_solvent:
            raise RuntimeError(
                f"Unexpected actual solvent {actual_solvent!r}: {output_path}"
            )

    scf_cycles = [
        int(value)
        for value in re.findall(
            r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", output_text
        )
    ]
    if not scf_cycles:
        raise RuntimeError(f"No converged SCF cycle count: {output_path}")
    shieldings = parse_shieldings(output_text)
    if len(shieldings) != expected["shieldings"]:
        raise RuntimeError(
            f"Parsed {len(shieldings)} shieldings, expected "
            f"{expected['shieldings']}: {output_path}"
        )
    metadata_keys = [
        (
            row["atom_id"],
            row["element"],
            float(row["sigma_ppm"]),
            float(row["anisotropy_ppm"]),
        )
        for row in metadata.get("shieldings", [])
    ]
    output_keys = [
        (
            row["atom_id"],
            row["element"],
            float(row["sigma_ppm"]),
            float(row["anisotropy_ppm"]),
        )
        for row in shieldings
    ]
    if metadata_keys != output_keys:
        raise RuntimeError(f"Metadata shieldings differ from full output: {metadata_path}")

    warning_lines = []
    ri_notice = (
        "Warning: RI is on but no J-basis has been assigned. "
        "Assigning Def2/J (nothing to worry about!)"
    )
    meta_gga_note = (
        "NOTE: Magnetic properties with GIAOs requested for meta-GGA functional"
    )
    if ri_notice in output_text:
        warning_lines.append(
            "ORCA automatic Def2/J auxiliary-basis notice (standard)"
        )
    if meta_gga_note in output_text:
        if "=> Setting %eprnmr tau = Dobson" not in output_text:
            raise RuntimeError(f"Unexpected meta-GGA GIAO note: {output_path}")
        warning_lines.append(
            "ORCA normal meta-GGA GIAO note sets %eprnmr tau = Dobson"
        )
    unexpected_warnings = sorted(
        {
            line.strip()
            for line in output_text.splitlines()
            if line.startswith("WARNING:")
        }
    )
    if unexpected_warnings:
        raise RuntimeError(
            f"Unexpected substantive ORCA warning: {unexpected_warnings}: "
            f"{output_path}"
        )
    return {
        "job_name": job_name,
        "job_directory": job_directory,
        "metadata": metadata,
        "shieldings": shieldings,
        "keywords": expected_keywords,
        "functional": expected_function,
        "basis": "def2-TZVP",
        "gas": expected_gas,
        "solvent": actual_solvent,
        "nprocs": expected_nprocs,
        "maxcore": expected_maxcore,
        "atom_count": len(symbols),
        "scf_cycles": scf_cycles[-1],
        "energy_hartree": float(metadata["final_single_point_energy_hartree"]),
        "wall_time_seconds": float(metadata["wall_time_seconds"]),
        "orca_run_time": metadata["total_run_time"],
        "input_sha256": sha256(input_path),
        "output_sha256": sha256(output_path),
        "stderr_bytes": error_path.stat().st_size,
        "version": version_lines[0].strip(),
        "warnings": warning_lines,
    }


def tms_means(tms_job: dict) -> dict[str, dict]:
    result = {}
    for element, nucleus, expected_count in (("C", "13C", 4), ("H", "1H", 12)):
        values = [
            row["sigma_ppm"]
            for row in tms_job["shieldings"]
            if row["element"] == element
        ]
        if len(values) != expected_count:
            raise RuntimeError(
                f"Expected {expected_count} TMS {element} shieldings, got {len(values)}"
            )
        result[nucleus] = {
            "count": len(values),
            "mean": statistics.mean(values),
            "min": min(values),
            "max": max(values),
            "stdev": statistics.stdev(values),
        }
    return result


def camphor_rows(camphor_job: dict, tms_job: dict) -> list[dict]:
    references = tms_means(tms_job)
    rows = {row["atom_id"]: row for row in camphor_job["shieldings"]}
    carbon_ids = sorted(
        atom_id for atom_id, row in rows.items() if row["element"] == "C"
    )
    hydrogen_ids = sorted(
        atom_id for atom_id, row in rows.items() if row["element"] == "H"
    )
    if carbon_ids != list(range(1, 11)):
        raise RuntimeError(f"Unexpected camphor carbon IDs: {carbon_ids}")
    if hydrogen_ids != list(range(12, 28)):
        raise RuntimeError(f"Unexpected camphor hydrogen IDs: {hydrogen_ids}")
    output = []
    for atom_id in carbon_ids + hydrogen_ids:
        shield = rows[atom_id]
        nucleus = "13C" if shield["element"] == "C" else "1H"
        output.append(
            {
                "atom": atom_id,
                "element": shield["element"],
                "nucleus": nucleus,
                "sigma_ppm": shield["sigma_ppm"],
                "delta_ppm": references[nucleus]["mean"] - shield["sigma_ppm"],
            }
        )
    return output


def load_calculation(spec: dict, external_root: Path) -> dict:
    camphor_job = parse_job(
        external_root / spec["camphor"],
        expected_keywords=spec["keywords"],
        expected_nprocs=8,
        expected_maxcore=1200,
        expected_function=spec["functional"],
        expected_exchange=spec["exchange"],
        expected_correlation=spec["correlation"],
        expected_gas=spec["gas"],
        expected_solvent=spec.get("solvent"),
        molecule="camphor",
        reference_geometry=ROOT / "01_structure" / "camphor_opt.xyz",
    )
    tms_job = parse_job(
        external_root / spec["tms"],
        expected_keywords=spec["keywords"],
        expected_nprocs=8,
        expected_maxcore=1000,
        expected_function=spec["functional"],
        expected_exchange=spec["exchange"],
        expected_correlation=spec["correlation"],
        expected_gas=spec["gas"],
        expected_solvent=spec.get("solvent"),
        molecule="tms",
        reference_geometry=ROOT / "02_calcs" / "tms_b3lyp" / "tms_opt.xyz",
    )
    return {
        "spec": spec,
        "camphor_job": camphor_job,
        "tms_job": tms_job,
        "tms": tms_means(tms_job),
        "rows": camphor_rows(camphor_job, tms_job),
    }


def source_note(calculation: dict, *, include_model: bool = True) -> str:
    camphor = calculation["camphor_job"]
    tms = calculation["tms_job"]
    references = calculation["tms"]
    parts = [
        f"TMS 13C mean={references['13C']['mean']:.6f} ppm",
        f"TMS 1H mean={references['1H']['mean']:.6f} ppm",
    ]
    if include_model:
        model = "gas" if camphor["gas"] else f"CPCM({camphor['solvent']})"
        parts.append(model)
    parts.extend(
        [
            f"camphor_job={camphor['job_name']}",
            f"tms_job={tms['job_name']}",
            f"E={camphor['energy_hartree']:.12f} Ha",
            f"SCF cycles={camphor['scf_cycles']}",
            f"wall={camphor['wall_time_seconds']:.3f}+{tms['wall_time_seconds']:.3f} s",
        ]
    )
    return "; ".join(parts)


def write_functional_table(calculations: list[dict]) -> None:
    with FUNCTIONAL_ROWS_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["functional", "basis", "nucleus", "atom", "sigma_ppm", "delta_ppm", "notes"]
        )
        for calculation in calculations:
            notes = source_note(calculation)
            for row in calculation["rows"]:
                writer.writerow(
                    [
                        calculation["spec"]["functional"],
                        "def2-TZVP",
                        row["nucleus"],
                        row["atom"],
                        f"{row['sigma_ppm']:.4f}",
                        f"{row['delta_ppm']:.4f}",
                        notes,
                    ]
                )


def write_solvent_table(gas_calculation: dict, cpcm_calculation: dict) -> None:
    with SOLVENT_ROWS_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            ["model", "solvent", "nucleus", "atom", "sigma_ppm", "delta_ppm", "notes"]
        )
        for model, solvent, calculation in (
            ("gas", "none", gas_calculation),
            ("CPCM", "chloroform", cpcm_calculation),
        ):
            notes = source_note(calculation)
            for row in calculation["rows"]:
                writer.writerow(
                    [
                        model,
                        solvent,
                        row["nucleus"],
                        row["atom"],
                        f"{row['sigma_ppm']:.4f}",
                        f"{row['delta_ppm']:.4f}",
                        notes,
                    ]
                )


def write_method_summary(directory: Path, calculation: dict) -> None:
    path = directory / "summary.csv"
    camphor = calculation["camphor_job"]
    tms = calculation["tms_job"]
    model = "gas" if camphor["gas"] else "CPCM"
    solvent = "none" if camphor["gas"] else camphor["solvent"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "functional",
                "basis",
                "model",
                "solvent",
                "nucleus",
                "atom",
                "sigma_ppm",
                "tms_mean_ppm",
                "delta_ppm",
                "energy_hartree",
                "scf_cycles",
                "camphor_wall_s",
                "tms_wall_s",
                "camphor_job",
                "tms_job",
            ]
        )
        for row in calculation["rows"]:
            writer.writerow(
                [
                    calculation["spec"]["functional"],
                    "def2-TZVP",
                    model,
                    solvent,
                    row["nucleus"],
                    row["atom"],
                    f"{row['sigma_ppm']:.4f}",
                    f"{calculation['tms'][row['nucleus']]['mean']:.6f}",
                    f"{row['delta_ppm']:.4f}",
                    f"{camphor['energy_hartree']:.12f}",
                    camphor["scf_cycles"],
                    f"{camphor['wall_time_seconds']:.3f}",
                    f"{tms['wall_time_seconds']:.3f}",
                    camphor["job_name"],
                    tms["job_name"],
                ]
            )


def evidence_row(
    *,
    category: str,
    molecule: str,
    job: dict,
    evidence_path: str,
) -> list:
    solvent = "none" if job["gas"] else job["solvent"]
    model = "gas" if job["gas"] else "CPCM"
    return [
        category,
        job["job_name"],
        molecule,
        job["functional"],
        job["basis"],
        model,
        solvent,
        job["keywords"],
        job["nprocs"],
        job["maxcore"],
        job["atom_count"],
        len(job["shieldings"]),
        "yes",
        0,
        job["stderr_bytes"],
        job["scf_cycles"],
        f"{job['energy_hartree']:.12f}",
        job["orca_run_time"],
        f"{job['wall_time_seconds']:.3f}",
        job["input_sha256"],
        job["output_sha256"],
        job["version"],
        evidence_path,
        " | ".join(job["warnings"]),
    ]


def write_production_evidence(calculations: list[dict]) -> None:
    with EVIDENCE_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "category",
                "job_name",
                "molecule",
                "functional",
                "basis",
                "model",
                "solvent",
                "keywords",
                "nprocs",
                "maxcore_mb_per_process",
                "atom_count",
                "shielding_count",
                "normal_termination",
                "return_code",
                "stderr_bytes",
                "scf_cycles",
                "final_energy_hartree",
                "orca_run_time",
                "wall_time_s",
                "input_sha256",
                "output_sha256",
                "orca_version",
                "repository_evidence_path",
                "warnings",
            ]
        )
        for calculation in calculations:
            folder = calculation["spec"]["folder"]
            for molecule, job in (
                ("camphor", calculation["camphor_job"]),
                ("tms", calculation["tms_job"]),
            ):
                writer.writerow(
                    evidence_row(
                        category="production",
                        molecule=molecule,
                        job=job,
                        evidence_path=(
                            f"02_calcs/{folder}/jobs/{job['job_name']}/"
                        ),
                    )
                )


def write_smoke_evidence(smoke_root: Path) -> None:
    SMOKE_EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for spec in SMOKE_SPECS:
        job = parse_job(
            smoke_root / spec["job"],
            expected_keywords=spec["keywords"],
            expected_nprocs=4,
            expected_maxcore=1000,
            expected_function=spec["functional"],
            expected_exchange=spec["exchange"],
            expected_correlation=spec["correlation"],
            expected_gas=spec["gas"],
            expected_solvent=spec["solvent"],
            molecule="water",
        )
        rows.append(
            evidence_row(
                category="smoke",
                molecule="water",
                job=job,
                evidence_path=(
                    f"02_calcs/test/stage2_smoke/jobs/{job['job_name']}/"
                ),
            )
        )
    with SMOKE_EVIDENCE_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        with EVIDENCE_PATH.open(encoding="utf-8", newline="") as evidence_handle:
            header = next(csv.reader(evidence_handle))
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    arguments = parse_arguments()
    external_root = arguments.external_root.resolve()
    stage1_root = (
        arguments.stage1_external_root.resolve()
        if arguments.stage1_external_root
        else external_root.parent.parent / "stage1" / "production"
    )
    smoke_root = (
        arguments.smoke_root.resolve()
        if arguments.smoke_root
        else external_root.parent / "smoke"
    )

    stage1_b3lyp = load_calculation(STAGE1_B3LYP, stage1_root)
    pbe0 = load_calculation(PRODUCTION_SPECS[0], external_root)
    tpssh = load_calculation(PRODUCTION_SPECS[1], external_root)
    cpcm = load_calculation(PRODUCTION_SPECS[2], external_root)

    write_functional_table([stage1_b3lyp, pbe0, tpssh])
    write_solvent_table(stage1_b3lyp, cpcm)
    write_method_summary(ROOT / "02_calcs" / "pbe0", pbe0)
    write_method_summary(ROOT / "02_calcs" / "tpssh", tpssh)
    write_method_summary(ROOT / "02_calcs" / "cpcm", cpcm)
    write_production_evidence([pbe0, tpssh, cpcm])
    write_smoke_evidence(smoke_root)

    for calculation in (pbe0, tpssh, cpcm):
        camphor = calculation["camphor_job"]
        tms = calculation["tms_job"]
        references = calculation["tms"]
        print(
            f"{camphor['functional']} {'gas' if camphor['gas'] else 'CPCM(chloroform)'}: "
            f"13C TMS={references['13C']['mean']:.6f}, "
            f"1H TMS={references['1H']['mean']:.6f} ppm; "
            f"camphor SCF={camphor['scf_cycles']}, "
            f"wall={camphor['wall_time_seconds']:.3f} s; "
            f"TMS wall={tms['wall_time_seconds']:.3f} s"
        )
    print(f"Wrote: {FUNCTIONAL_ROWS_PATH}")
    print(f"Wrote: {SOLVENT_ROWS_PATH}")
    print(f"Wrote: {EVIDENCE_PATH}")
    print(f"Wrote: {SMOKE_EVIDENCE_PATH}")


if __name__ == "__main__":
    main()

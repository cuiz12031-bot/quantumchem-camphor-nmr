"""Independently verify the Stage 1 structures, ORCA outputs, and derived tables."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import statistics
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import rdDetermineBonds, rdMolDescriptors


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EXTERNAL_ROOT = Path(
    r"C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1"
)
BASIS_ORDER = ("def2-SVP", "def2-TZVP", "pcSseg-2")
EXPECTED_ATOMS = {"13C": list(range(1, 11)), "1H": list(range(12, 28))}

PRODUCTION_JOBS = {
    "camphor_opt_b3lyp_d3_svp_v1": {
        "kind": "opt",
        "keywords": "B3LYP D3 def2-SVP Opt",
        "atoms": 27,
        "molecule": "camphor",
    },
    "camphor_freq_b3lyp_d3_svp_v1": {
        "kind": "freq",
        "keywords": "B3LYP D3 def2-SVP Freq",
        "atoms": 27,
        "molecule": "camphor",
        "modes": 81,
    },
    "tms_opt_b3lyp_d3_svp_v1": {
        "kind": "opt",
        "keywords": "B3LYP D3 def2-SVP Opt",
        "atoms": 17,
        "molecule": "tms",
    },
    "tms_freq_b3lyp_d3_svp_v1": {
        "kind": "freq",
        "keywords": "B3LYP D3 def2-SVP Freq",
        "atoms": 17,
        "molecule": "tms",
        "modes": 51,
    },
    "camphor_nmr_b3lyp_def2svp_v1": {
        "kind": "nmr",
        "keywords": "B3LYP def2-SVP NMR",
        "atoms": 27,
        "molecule": "camphor",
        "basis": "def2-SVP",
    },
    "camphor_nmr_b3lyp_def2tzvp_v1": {
        "kind": "nmr",
        "keywords": "B3LYP def2-TZVP NMR",
        "atoms": 27,
        "molecule": "camphor",
        "basis": "def2-TZVP",
    },
    "camphor_nmr_b3lyp_pcsseg2_v1": {
        "kind": "nmr",
        "keywords": "B3LYP pcSseg-2 NMR",
        "atoms": 27,
        "molecule": "camphor",
        "basis": "pcSseg-2",
    },
    "tms_nmr_b3lyp_def2svp_v1": {
        "kind": "nmr",
        "keywords": "B3LYP def2-SVP NMR",
        "atoms": 17,
        "molecule": "tms",
        "basis": "def2-SVP",
    },
    "tms_nmr_b3lyp_def2tzvp_v1": {
        "kind": "nmr",
        "keywords": "B3LYP def2-TZVP NMR",
        "atoms": 17,
        "molecule": "tms",
        "basis": "def2-TZVP",
    },
    "tms_nmr_b3lyp_pcsseg2_v1": {
        "kind": "nmr",
        "keywords": "B3LYP pcSseg-2 NMR",
        "atoms": 17,
        "molecule": "tms",
        "basis": "pcSseg-2",
    },
}

TEST_JOBS = {
    "water_opt_b3lyp_d3_svp_v3": {
        "kind": "opt",
        "keywords": "B3LYP D3 def2-SVP Opt",
        "atoms": 3,
        "molecule": "water",
    },
    "water_freq_b3lyp_d3_svp_v4": {
        "kind": "freq",
        "keywords": "B3LYP D3 def2-SVP Freq",
        "atoms": 3,
        "molecule": "water",
        "modes": 9,
    },
    "water_nmr_b3lyp_def2svp_v3": {
        "kind": "nmr",
        "keywords": "B3LYP def2-SVP NMR",
        "atoms": 3,
        "molecule": "water",
        "basis": "def2-SVP",
    },
    "water_nmr_b3lyp_def2tzvp_v3": {
        "kind": "nmr",
        "keywords": "B3LYP def2-TZVP NMR",
        "atoms": 3,
        "molecule": "water",
        "basis": "def2-TZVP",
    },
    "water_nmr_b3lyp_pcsseg2_v3": {
        "kind": "nmr",
        "keywords": "B3LYP pcSseg-2 NMR",
        "atoms": 3,
        "molecule": "water",
        "basis": "pcSseg-2",
    },
}


class Audit:
    def __init__(self) -> None:
        self.checks = 0
        self.failures: list[str] = []

    def check(self, condition: bool, message: str, detail: str = "") -> None:
        self.checks += 1
        if not condition:
            suffix = f" [{detail}]" if detail else ""
            self.failures.append(message + suffix)
            print(f"FAIL {message}{suffix}")

    def equal(self, actual, expected, message: str, tolerance: float = 0.0) -> None:
        if isinstance(actual, float) and isinstance(expected, float):
            condition = abs(actual - expected) <= tolerance
            detail = f"actual={actual!r} expected={expected!r}"
        else:
            condition = actual == expected
            detail = f"actual={actual!r} expected={expected!r}"
        self.check(condition, message, detail)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_orca_output(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    version_lines = re.findall(r"^.*Program Version.*$", text, flags=re.MULTILINE)
    energies = re.findall(
        r"^FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)\s*$", text, flags=re.MULTILINE
    )
    total_run_times = re.findall(
        r"^TOTAL RUN TIME:\s+(.+?)\s*$", text, flags=re.MULTILINE
    )
    scf_cycles = re.findall(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", text)

    frequencies = []
    frequency_start = text.find("VIBRATIONAL FREQUENCIES")
    if frequency_start >= 0:
        for line in text[frequency_start:].splitlines():
            match = re.match(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1\s*$", line)
            if match:
                frequencies.append(float(match.group(1)))

    shieldings = []
    shielding_start = text.find("CHEMICAL SHIELDING SUMMARY")
    if shielding_start >= 0:
        for line in text[shielding_start:].splitlines():
            match = re.match(
                r"^\s*(\d+)\s+([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$",
                line,
            )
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

    warning_lines = [
        line.strip()
        for line in text.splitlines()
        if line.startswith("WARNING") or line.startswith("ERROR")
    ]
    basis_lines = re.findall(
        r"Your calculation utilizes the basis:\s+(\S+)", text
    )
    return {
        "version_lines": version_lines,
        "final_energy": float(energies[-1]) if energies else None,
        "total_run_time": total_run_times[-1] if total_run_times else None,
        "normal_termination": "ORCA TERMINATED NORMALLY" in text,
        "scf_cycles": int(scf_cycles[0]) if scf_cycles else None,
        "optimization_converged": "THE OPTIMIZATION HAS CONVERGED" in text,
        "frequencies": frequencies,
        "shieldings": shieldings,
        "basis_lines": basis_lines,
        "giao": "GIAO" in text,
        "warning_lines": warning_lines,
    }


def read_xyz_elements(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    count = int(lines[0].strip())
    elements = [line.split()[0] for line in lines[2 : 2 + count]]
    return elements


def read_xyz_positions(path: Path) -> list[tuple[float, float, float]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    count = int(lines[0].strip())
    positions = []
    for line in lines[2 : 2 + count]:
        fields = line.split()
        positions.append((float(fields[1]), float(fields[2]), float(fields[3])))
    return positions


def max_coordinate_difference(first: Path, second: Path) -> float:
    elements_first = read_xyz_elements(first)
    elements_second = read_xyz_elements(second)
    if elements_first != elements_second:
        raise ValueError(f"Element order differs: {first} vs {second}")
    first_positions = read_xyz_positions(first)
    second_positions = read_xyz_positions(second)
    return max(
        abs(a - b)
        for first_position, second_position in zip(first_positions, second_positions)
        for a, b in zip(first_position, second_position)
    )


def formula_from_xyz(path: Path) -> str:
    module = Chem.MolFromXYZBlock(path.read_text(encoding="utf-8"))
    if module is None:
        raise ValueError(f"RDKit cannot parse {path}")
    rdDetermineBonds.DetermineBonds(module, charge=0)
    return rdMolDescriptors.CalcMolFormula(module)


def assert_stereochemistry(audit: Audit, path: Path) -> None:
    module = Chem.MolFromXYZBlock(path.read_text(encoding="utf-8"))
    audit.check(module is not None, f"RDKit parses {path}")
    if module is None:
        return
    rdDetermineBonds.DetermineBonds(module, charge=0)
    Chem.AssignStereochemistryFrom3D(module)
    Chem.AssignStereochemistry(module, cleanIt=True, force=True)
    centers = Chem.FindMolChiralCenters(
        module, includeUnassigned=True, useLegacyImplementation=False
    )
    audit.equal(centers, [(0, "R"), (3, "R")], f"CIP centers in {path}")


def verify_external_index(
    audit: Audit, external_root: Path, jobs: dict[str, dict]
) -> None:
    index_text = (ROOT / "02_calcs" / "EXTERNAL_DATA.md").read_text(encoding="utf-8")
    index_rows = []
    for line in index_text.splitlines():
        if not line.startswith("| EXT-"):
            continue
        columns = [column.strip() for column in line.strip().strip("|").split("|")]
        index_rows.append(columns)
    for root_name, job_map in (("production", jobs), ("test", TEST_JOBS)):
        for job_name in job_map:
            matches = [row for row in index_rows if job_name in row[1] or job_name in row[3]]
            audit.check(bool(matches), f"EXTERNAL_DATA row exists for {job_name}")
            if not matches:
                continue
            row = matches[0]
            output_path = external_root / root_name / job_name / f"{job_name}.out"
            audit.check(output_path.exists(), f"External output exists for {job_name}")
            if output_path.exists():
                actual_hash = sha256(output_path)
                audit.equal(
                    actual_hash,
                    row[4].strip("`"),
                    f"EXTERNAL_DATA SHA-256 matches {job_name}",
                )


def verify_job(
    audit: Audit, external_root: Path, root_name: str, job_name: str, expected: dict
) -> dict:
    job_dir = external_root / root_name / job_name
    audit.check(job_dir.is_dir(), f"Job directory exists: {job_name}")
    metadata_path = job_dir / "metadata.json"
    output_path = job_dir / f"{job_name}.out"
    error_path = job_dir / f"{job_name}.err"
    input_path = job_dir / f"{job_name}.inp"
    geometry_path = job_dir / "geometry.xyz"
    final_geometry_path = job_dir / "final_geometry.xyz"
    command_path = job_dir / "command.txt"
    selected_path = job_dir / "selected_output.txt"
    required = [
        metadata_path,
        output_path,
        error_path,
        input_path,
        geometry_path,
        command_path,
        selected_path,
    ]
    audit.check(
        all(path.exists() for path in required),
        f"Required evidence exists: {job_name}",
    )
    if not all(path.exists() for path in required):
        return {}

    metadata = read_json(metadata_path)
    parsed = parse_orca_output(output_path)
    audit.equal(parsed["normal_termination"], True, f"Normal termination: {job_name}")
    audit.equal(error_path.stat().st_size, 0, f"Empty stderr: {job_name}")
    audit.equal(metadata["return_code"], 0, f"Return code zero: {job_name}")
    audit.equal(metadata["normal_termination"], True, f"Metadata normal termination: {job_name}")
    audit.equal(
        metadata["output_sha256"], sha256(output_path), f"Output SHA-256: {job_name}"
    )
    audit.equal(
        metadata["input_sha256"], sha256(input_path), f"Input SHA-256: {job_name}"
    )
    audit.equal(
        metadata["error_sha256"], sha256(error_path), f"Error SHA-256: {job_name}"
    )
    audit.equal(
        metadata["version_lines"][-1].strip(),
        parsed["version_lines"][-1].strip(),
        f"ORCA version line: {job_name}",
    )
    audit.check(
        "Program Version 6.1.1" in parsed["version_lines"][-1],
        f"ORCA 6.1.1 version: {job_name}",
    )
    audit.equal(metadata["final_single_point_energy_hartree"], parsed["final_energy"], f"Final energy: {job_name}")
    audit.equal(metadata["total_run_time"], parsed["total_run_time"], f"ORCA run time: {job_name}")
    audit.check(parsed["scf_cycles"] is not None, f"SCF convergence line: {job_name}")
    audit.equal(
        metadata["optimization_converged"],
        parsed["optimization_converged"],
        f"Optimization flag: {job_name}",
    )
    audit.equal(
        metadata["frequencies_cm_minus_1"],
        parsed["frequencies"],
        f"Frequency list: {job_name}",
    )
    audit.equal(
        metadata["shieldings"],
        parsed["shieldings"],
        f"Shielding list: {job_name}",
    )

    input_line = input_path.read_text(encoding="utf-8").splitlines()[0].strip()
    audit.equal(input_line, f"! {expected['keywords']}", f"Input keyword line: {job_name}")
    command_text = command_path.read_text(encoding="utf-8").strip()
    audit.equal(command_text, metadata["command"], f"Command text: {job_name}")
    audit.equal(
        read_xyz_elements(geometry_path),
        read_xyz_elements(final_geometry_path),
        f"Input/final atom order: {job_name}",
    )
    audit.equal(
        len(read_xyz_elements(geometry_path)),
        expected["atoms"],
        f"Input atom count: {job_name}",
    )
    audit.equal(
        len(read_xyz_elements(final_geometry_path)),
        expected["atoms"],
        f"Final atom count: {job_name}",
    )

    if expected["kind"] == "opt":
        audit.check(
            parsed["optimization_converged"], f"Optimization converged: {job_name}"
        )
        audit.equal(
            parsed["warning_lines"],
            ["WARNING: Geometry Optimization"],
            f"Only the standard AutoStart optimization warning: {job_name}",
        )
    if expected["kind"] == "freq":
        audit.equal(
            len(parsed["frequencies"]),
            expected["modes"],
            f"Frequency mode count: {job_name}",
        )
        imaginary = [value for value in parsed["frequencies"] if value < -0.01]
        audit.equal(imaginary, [], f"Zero imaginary frequencies: {job_name}")
        audit.equal(
            metadata["imaginary_frequency_count"], 0, f"Metadata imaginary count: {job_name}"
        )
        audit.equal(parsed["warning_lines"], [], f"No frequency warnings: {job_name}")
    if expected["kind"] == "nmr":
        audit.equal(
            len(parsed["shieldings"]),
            expected["atoms"],
            f"Shielding row count: {job_name}",
        )
        audit.check(
            expected["basis"] in parsed["basis_lines"],
            f"Actual basis keyword: {job_name}",
            str(parsed["basis_lines"]),
        )
        audit.check(parsed["giao"], f"GIAO evidence: {job_name}")
        audit.equal(parsed["warning_lines"], [], f"No NMR warnings: {job_name}")

    audit.check(
        selected_path.stat().st_size > 0, f"Selected output is nonempty: {job_name}"
    )
    selected_text = selected_path.read_text(encoding="utf-8", errors="replace")
    audit.check(
        "ORCA VERSION" in selected_text and "TERMINATION" in selected_text,
        f"Selected output structure: {job_name}",
    )
    return {"metadata": metadata, "parsed": parsed, "job_dir": job_dir}


def verify_structures(audit: Audit, external_root: Path) -> None:
    initial = ROOT / "01_structure" / "camphor.xyz"
    optimized = ROOT / "01_structure" / "camphor_opt.xyz"
    tms_initial = ROOT / "02_calcs" / "tms_b3lyp" / "tms.xyz"
    tms_optimized = ROOT / "02_calcs" / "tms_b3lyp" / "tms_opt.xyz"
    audit.equal(formula_from_xyz(initial), "C10H16O", "Initial camphor formula")
    audit.equal(formula_from_xyz(optimized), "C10H16O", "Optimized camphor formula")
    audit.equal(formula_from_xyz(tms_initial), "C4H12Si", "Initial TMS formula")
    audit.equal(formula_from_xyz(tms_optimized), "C4H12Si", "Optimized TMS formula")
    assert_stereochemistry(audit, initial)
    assert_stereochemistry(audit, optimized)

    mapping = list(csv.DictReader((ROOT / "01_structure" / "atom_mapping.csv").open(encoding="utf-8")))
    audit.equal(
        read_xyz_elements(initial),
        [row["element"] for row in mapping],
        "Initial XYZ matches atom mapping",
    )
    audit.equal(
        read_xyz_elements(optimized),
        [row["element"] for row in mapping],
        "Optimized XYZ matches atom mapping",
    )

    tms_mapping = list(
        csv.DictReader((ROOT / "02_calcs" / "tms_b3lyp" / "tms_atom_mapping.csv").open(encoding="utf-8"))
    )
    audit.equal(
        read_xyz_elements(tms_initial),
        [row["element"] for row in tms_mapping],
        "TMS XYZ matches atom mapping",
    )
    audit.equal(
        read_xyz_elements(tms_optimized),
        [row["element"] for row in tms_mapping],
        "TMS optimized XYZ matches atom mapping",
    )

    production = external_root / "production"
    pairs = [
        (optimized, production / "camphor_opt_b3lyp_d3_svp_v1" / "camphor_opt_b3lyp_d3_svp_v1.xyz", 1e-9),
        (optimized, production / "camphor_opt_b3lyp_d3_svp_v1" / "final_geometry.xyz", 1e-9),
        (optimized, production / "camphor_freq_b3lyp_d3_svp_v1" / "geometry.xyz", 1e-6),
        (tms_optimized, production / "tms_opt_b3lyp_d3_svp_v1" / "tms_opt_b3lyp_d3_svp_v1.xyz", 1e-9),
        (tms_optimized, production / "tms_opt_b3lyp_d3_svp_v1" / "final_geometry.xyz", 1e-9),
        (tms_optimized, production / "tms_freq_b3lyp_d3_svp_v1" / "geometry.xyz", 1e-6),
    ]
    for first, second, tolerance in pairs:
        difference = max_coordinate_difference(first, second)
        audit.check(
            difference <= tolerance,
            f"Geometry match {first.name} vs {second.parent.name}/{second.name}",
            f"max|delta|={difference:.3e}",
        )

    for job_name, molecule in [
        ("camphor_nmr_b3lyp_def2svp_v1", "camphor"),
        ("camphor_nmr_b3lyp_def2tzvp_v1", "camphor"),
        ("camphor_nmr_b3lyp_pcsseg2_v1", "camphor"),
        ("tms_nmr_b3lyp_def2svp_v1", "tms"),
        ("tms_nmr_b3lyp_def2tzvp_v1", "tms"),
        ("tms_nmr_b3lyp_pcsseg2_v1", "tms"),
    ]:
        reference = optimized if molecule == "camphor" else tms_optimized
        for filename in ("geometry.xyz", "final_geometry.xyz"):
            path = production / job_name / filename
            difference = max_coordinate_difference(reference, path)
            tolerance = 1e-6 if filename == "geometry.xyz" else 2e-6
            audit.check(
                difference <= tolerance,
                f"Geometry match {job_name}/{filename}",
                f"max|delta|={difference:.3e}",
            )


def verify_tables(audit: Audit, jobs: dict[str, dict]) -> None:
    tms_rows = {}
    for basis in BASIS_ORDER:
        tms_job = f"tms_nmr_b3lyp_{basis.replace('-', '').lower()}_v1"
        camphor_job = f"camphor_nmr_b3lyp_{basis.replace('-', '').lower()}_v1"
        if basis == "def2-SVP":
            tms_job = "tms_nmr_b3lyp_def2svp_v1"
            camphor_job = "camphor_nmr_b3lyp_def2svp_v1"
        elif basis == "def2-TZVP":
            tms_job = "tms_nmr_b3lyp_def2tzvp_v1"
            camphor_job = "camphor_nmr_b3lyp_def2tzvp_v1"
        else:
            tms_job = "tms_nmr_b3lyp_pcsseg2_v1"
            camphor_job = "camphor_nmr_b3lyp_pcsseg2_v1"
        tms_rows[basis] = {
            "tms": jobs[tms_job]["parsed"]["shieldings"],
            "camphor": jobs[camphor_job]["parsed"]["shieldings"],
            "tms_meta": jobs[tms_job]["metadata"],
            "camphor_meta": jobs[camphor_job]["metadata"],
        }

    tms_summary = {
        (row["basis"], row["nucleus"]): row
        for row in csv.DictReader((ROOT / "02_calcs" / "tms_b3lyp" / "summary.csv").open(encoding="utf-8"))
    }
    for basis in BASIS_ORDER:
        for element, nucleus, expected_count in (("C", "13C", 4), ("H", "1H", 12)):
            values = [
                row["sigma_ppm"]
                for row in tms_rows[basis]["tms"]
                if row["element"] == element
            ]
            audit.equal(len(values), expected_count, f"TMS {basis} {nucleus} count")
            mean = statistics.mean(values)
            stdev = statistics.stdev(values)
            row = tms_summary[(basis, nucleus)]
            audit.equal(float(row["sigma_mean_ppm"]), mean, f"TMS mean {basis} {nucleus}", 1e-6)
            audit.equal(float(row["sigma_stdev_ppm"]), stdev, f"TMS stdev {basis} {nucleus}", 1e-6)
            audit.equal(int(row["n_equivalent_atoms"]), expected_count, f"TMS n {basis} {nucleus}")
            audit.equal(
                float(row["wall_time_s"]),
                float(tms_rows[basis]["tms_meta"]["wall_time_seconds"]),
                f"TMS wall time {basis} {nucleus}",
            )

    nmr_rows = list(
        csv.DictReader((ROOT / "04_analysis" / "nmr_b3lyp_tzvp.csv").open(encoding="utf-8"))
    )
    audit.equal(len(nmr_rows), 26, "Production NMR table row count")
    tms_tzvp_c = statistics.mean(
        row["sigma_ppm"] for row in tms_rows["def2-TZVP"]["tms"] if row["element"] == "C"
    )
    tms_tzvp_h = statistics.mean(
        row["sigma_ppm"] for row in tms_rows["def2-TZVP"]["tms"] if row["element"] == "H"
    )
    camphor_rows = {
        row["atom_id"]: row for row in tms_rows["def2-TZVP"]["camphor"]
    }
    for row in nmr_rows:
        atom_id = int(row["atom"])
        shielding = camphor_rows[atom_id]
        tms_value = tms_tzvp_c if row["element"] == "C" else tms_tzvp_h
        expected_delta = tms_value - shielding["sigma_ppm"]
        audit.equal(row["element"], shielding["element"], f"NMR element atom {atom_id}")
        audit.equal(float(row["sigma_ppm"]), shielding["sigma_ppm"], f"NMR sigma atom {atom_id}")
        audit.equal(float(row["delta_ppm"]), expected_delta, f"NMR delta atom {atom_id}", 5e-5)

    convergence_rows = list(
        csv.DictReader((ROOT / "04_analysis" / "basis_convergence.csv").open(encoding="utf-8"))
    )
    audit.equal(len(convergence_rows), 78, "Convergence table row count")
    observed = {}
    for row in convergence_rows:
        key = (row["basis"], row["nucleus"], int(row["atom"]))
        observed[key] = row
    for basis in BASIS_ORDER:
        for element, nucleus, expected_atoms in (
            ("C", "13C", EXPECTED_ATOMS["13C"]),
            ("H", "1H", EXPECTED_ATOMS["1H"]),
        ):
            tms_values = [
                row["sigma_ppm"]
                for row in tms_rows[basis]["tms"]
                if row["element"] == element
            ]
            tms_mean = statistics.mean(tms_values)
            camphor_by_atom = {
                row["atom_id"]: row for row in tms_rows[basis]["camphor"]
            }
            for atom_id in expected_atoms:
                key = (basis, nucleus, atom_id)
                audit.check(key in observed, f"Convergence row exists {key}")
                if key not in observed:
                    continue
                row = observed[key]
                shielding = camphor_by_atom[atom_id]
                expected_delta = tms_mean - shielding["sigma_ppm"]
                audit.equal(row["nucleus"], nucleus, f"Convergence nucleus {key}")
                audit.equal(float(row["sigma_ppm"]), shielding["sigma_ppm"], f"Convergence sigma {key}")
                audit.equal(float(row["delta_ppm"]), expected_delta, f"Convergence delta {key}", 5e-5)
                total_minutes = (
                    tms_rows[basis]["tms_meta"]["wall_time_seconds"]
                    + tms_rows[basis]["camphor_meta"]["wall_time_seconds"]
                ) / 60.0
                audit.equal(float(row["wall_time_min"]), total_minutes, f"Convergence time {key}", 1e-4)

    for lower, upper in zip(BASIS_ORDER, BASIS_ORDER[1:]):
        for nucleus, atoms in EXPECTED_ATOMS.items():
            differences = [
                abs(
                    float(observed[(upper, nucleus, atom_id)]["delta_ppm"])
                    - float(observed[(lower, nucleus, atom_id)]["delta_ppm"])
                )
                for atom_id in atoms
            ]
            print(
                f"INFO convergence {lower}->{upper} {nucleus}: "
                f"MAE={statistics.mean(differences):.4f} "
                f"max={max(differences):.4f} "
                f"atom={atoms[differences.index(max(differences))]}"
            )


def verify_handover(audit: Audit, jobs: dict[str, dict]) -> None:
    text = (ROOT / "00_admin" / "stage1_handover.md").read_text(encoding="utf-8")
    required = [
        "Stage 1 complete",
        "Stage 2 has not started",
        "-465.332244144257 Ha",
        "-465.332185239146 Ha",
        "Program Version 6.1.1",
        "181.575750",
        "31.595000",
        "0 imaginary",
        "C1-C10, O11, H12-H27",
        "NOT SENT",
        "Switching off AutoStart",
    ]
    for item in required:
        audit.check(item in text, f"Handover contains: {item}")
    audit.check(
        "The ORCA `WARNINGS` block is empty." not in text,
        "Handover does not overstate empty WARNINGS",
    )
    audit.check("- [ ]" not in text, "Handover has no unchecked checklist item")
    audit.equal(
        sha256(ROOT / "00_admin" / "Camphor_NMR_Task_Plan_CN_RU.docx"),
        "DECB11CB40F3A4F0BA717C046E4762CA81964752A0FDEC258FD979C8F9D12696",
        "Word task plan hash unchanged",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external-root", type=Path, default=DEFAULT_EXTERNAL_ROOT)
    arguments = parser.parse_args()
    audit = Audit()
    production_jobs = {}
    test_jobs = {}
    for job_name, expected in PRODUCTION_JOBS.items():
        result = verify_job(
            audit, arguments.external_root, "production", job_name, expected
        )
        if result:
            production_jobs[job_name] = result
    for job_name, expected in TEST_JOBS.items():
        result = verify_job(audit, arguments.external_root, "test", job_name, expected)
        if result:
            test_jobs[job_name] = result
    verify_external_index(audit, arguments.external_root, production_jobs)
    verify_structures(audit, arguments.external_root)
    verify_tables(audit, production_jobs)
    verify_handover(audit, production_jobs)
    print()
    print(f"Checks: {audit.checks}")
    print(f"Failures: {len(audit.failures)}")
    if audit.failures:
        for failure in audit.failures:
            print(f"  {failure}")
        return 1
    print("AUDIT PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

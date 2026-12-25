"""Independent validation of local Stage 2 experimental, ORCA, and analysis data."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STAGE2_ROOT = Path(
    r"C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage2"
)
STAGE1_ROOT = STAGE2_ROOT.parent / "stage1" / "production"

PRODUCTION = {
    "PBE0": {
        "folder": "pbe0",
        "camphor": "CUI_S2B_pbe0_camphor_nmr_v1",
        "tms": "CUI_S2B_pbe0_tms_nmr_v1",
        "keywords": "PBE0 def2-TZVP NMR",
        "components": ("PBE", "PBE"),
        "gas": True,
    },
    "TPSSh": {
        "folder": "tpssh",
        "camphor": "CUI_S2B_tpssh_camphor_nmr_v1",
        "tms": "CUI_S2B_tpssh_tms_nmr_v1",
        "keywords": "TPSSh def2-TZVP NMR",
        "components": ("TPSS", "TPSS"),
        "gas": True,
    },
    "B3LYP-CPCM": {
        "folder": "cpcm",
        "camphor": "CUI_S2B_b3lyp_cpcm_chloroform_camphor_nmr_v1",
        "tms": "CUI_S2B_b3lyp_cpcm_chloroform_tms_nmr_v1",
        "keywords": "B3LYP def2-TZVP CPCM(chloroform) NMR",
        "components": ("B88", "LYP"),
        "gas": False,
    },
}

STAGE1_B3LYP = {
    "camphor": "camphor_nmr_b3lyp_def2tzvp_v1",
    "tms": "tms_nmr_b3lyp_def2tzvp_v1",
    "keywords": "B3LYP def2-TZVP NMR",
    "components": ("B88", "LYP"),
}

SMOKE = {
    "PBE0": {
        "job": "water_pbe0_def2tzvp_cpcm_chloroform_nmr_v1",
        "keywords": "PBE0 def2-TZVP CPCM(chloroform) NMR",
        "components": ("PBE", "PBE"),
    },
    "TPSSh": {
        "job": "water_tpssh_def2tzvp_cpcm_chloroform_nmr_v1",
        "keywords": "TPSSh def2-TZVP CPCM(chloroform) NMR",
        "components": ("TPSS", "TPSS"),
    },
}


class Audit:
    def __init__(self) -> None:
        self.checks = 0
        self.failures: list[str] = []

    def check(self, condition: bool, message: str) -> None:
        self.checks += 1
        if not condition:
            self.failures.append(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read_xyz(path: Path) -> tuple[list[str], list[tuple[float, float, float]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    atom_count = int(lines[0])
    symbols = []
    coordinates = []
    for line in lines[2 : 2 + atom_count]:
        fields = line.split()
        symbols.append(fields[0])
        coordinates.append(tuple(float(value) for value in fields[1:4]))
    return symbols, coordinates


def same_geometry(left: Path, right: Path) -> bool:
    left_symbols, left_coordinates = read_xyz(left)
    right_symbols, right_coordinates = read_xyz(right)
    if left_symbols != right_symbols:
        return False
    max_delta = max(
        abs(a - b)
        for left_xyz, right_xyz in zip(left_coordinates, right_coordinates)
        for a, b in zip(left_xyz, right_xyz)
    )
    return max_delta <= 1.0e-8


def output_field(text: str, prefix: str) -> str | None:
    for line in text.splitlines():
        if line.strip().startswith(prefix) and "...." in line:
            return line.split("....", 1)[1].strip()
    return None


def output_shieldings(text: str) -> list[tuple[int, str, float, float]]:
    start = text.rfind("CHEMICAL SHIELDING SUMMARY")
    if start < 0:
        return []
    rows = []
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


def read_job(
    directory: Path,
    audit: Audit,
    *,
    keywords: str,
    components: tuple[str, str],
    gas: bool,
    shieldings_expected: int,
    reference_geometry: Path | None,
) -> dict:
    metadata_path = directory / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    job = metadata["job_name"]
    input_path = directory / f"{job}.inp"
    output_path = directory / f"{job}.out"
    error_path = directory / f"{job}.err"
    geometry_path = directory / "geometry.xyz"
    output_text = output_path.read_text(encoding="utf-8", errors="replace")
    audit.check(
        "Warning: RI is on but no J-basis has been assigned. "
        "Assigning Def2/J (nothing to worry about!)" in output_text,
        f"{job}: automatic auxiliary-basis notice not recorded in output",
    )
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

    audit.check(metadata.get("return_code") == 0, f"{job}: return code")
    audit.check(metadata.get("normal_termination") is True, f"{job}: metadata termination")
    audit.check("ORCA TERMINATED NORMALLY" in output_text, f"{job}: output termination")
    audit.check(error_path.stat().st_size == 0, f"{job}: stderr is non-empty")
    audit.check(metadata.get("simple_keywords") == keywords, f"{job}: metadata keywords")
    audit.check(input_lines == [f"! {keywords}"], f"{job}: input keywords")
    audit.check(
        re.findall(r"Your calculation utilizes the basis: ([^\r\n]+)", output_text)
        == ["def2-TZVP"],
        f"{job}: actual basis",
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
        f"{job}: GIAO",
    )
    if gas:
        audit.check("CPCM SOLVATION MODEL" not in output_text, f"{job}: unexpected CPCM")
    else:
        audit.check("CPCM SOLVATION MODEL" in output_text, f"{job}: missing CPCM")
        audit.check(
            re.search(r"Solvent:\s+\.+\s+CHLOROFORM\s*$", output_text, re.MULTILINE)
            is not None,
            f"{job}: actual chloroform solvent",
        )
    audit.check(len(parsed) == shieldings_expected, f"{job}: output shielding count")
    audit.check(len(metadata_rows) == shieldings_expected, f"{job}: metadata count")
    audit.check(parsed == metadata_rows, f"{job}: output/metadata shielding mismatch")
    audit.check(len(cycles) >= 1 and cycles[-1] > 0, f"{job}: SCF cycle count")
    audit.check(sha256(input_path) == metadata.get("input_sha256"), f"{job}: input hash")
    audit.check(sha256(output_path) == metadata.get("output_sha256"), f"{job}: output hash")
    audit.check(
        "Program Version 6.1.1  -  RELEASE   -" in output_text,
        f"{job}: ORCA version",
    )
    if reference_geometry is not None:
        audit.check(
            same_geometry(geometry_path, reference_geometry),
            f"{job}: fixed geometry changed",
        )
    return {
        "metadata": metadata,
        "rows": parsed,
        "cycles": cycles[-1],
        "wall": float(metadata["wall_time_seconds"]),
        "energy": float(metadata["final_single_point_energy_hartree"]),
    }


def means(rows: list[tuple[int, str, float, float]]) -> dict[str, dict[str, float | int]]:
    result = {}
    for element, nucleus, count in (("C", "13C", 4), ("H", "1H", 12)):
        values = [sigma for _, kind, sigma, _ in rows if kind == element]
        if len(values) != count:
            raise RuntimeError(f"Expected {count} TMS {element} atoms")
        result[nucleus] = {"mean": statistics.mean(values), "count": count}
    return result


def calculation_deltas(camphor: dict, tms: dict) -> dict[tuple[str, int], float]:
    references = means(tms["rows"])
    rows = {atom_id: (element, sigma) for atom_id, element, sigma, _ in camphor["rows"]}
    output = {}
    for atom_id in range(1, 11):
        output[("13C", atom_id)] = references["13C"]["mean"] - rows[atom_id][1]
    for atom_id in range(12, 28):
        output[("1H", atom_id)] = references["1H"]["mean"] - rows[atom_id][1]
    return output


def validate_grouped_table(
    audit: Audit,
    name: str,
    rows: list[dict[str, str]],
    groups: list[str],
    group_key: str,
    expected_deltas: dict[str, dict[tuple[str, int], float]],
    expected_sigmas: dict[str, dict[tuple[str, int], float]],
) -> None:
    audit.check(len(rows) == len(groups) * 26, f"{name}: row count")
    seen = set()
    for row in rows:
        key = (row[group_key], row["nucleus"], int(row["atom"]))
        seen.add(key)
        sigma = float(row["sigma_ppm"])
        delta = float(row["delta_ppm"])
        audit.check(math.isfinite(sigma) and math.isfinite(delta), f"{name}: finite {key}")
        expected = expected_deltas[row[group_key]][(row["nucleus"], int(row["atom"]))]
        audit.check(abs(delta - expected) < 6.0e-5, f"{name}: delta {key}")
        expected_sigma = expected_sigmas[row[group_key]][
            (row["nucleus"], int(row["atom"]))
        ]
        audit.check(abs(sigma - expected_sigma) < 6.0e-5, f"{name}: sigma {key}")
    expected_keys = {
        (group, nucleus, atom_id)
        for group in groups
        for nucleus, atom_ids in (
            ("13C", range(1, 11)),
            ("1H", range(12, 28)),
        )
        for atom_id in atom_ids
    }
    audit.check(seen == expected_keys, f"{name}: domain")


def main() -> None:
    audit = Audit()

    production_calculations = {}
    production_rows = {}
    for label, spec in PRODUCTION.items():
        camphor = read_job(
            STAGE2_ROOT / "production" / spec["camphor"],
            audit,
            keywords=spec["keywords"],
            components=spec["components"],
            gas=spec["gas"],
            shieldings_expected=27,
            reference_geometry=ROOT / "01_structure" / "camphor_opt.xyz",
        )
        tms = read_job(
            STAGE2_ROOT / "production" / spec["tms"],
            audit,
            keywords=spec["keywords"],
            components=spec["components"],
            gas=spec["gas"],
            shieldings_expected=17,
            reference_geometry=ROOT / "02_calcs" / "tms_b3lyp" / "tms_opt.xyz",
        )
        audit.check(
            sum(element == "C" for _, element, _, _ in tms["rows"]) == 4,
            f"{label}: TMS 13C count",
        )
        audit.check(
            sum(element == "H" for _, element, _, _ in tms["rows"]) == 12,
            f"{label}: TMS 1H count",
        )
        audit.check(
            [atom for atom, element, _, _ in camphor["rows"] if element == "C"]
            == list(range(1, 11)),
            f"{label}: camphor 13C IDs",
        )
        audit.check(
            [atom for atom, element, _, _ in camphor["rows"] if element == "H"]
            == list(range(12, 28)),
            f"{label}: camphor 1H IDs",
        )
        audit.check(camphor["cycles"] == 10, f"{label}: expected observed SCF cycles")
        production_calculations[label] = {
            "camphor": camphor,
            "tms": tms,
            "tms_means": means(tms["rows"]),
            "deltas": calculation_deltas(camphor, tms),
            "sigmas": {
                ("13C" if element == "C" else "1H", atom_id): sigma
                for atom_id, element, sigma, _ in camphor["rows"]
                if element in ("C", "H")
            },
        }
        production_rows[label] = camphor["rows"]

    stage1_camphor = read_job(
        STAGE1_ROOT / STAGE1_B3LYP["camphor"],
        audit,
        keywords=STAGE1_B3LYP["keywords"],
        components=STAGE1_B3LYP["components"],
        gas=True,
        shieldings_expected=27,
        reference_geometry=ROOT / "01_structure" / "camphor_opt.xyz",
    )
    stage1_tms = read_job(
        STAGE1_ROOT / STAGE1_B3LYP["tms"],
        audit,
        keywords=STAGE1_B3LYP["keywords"],
        components=STAGE1_B3LYP["components"],
        gas=True,
        shieldings_expected=17,
        reference_geometry=ROOT / "02_calcs" / "tms_b3lyp" / "tms_opt.xyz",
    )
    stage1_deltas = calculation_deltas(stage1_camphor, stage1_tms)
    stage1_sigmas = {
        ("13C" if element == "C" else "1H", atom_id): sigma
        for atom_id, element, sigma, _ in stage1_camphor["rows"]
        if element in ("C", "H")
    }

    for label, spec in SMOKE.items():
        job = read_job(
            STAGE2_ROOT / "smoke" / spec["job"],
            audit,
            keywords=spec["keywords"],
            components=spec["components"],
            gas=False,
            shieldings_expected=3,
            reference_geometry=None,
        )
        audit.check(job["cycles"] == 8, f"smoke {label}: SCF cycle count")

    functional = read_csv(ROOT / "04_analysis" / "functional.csv")
    functional_deltas = {
        "B3LYP": stage1_deltas,
        "PBE0": production_calculations["PBE0"]["deltas"],
        "TPSSh": production_calculations["TPSSh"]["deltas"],
    }
    validate_grouped_table(
        audit,
        "functional.csv",
        functional,
        ["B3LYP", "PBE0", "TPSSh"],
        "functional",
        functional_deltas,
        {
            "B3LYP": stage1_sigmas,
            "PBE0": production_calculations["PBE0"]["sigmas"],
            "TPSSh": production_calculations["TPSSh"]["sigmas"],
        },
    )

    solvent = read_csv(ROOT / "04_analysis" / "solvent.csv")
    solvent_deltas = {
        "gas": stage1_deltas,
        "CPCM": production_calculations["B3LYP-CPCM"]["deltas"],
    }
    validate_grouped_table(
        audit,
        "solvent.csv",
        solvent,
        ["gas", "CPCM"],
        "model",
        solvent_deltas,
        {
            "gas": stage1_sigmas,
            "CPCM": production_calculations["B3LYP-CPCM"]["sigmas"],
        },
    )

    for label, folder in (
        ("PBE0", "pbe0"),
        ("TPSSh", "tpssh"),
        ("B3LYP-CPCM", "cpcm"),
    ):
        rows = read_csv(ROOT / "02_calcs" / folder / "summary.csv")
        audit.check(len(rows) == 26, f"{folder}/summary.csv: row count")
        audit.check(
            {(row["nucleus"], int(row["atom"])) for row in rows}
            == {
                *((("13C", atom_id) for atom_id in range(1, 11))),
                *((("1H", atom_id) for atom_id in range(12, 28))),
            },
            f"{folder}/summary.csv: domain",
        )
        for row in rows:
            key = (row["nucleus"], int(row["atom"]))
            expected = production_calculations[label]["deltas"][key]
            audit.check(
                abs(float(row["delta_ppm"]) - expected) < 6.0e-5,
                f"{folder}/summary.csv: delta {key}",
            )
            audit.check(abs(float(row["sigma_ppm"])) >= 0, f"{folder}: numeric sigma")

    evidence = read_csv(ROOT / "02_calcs" / "stage2_evidence.csv")
    smoke_evidence = read_csv(
        ROOT / "02_calcs" / "test" / "stage2_smoke" / "task_evidence.csv"
    )
    audit.check(len(evidence) == 6, "stage2_evidence.csv: six production rows")
    audit.check(len(smoke_evidence) == 2, "smoke evidence: two rows")
    for row in evidence + smoke_evidence:
        audit.check(row["normal_termination"] == "yes", f"{row['job_name']}: evidence normal")
        audit.check(row["return_code"] == "0", f"{row['job_name']}: evidence return code")
        audit.check(row["stderr_bytes"] == "0", f"{row['job_name']}: evidence stderr")
        audit.check(
            (ROOT / row["repository_evidence_path"]).is_dir(),
            f"{row['job_name']}: repository evidence path",
        )
        audit.check(
            len(row["output_sha256"]) == 64
            and row["output_sha256"] == row["output_sha256"].upper(),
            f"{row['job_name']}: output hash format",
        )
        audit.check(
            "Def2/J auxiliary-basis notice" in row["warnings"],
            f"{row['job_name']}: auxiliary-basis notice missing from evidence",
        )
        if row["functional"] == "TPSSh":
            audit.check(
                "meta-GGA GIAO note" in row["warnings"]
                and "Dobson" in row["warnings"],
                f"{row['job_name']}: meta-GGA GIAO note missing from evidence",
            )
        else:
            audit.check(
                "meta-GGA" not in row["warnings"],
                f"{row['job_name']}: unexpected meta-GGA note",
            )

    exp_h = read_csv(ROOT / "03_experiment" / "exp_1H.csv")
    exp_c = read_csv(ROOT / "03_experiment" / "exp_13C.csv")
    raw_h = read_csv(ROOT / "03_experiment" / "sdbs_1H_raw_peaks.csv")
    audit.check(len(exp_h) == 10, "exp_1H.csv: ten assigned SDBS entries")
    audit.check(len(raw_h) == 28, "sdbs_1H_raw_peaks.csv: 28 rows")
    audit.check(len(exp_c) == 10, "exp_13C.csv: ten BMRB entries")
    audit.check(
        [row["peak_id"] for row in exp_h]
        == [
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
        ],
        "exp_1H.csv: SDBS peak-letter domain",
    )
    audit.check(
        {row["peak_id"] for row in exp_c} == {f"BMRB-C{i}" for i in range(1, 11)},
        "exp_13C.csv: BMRB source-atom domain",
    )
    audit.check(
        all(row["source_id"] == "BMRB:bmse001230" for row in exp_c),
        "exp_13C.csv: source identifiers",
    )
    audit.check(
        all(row["solvent"] == "CDCl3" and row["frequency_MHz"] == "500" for row in exp_c),
        "exp_13C.csv: BMRB conditions",
    )
    audit.check(
        all(row["source_id"] == "SDBS-4329-1H" for row in exp_h),
        "exp_1H.csv: source identifiers",
    )
    audit.check(
        all(row["solvent"] == "CDCl3" and row["frequency_MHz"] == "89.56" for row in exp_h),
        "exp_1H.csv: SDBS conditions",
    )

    assignment = read_csv(ROOT / "04_analysis" / "assignment_13C.csv")
    audit.check(len(assignment) == 10, "assignment_13C.csv: ten rows")
    audit.check(
        [row["atom_assignment"] for row in assignment]
        == [f"C{i}" for i in range(1, 11)],
        "assignment_13C.csv: atom domain",
    )
    calculated_c = {
        int(row["atom"]): float(row["delta_ppm"])
        for row in read_csv(ROOT / "04_analysis" / "nmr_b3lyp_tzvp.csv")
        if row["element"] == "C"
    }
    for row in assignment:
        atom = int(row["atom_assignment"][1:])
        calc = float(row["delta_calc_ppm"])
        exp = float(row["delta_exp_ppm"])
        deviation = float(row["deviation_ppm"])
        audit.check(abs(calc - calculated_c[atom]) < 1.0e-9, f"assignment: calc C{atom}")
        audit.check(abs(deviation - (calc - exp)) < 1.1e-4, f"assignment: deviation C{atom}")
        if atom in (8, 9):
            audit.check(row["confidence"] == "ambiguous_pair", f"assignment: ambiguous C{atom}")
        else:
            audit.check(
                "experimentally_unique" in row["confidence"],
                f"assignment: experimental uniqueness C{atom}",
            )

    plot_path = ROOT / "04_analysis" / "plot_13C.png"
    audit.check(
        plot_path.exists() and plot_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n",
        "plot_13C.png: valid PNG signature",
    )
    report = (ROOT / "05_report" / "section_2C.md").read_text(encoding="utf-8")
    for phrase in ("C8/C9", "ambiguous", "BMRB", "Stage 3", "no fitted slope"):
        audit.check(phrase.lower() in report.lower(), f"section_2C.md: missing {phrase}")

    print(f"Checks: {audit.checks}")
    print(f"Failures: {len(audit.failures)}")
    for failure in audit.failures[:30]:
        print(f"FAIL: {failure}")
    if audit.failures:
        raise SystemExit(1)
    print("STAGE 2 AUDIT PASS")


if __name__ == "__main__":
    main()

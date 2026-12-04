"""Build Stage 1 shielding, shift, and basis-convergence tables."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JOB_NAMES = {
    "def2-SVP": {
        "camphor": "camphor_nmr_b3lyp_def2svp_v1",
        "tms": "tms_nmr_b3lyp_def2svp_v1",
    },
    "def2-TZVP": {
        "camphor": "camphor_nmr_b3lyp_def2tzvp_v1",
        "tms": "tms_nmr_b3lyp_def2tzvp_v1",
    },
    "pcSseg-2": {
        "camphor": "camphor_nmr_b3lyp_pcsseg2_v1",
        "tms": "tms_nmr_b3lyp_pcsseg2_v1",
    },
}


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external-root", type=Path, required=True)
    parser.add_argument(
        "--bases",
        nargs="+",
        choices=list(JOB_NAMES),
        default=list(JOB_NAMES),
    )
    parser.add_argument("--write-convergence", action="store_true")
    return parser.parse_args()


def read_metadata(job_directory: Path) -> dict:
    metadata_path = job_directory / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if metadata.get("return_code") != 0 or not metadata.get("normal_termination"):
        raise RuntimeError(f"Job did not terminate normally: {metadata_path}")
    if not metadata.get("shieldings"):
        raise RuntimeError(f"No shieldings found: {metadata_path}")
    return metadata


def read_atom_mapping() -> dict[int, dict]:
    mapping = {}
    with (ROOT / "01_structure" / "atom_mapping.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        for row in csv.DictReader(handle):
            mapping[int(row["atom_id"])] = row
    return mapping


def shielding_rows(metadata: dict) -> dict[int, dict]:
    return {row["atom_id"]: row for row in metadata["shieldings"]}


def tms_reference(metadata: dict) -> dict[str, dict]:
    references = {}
    for element, nucleus, expected_atoms in (("C", "13C", 4), ("H", "1H", 12)):
        values = [
            row["sigma_ppm"]
            for row in metadata["shieldings"]
            if row["element"] == element
        ]
        if len(values) != expected_atoms:
            raise RuntimeError(
                f"Expected {expected_atoms} TMS {element} shieldings, found {len(values)}"
            )
        references[nucleus] = {
            "mean": statistics.mean(values),
            "min": min(values),
            "max": max(values),
            "stdev": statistics.stdev(values),
            "count": len(values),
        }
    return references


def atom_note(atom_id: int, element: str, mapping: dict[int, dict], tms: dict) -> str:
    mapping_row = mapping[atom_id]
    if element == "C":
        detail = mapping_row["notes"] or "carbon"
        return f"{detail}; TMS 13C sigma={tms['13C']['mean']:.4f} ppm"
    parent = mapping_row["parent_carbon"]
    return (
        f"attached to {parent}; TMS 1H sigma={tms['1H']['mean']:.4f} ppm"
    )


def write_production_table(
    path: Path,
    camphor_metadata: dict,
    tms: dict[str, dict],
    mapping: dict[int, dict],
) -> None:
    rows = shielding_rows(camphor_metadata)
    expected_carbon_ids = list(range(1, 11))
    expected_hydrogen_ids = list(range(12, 28))
    if sorted(row["atom_id"] for row in rows.values() if row["element"] == "C") != expected_carbon_ids:
        raise RuntimeError("Camphor carbon atom IDs do not match the structure mapping")
    if sorted(row["atom_id"] for row in rows.values() if row["element"] == "H") != expected_hydrogen_ids:
        raise RuntimeError("Camphor hydrogen atom IDs do not match the structure mapping")

    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["atom", "element", "sigma_ppm", "delta_ppm", "notes"])
        for atom_id in expected_carbon_ids + expected_hydrogen_ids:
            shield = rows[atom_id]
            nucleus = "13C" if shield["element"] == "C" else "1H"
            delta = tms[nucleus]["mean"] - shield["sigma_ppm"]
            writer.writerow(
                [
                    atom_id,
                    shield["element"],
                    f"{shield['sigma_ppm']:.4f}",
                    f"{delta:.4f}",
                    atom_note(atom_id, shield["element"], mapping, tms),
                ]
            )


def write_tms_summary(
    path: Path,
    basis_metadata: dict[str, tuple[dict, dict[str, dict]]],
) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "basis",
                "nucleus",
                "sigma_mean_ppm",
                "sigma_min_ppm",
                "sigma_max_ppm",
                "sigma_stdev_ppm",
                "n_equivalent_atoms",
                "job_name",
                "wall_time_s",
            ]
        )
        for basis, (metadata, references) in basis_metadata.items():
            for nucleus in ("13C", "1H"):
                reference = references[nucleus]
                writer.writerow(
                    [
                        basis,
                        nucleus,
                        f"{reference['mean']:.6f}",
                        f"{reference['min']:.4f}",
                        f"{reference['max']:.4f}",
                        f"{reference['stdev']:.6f}",
                        reference["count"],
                        metadata["job_name"],
                        f"{metadata['wall_time_seconds']:.3f}",
                    ]
                )


def write_convergence_table(
    path: Path,
    basis_data: dict[str, dict],
    mapping: dict[int, dict],
) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "basis",
                "nucleus",
                "atom",
                "sigma_ppm",
                "delta_ppm",
                "wall_time_min",
                "notes",
            ]
        )
        for basis, data in basis_data.items():
            tms = data["tms"]
            camphor_metadata = data["camphor_metadata"]
            total_wall_minutes = (
                camphor_metadata["wall_time_seconds"]
                + data["tms_metadata"]["wall_time_seconds"]
            ) / 60.0
            rows = shielding_rows(camphor_metadata)
            for atom_id in range(1, 28):
                shield = rows[atom_id]
                if shield["element"] not in ("C", "H"):
                    continue
                nucleus = "13C" if shield["element"] == "C" else "1H"
                delta = tms[nucleus]["mean"] - shield["sigma_ppm"]
                writer.writerow(
                    [
                        basis,
                        nucleus,
                        atom_id,
                        f"{shield['sigma_ppm']:.4f}",
                        f"{delta:.4f}",
                        f"{total_wall_minutes:.4f}",
                        (
                            f"{atom_note(atom_id, shield['element'], mapping, tms)}; "
                            f"camphor wall={camphor_metadata['wall_time_seconds'] / 60.0:.4f} min; "
                            f"TMS wall={data['tms_metadata']['wall_time_seconds'] / 60.0:.4f} min"
                        ),
                    ]
                )


def main() -> None:
    arguments = parse_arguments()
    if "def2-TZVP" not in arguments.bases:
        raise RuntimeError("def2-TZVP is required to build the production table")

    mapping = read_atom_mapping()
    basis_data = {}
    tms_results = {}
    for basis in arguments.bases:
        jobs = JOB_NAMES[basis]
        camphor_metadata = read_metadata(arguments.external_root / jobs["camphor"])
        tms_metadata = read_metadata(arguments.external_root / jobs["tms"])
        references = tms_reference(tms_metadata)
        basis_data[basis] = {
            "camphor_metadata": camphor_metadata,
            "tms_metadata": tms_metadata,
            "tms": references,
        }
        tms_results[basis] = (tms_metadata, references)

    production_path = ROOT / "04_analysis" / "nmr_b3lyp_tzvp.csv"
    write_production_table(
        production_path,
        basis_data["def2-TZVP"]["camphor_metadata"],
        tms_results["def2-TZVP"][1],
        mapping,
    )
    write_tms_summary(ROOT / "02_calcs" / "tms_b3lyp" / "summary.csv", tms_results)

    if arguments.write_convergence:
        missing = [basis for basis in JOB_NAMES if basis not in basis_data]
        if missing:
            raise RuntimeError(
                "Convergence table needs all three bases; missing " + ", ".join(missing)
            )
        write_convergence_table(
            ROOT / "04_analysis" / "basis_convergence.csv",
            basis_data,
            mapping,
        )

    print(f"Wrote: {production_path}")
    print(f"Wrote: {ROOT / '02_calcs' / 'tms_b3lyp' / 'summary.csv'}")
    if arguments.write_convergence:
        print(f"Wrote: {ROOT / '04_analysis' / 'basis_convergence.csv'}")


if __name__ == "__main__":
    main()

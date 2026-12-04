"""Validate and summarize the Stage 1 basis-set convergence table."""

from __future__ import annotations

import argparse
import csv
import math
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TABLE = ROOT / "04_analysis" / "basis_convergence.csv"
BASIS_ORDER = ("def2-SVP", "def2-TZVP", "pcSseg-2")
EXPECTED_ATOMS = {
    "13C": list(range(1, 11)),
    "1H": list(range(12, 28)),
}
TMS_PATTERN = re.compile(r"TMS (13C|1H) sigma=([0-9]+\.[0-9]+) ppm")
REQUIRED_COLUMNS = {
    "basis",
    "nucleus",
    "atom",
    "sigma_ppm",
    "delta_ppm",
    "wall_time_min",
    "notes",
}


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=DEFAULT_TABLE)
    return parser.parse_args()


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS.difference(reader.fieldnames or [])
        if missing:
            raise RuntimeError("Missing columns: " + ", ".join(sorted(missing)))
        return list(reader)


def validate_rows(rows: list[dict[str, str]]) -> dict[tuple[str, str], dict[int, dict[str, str]]]:
    grouped: dict[tuple[str, str], dict[int, dict[str, str]]] = {}
    for row in rows:
        basis = row["basis"]
        nucleus = row["nucleus"]
        if basis not in BASIS_ORDER or nucleus not in EXPECTED_ATOMS:
            raise RuntimeError(f"Unexpected basis/nucleus: {basis}/{nucleus}")
        atom_id = int(row["atom"])
        key = (basis, nucleus)
        grouped.setdefault(key, {})
        if atom_id in grouped[key]:
            raise RuntimeError(f"Duplicate row: {basis} {nucleus} atom {atom_id}")
        grouped[key][atom_id] = row

    for basis in BASIS_ORDER:
        for nucleus, expected_atoms in EXPECTED_ATOMS.items():
            key = (basis, nucleus)
            if key not in grouped:
                raise RuntimeError(f"Missing rows: {basis} {nucleus}")
            if sorted(grouped[key]) != expected_atoms:
                raise RuntimeError(f"Atom IDs do not match the fixed mapping: {basis} {nucleus}")

    for row in rows:
        sigma = float(row["sigma_ppm"])
        delta = float(row["delta_ppm"])
        wall_time = float(row["wall_time_min"])
        if not all(math.isfinite(value) for value in (sigma, delta, wall_time)):
            raise RuntimeError(f"Non-finite value in row: {row}")
        if wall_time <= 0:
            raise RuntimeError(f"Non-positive wall time in row: {row}")
        match = TMS_PATTERN.search(row["notes"])
        if not match or match.group(1) != row["nucleus"]:
            raise RuntimeError(f"Missing or mismatched TMS note: {row}")
        tms_sigma = float(match.group(2))
        if abs((tms_sigma - sigma) - delta) > 0.0002:
            raise RuntimeError(f"delta does not equal sigma(TMS) - sigma(sample): {row}")

    return grouped


def adjacent_statistics(
    grouped: dict[tuple[str, str], dict[int, dict[str, str]]],
    nucleus: str,
    lower_basis: str,
    upper_basis: str,
) -> dict[str, float | int]:
    lower_rows = grouped[(lower_basis, nucleus)]
    upper_rows = grouped[(upper_basis, nucleus)]
    differences = []
    for atom_id, lower_row in lower_rows.items():
        upper_row = upper_rows[atom_id]
        difference = float(upper_row["delta_ppm"]) - float(lower_row["delta_ppm"])
        differences.append((atom_id, difference))
    absolute = [abs(difference) for _, difference in differences]
    max_atom, max_difference = max(
        differences, key=lambda item: abs(item[1])
    )
    return {
        "count": len(differences),
        "mae": sum(absolute) / len(absolute),
        "rms": math.sqrt(sum(value * value for value in absolute) / len(absolute)),
        "max": abs(max_difference),
        "max_atom": max_atom,
    }


def format_statistics_table(
    grouped: dict[tuple[str, str], dict[int, dict[str, str]]],
) -> list[str]:
    lines = [
        "| Pair | Nucleus | N | MAE / ppm | RMS / ppm | Max | Max atom |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for lower_basis, upper_basis in zip(BASIS_ORDER, BASIS_ORDER[1:]):
        for nucleus in EXPECTED_ATOMS:
            result = adjacent_statistics(grouped, nucleus, lower_basis, upper_basis)
            lines.append(
                f"| {lower_basis} -> {upper_basis} | {nucleus} | {result['count']} | "
                f"{result['mae']:.4f} | {result['rms']:.4f} | "
                f"{result['max']:.4f} | {result['max_atom']} |"
            )
    return lines


def main() -> None:
    arguments = parse_arguments()
    rows = load_rows(arguments.table)
    grouped = validate_rows(rows)
    print(f"Validated: {len(rows)} rows; 3 bases x (10 C + 16 H) atoms")
    print("Validation: atom IDs, fields, timings, and delta = sigma(TMS) - sigma(sample) passed")
    print()
    print("\n".join(format_statistics_table(grouped)))


if __name__ == "__main__":
    main()

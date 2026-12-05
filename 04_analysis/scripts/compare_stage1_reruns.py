"""Compare the 2026-12-06 independent Stage 1 reruns with the original jobs."""

from __future__ import annotations

import argparse
from pathlib import Path

from verify_stage1 import (
    PRODUCTION_JOBS,
    TEST_JOBS,
    Audit,
    max_coordinate_difference,
    parse_orca_output,
    read_json,
)


DEFAULT_ORIGINAL_ROOT = Path(
    r"C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1"
)
DEFAULT_AUDIT_ROOT = Path(
    r"C:\Users\Cui Zhihao\QuantumChem\external_data\camphor_nmr\stage1_audit"
)

AUDIT_TEST_NAMES = {
    "water_opt_b3lyp_d3_svp_v3": "audit_water_opt_b3lyp_d3_svp_v1",
    "water_freq_b3lyp_d3_svp_v4": "audit_water_freq_b3lyp_d3_svp_v1",
    "water_nmr_b3lyp_def2svp_v3": "audit_water_nmr_b3lyp_def2svp_v1",
    "water_nmr_b3lyp_def2tzvp_v3": "audit_water_nmr_b3lyp_def2tzvp_v1",
    "water_nmr_b3lyp_pcsseg2_v3": "audit_water_nmr_b3lyp_pcsseg2_v1",
}


def shielding_signature(rows: list[dict]) -> list[tuple[int, str, float]]:
    return [
        (row["nucleus_index_0based"], row["element"], row["sigma_ppm"])
        for row in rows
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-root", type=Path, default=DEFAULT_ORIGINAL_ROOT)
    parser.add_argument("--audit-root", type=Path, default=DEFAULT_AUDIT_ROOT)
    arguments = parser.parse_args()

    audit = Audit()
    job_count = 0
    wall_time_total = 0.0
    pairs = [
        ("production", job_name, "production", f"audit_{job_name}")
        for job_name in PRODUCTION_JOBS
    ]
    pairs.extend(
        ("test", job_name, "test", audit_name)
        for job_name, audit_name in AUDIT_TEST_NAMES.items()
    )

    for original_group, original_name, audit_group, audit_name in pairs:
        job_count += 1
        original_dir = arguments.original_root / original_group / original_name
        audit_dir = arguments.audit_root / audit_group / audit_name
        audit.check(
            original_dir.is_dir(), f"Original job directory exists: {original_name}"
        )
        audit.check(audit_dir.is_dir(), f"Audit job directory exists: {audit_name}")
        if not original_dir.is_dir() or not audit_dir.is_dir():
            continue

        original_metadata = read_json(original_dir / "metadata.json")
        audit_metadata = read_json(audit_dir / "metadata.json")
        audit_output = audit_dir / f"{audit_name}.out"
        audit_error = audit_dir / f"{audit_name}.err"
        parsed = parse_orca_output(audit_output)
        wall_time_total += float(audit_metadata["wall_time_seconds"])

        audit.equal(
            parsed["normal_termination"],
            True,
            f"Audit normal termination: {audit_name}",
        )
        audit.equal(audit_error.stat().st_size, 0, f"Audit stderr empty: {audit_name}")
        audit.equal(
            audit_metadata["return_code"], 0, f"Audit return code zero: {audit_name}"
        )
        audit.equal(
            audit_metadata["normal_termination"],
            True,
            f"Audit metadata normal termination: {audit_name}",
        )
        audit.check(
            "Program Version 6.1.1" in parsed["version_lines"][-1],
            f"Audit ORCA 6.1.1 version: {audit_name}",
        )
        audit.equal(
            audit_metadata["simple_keywords"],
            original_metadata["simple_keywords"],
            f"Keywords match: {audit_name}",
        )
        audit.equal(
            audit_metadata["nprocs"],
            original_metadata["nprocs"],
            f"MPI process count matches: {audit_name}",
        )
        audit.equal(
            audit_metadata["maxcore_mb_per_process"],
            original_metadata["maxcore_mb_per_process"],
            f"maxcore matches: {audit_name}",
        )
        audit.equal(
            parsed["final_energy"],
            original_metadata["final_single_point_energy_hartree"],
            f"Final energy matches exactly: {audit_name}",
        )
        audit.equal(
            audit_metadata["final_single_point_energy_hartree"],
            parsed["final_energy"],
            f"Audit metadata energy matches output: {audit_name}",
        )
        audit.equal(
            parsed["frequencies"],
            original_metadata["frequencies_cm_minus_1"],
            f"Frequency list matches exactly: {audit_name}",
        )
        audit.equal(
            shielding_signature(parsed["shieldings"]),
            shielding_signature(original_metadata["shieldings"]),
            f"Shielding list matches exactly: {audit_name}",
        )
        geometry_difference = max_coordinate_difference(
            original_dir / "final_geometry.xyz",
            audit_dir / "final_geometry.xyz",
        )
        audit.equal(
            geometry_difference,
            0.0,
            f"Final geometry matches exactly: {audit_name}",
        )

    print(f"Compared jobs: {job_count}")
    print(f"Audit wall time total: {wall_time_total:.3f} s")
    print(f"Checks: {audit.checks}")
    print(f"Failures: {len(audit.failures)}")
    if audit.failures:
        for failure in audit.failures:
            print(f"  {failure}")
        return 1
    print("RERUN COMPARISON PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

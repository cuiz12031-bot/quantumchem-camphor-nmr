"""Run one ORCA job from an ASE-readable XYZ structure.

The script keeps the generated input, original stdout/stderr, exact command,
timing, parsed metadata, a selected text excerpt, and the final geometry when
one is present in the ORCA output.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from ase.io import read, write


DEFAULT_ORCA = Path("C:/ORCA_6.1.1/orca.exe")
DEFAULT_TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "orca_job.inp.tmpl"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, required=True)
    parser.add_argument("--workdir", type=Path, required=True)
    parser.add_argument("--job-name", required=True)
    parser.add_argument("--keywords", required=True)
    parser.add_argument("--charge", type=int, default=0)
    parser.add_argument("--multiplicity", type=int, default=1)
    parser.add_argument("--nprocs", type=int, default=4)
    parser.add_argument("--maxcore", type=int, default=2000)
    parser.add_argument("--orca", type=Path, default=DEFAULT_ORCA)
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def render_input(
    template_path: Path,
    destination: Path,
    keywords: str,
    charge: int,
    multiplicity: int,
    nprocs: int,
    maxcore: int,
    geometry_filename: str,
) -> None:
    text = template_path.read_text(encoding="utf-8")
    replacements = {
        "{{simple_keywords}}": keywords,
        "{{nprocs}}": str(nprocs),
        "{{maxcore}}": str(maxcore),
        "{{charge}}": str(charge),
        "{{multiplicity}}": str(multiplicity),
        "{{geometry_filename}}": geometry_filename,
    }
    for placeholder, value in replacements.items():
        text = text.replace(placeholder, value)
    if "{{" in text or "}}" in text:
        raise RuntimeError(f"Unresolved placeholder in template: {template_path}")
    destination.write_text(text.rstrip() + "\n", encoding="utf-8")


def parse_orca_output(text: str) -> dict:
    version_matches = re.findall(r"^.*Program Version.*$", text, flags=re.MULTILINE)
    final_energy_matches = re.findall(
        r"^FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)\s*$", text, flags=re.MULTILINE
    )
    total_run_matches = re.findall(
        r"^TOTAL RUN TIME:\s+(.+?)\s*$", text, flags=re.MULTILINE
    )
    optimization_converged = bool(
        re.search(r"THE OPTIMIZATION HAS CONVERGED", text)
    )

    frequencies = []
    frequency_start = text.find("VIBRATIONAL FREQUENCIES")
    if frequency_start >= 0:
        for line in text[frequency_start:].splitlines():
            match = re.match(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1\s*$", line)
            if match:
                frequencies.append(float(match.group(1)))
    imaginary_frequencies = [value for value in frequencies if value < -0.01]

    shieldings = []
    shielding_start = text.find("CHEMICAL SHIELDING SUMMARY")
    if shielding_start >= 0:
        for line in text[shielding_start:].splitlines():
            match = re.match(
                r"^\s*(\d+)\s+([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", line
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

    coordinates = []
    coordinate_pattern = re.compile(
        r"CARTESIAN COORDINATES \(ANGSTROEM\)\s*\n\s*-+\s*\n"
        r"((?:\s*[A-Z][a-z]?\s+[-+]?\d+\.\d+\s+[-+]?\d+\.\d+\s+[-+]?\d+\.\d+\s*\n?)+)"
    )
    for block in coordinate_pattern.findall(text):
        block_atoms = []
        for line in block.splitlines():
            fields = line.split()
            if len(fields) >= 4:
                block_atoms.append((fields[0], float(fields[1]), float(fields[2]), float(fields[3])))
        if block_atoms:
            coordinates = block_atoms

    return {
        "version_lines": version_matches,
        "final_single_point_energy_hartree": (
            float(final_energy_matches[-1]) if final_energy_matches else None
        ),
        "total_run_time": total_run_matches[-1] if total_run_matches else None,
        "normal_termination": "ORCA TERMINATED NORMALLY" in text,
        "optimization_converged": optimization_converged,
        "frequencies_cm_minus_1": frequencies,
        "imaginary_frequencies_cm_minus_1": imaginary_frequencies,
        "imaginary_frequency_count": len(imaginary_frequencies),
        "shieldings": shieldings,
        "final_geometry": coordinates,
    }


def build_selected_output(parsed: dict, output_path: Path, err_path: Path) -> str:
    lines = ["=== ORCA VERSION ==="]
    lines.extend(parsed["version_lines"] or ["not found"])
    lines.extend(
        [
            "",
            "=== TERMINATION ===",
            f"normal_termination={parsed['normal_termination']}",
            f"optimization_converged={parsed['optimization_converged']}",
            f"total_run_time={parsed['total_run_time']}",
            f"final_single_point_energy_hartree={parsed['final_single_point_energy_hartree']}",
            f"imaginary_frequency_count={parsed['imaginary_frequency_count']}",
        ]
    )
    if parsed["frequencies_cm_minus_1"]:
        lines.extend(["", "=== VIBRATIONAL FREQUENCIES (cm^-1) ==="])
        lines.append(" ".join(f"{value:.2f}" for value in parsed["frequencies_cm_minus_1"]))
        lines.append(
            "imaginary: "
            + (
                ", ".join(f"{value:.2f}" for value in parsed["imaginary_frequencies_cm_minus_1"])
                if parsed["imaginary_frequencies_cm_minus_1"]
                else "none"
            )
        )
    if parsed["shieldings"]:
        lines.extend(
            [
                "",
                "=== CHEMICAL SHIELDINGS (ppm) ===",
                "atom_id element sigma_ppm anisotropy_ppm",
            ]
        )
        for row in parsed["shieldings"]:
            lines.append(
                f"{row['atom_id']:>3d} {row['element']:>2s} "
                f"{row['sigma_ppm']:>12.4f} {row['anisotropy_ppm']:>12.4f}"
            )
    warning_lines = []
    for line in output_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("WARNING") or line.startswith("ERROR"):
            warning_lines.append(line)
    if warning_lines:
        lines.extend(["", "=== WARNINGS / ERRORS ==="])
        lines.extend(warning_lines[:200])
    error_text = err_path.read_text(encoding="utf-8", errors="replace").strip()
    if error_text:
        lines.extend(["", "=== STDERR ===", error_text[:8000]])
    return "\n".join(lines) + "\n"


def main() -> int:
    arguments = parse_arguments()
    geometry_path = arguments.geometry.resolve()
    workdir = arguments.workdir.resolve()
    workdir.mkdir(parents=True, exist_ok=True)

    input_path = workdir / f"{arguments.job_name}.inp"
    output_path = workdir / f"{arguments.job_name}.out"
    error_path = workdir / f"{arguments.job_name}.err"
    command_path = workdir / "command.txt"
    metadata_path = workdir / "metadata.json"
    selected_path = workdir / "selected_output.txt"
    final_geometry_path = workdir / "final_geometry.xyz"

    outputs = [input_path, output_path, error_path, command_path, metadata_path, selected_path]
    if not arguments.overwrite:
        existing = [path for path in outputs if path.exists()]
        if existing:
            raise RuntimeError(
                "Refusing to overwrite existing job files: "
                + ", ".join(str(path) for path in existing)
            )

    atoms = read(geometry_path, format="xyz")
    local_geometry_path = workdir / "geometry.xyz"
    write(local_geometry_path, atoms, format="xyz", comment=f"Input geometry for {arguments.job_name}")

    render_input(
        template_path=arguments.template,
        destination=input_path,
        keywords=arguments.keywords,
        charge=arguments.charge,
        multiplicity=arguments.multiplicity,
        nprocs=arguments.nprocs,
        maxcore=arguments.maxcore,
        geometry_filename=local_geometry_path.name,
    )

    command = [str(arguments.orca), input_path.name]
    command_text = (
        subprocess.list2cmdline(command)
        + f" > {output_path.name} 2> {error_path.name}"
    )
    command_path.write_text(command_text + "\n", encoding="utf-8")
    started_at = datetime.now().astimezone().isoformat(timespec="seconds")
    timer_start = time.perf_counter()
    print(f"Starting {arguments.job_name} at {started_at}", flush=True)
    print(f"Command: {command_text}", flush=True)

    creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    with output_path.open("w", encoding="utf-8", errors="replace") as stdout_handle:
        with error_path.open("w", encoding="utf-8", errors="replace") as stderr_handle:
            completed = subprocess.run(
                command,
                cwd=workdir,
                stdout=stdout_handle,
                stderr=stderr_handle,
                check=False,
                creationflags=creation_flags,
            )
    elapsed_seconds = time.perf_counter() - timer_start
    finished_at = datetime.now().astimezone().isoformat(timespec="seconds")

    output_text = output_path.read_text(encoding="utf-8", errors="replace")
    parsed = parse_orca_output(output_text)
    final_geometry_source = "output_cartesian"
    final_geometry_atom_count = len(parsed["final_geometry"])
    orca_xyz_path = workdir / f"{arguments.job_name}.xyz"
    if orca_xyz_path.exists():
        final_atoms = read(orca_xyz_path, format="xyz")
        write(
            final_geometry_path,
            final_atoms,
            format="xyz",
            comment=f"Final geometry from {arguments.job_name}; ORCA {orca_xyz_path.name}",
        )
        final_geometry_source = "orca_xyz"
        final_geometry_atom_count = len(final_atoms)
    elif parsed["final_geometry"]:
        geometry_lines = [
            str(len(parsed["final_geometry"])),
            f"Final geometry from {arguments.job_name}; ORCA Cartesian coordinates",
        ]
        geometry_lines.extend(
            f"{symbol:<2s} {x:14.8f} {y:14.8f} {z:14.8f}"
            for symbol, x, y, z in parsed["final_geometry"]
        )
        final_geometry_path.write_text("\n".join(geometry_lines) + "\n", encoding="utf-8")

    metadata = {
        "job_name": arguments.job_name,
        "simple_keywords": arguments.keywords,
        "charge": arguments.charge,
        "multiplicity": arguments.multiplicity,
        "nprocs": arguments.nprocs,
        "maxcore_mb_per_process": arguments.maxcore,
        "orca_executable": str(arguments.orca),
        "command": command_text,
        "working_directory": str(workdir),
        "input_sha256": sha256(input_path),
        "output_sha256": sha256(output_path),
        "error_sha256": sha256(error_path),
        "started_at": started_at,
        "finished_at": finished_at,
        "wall_time_seconds": round(elapsed_seconds, 3),
        "wall_time_minutes": round(elapsed_seconds / 60.0, 4),
        "return_code": completed.returncode,
        "final_geometry_file": (
            str(final_geometry_path) if final_geometry_path.exists() else None
        ),
        "final_geometry_source": final_geometry_source if final_geometry_path.exists() else None,
        "final_geometry_atom_count": (
            final_geometry_atom_count if final_geometry_path.exists() else None
        ),
        **parsed,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    selected_path.write_text(
        build_selected_output(parsed, output_path, error_path), encoding="utf-8"
    )

    print(f"Finished {arguments.job_name} at {finished_at}", flush=True)
    print(f"Wall time: {elapsed_seconds:.2f} s", flush=True)
    print(f"Return code: {completed.returncode}", flush=True)
    print(f"Normal termination: {parsed['normal_termination']}", flush=True)
    print(f"Final energy: {parsed['final_single_point_energy_hartree']}", flush=True)
    print(f"Imaginary frequencies: {parsed['imaginary_frequency_count']}", flush=True)
    print(f"Shielding rows: {len(parsed['shieldings'])}", flush=True)

    if completed.returncode != 0:
        print(f"ORCA returned nonzero status. Inspect {output_path} and {error_path}.", file=sys.stderr)
        return completed.returncode
    if not parsed["normal_termination"]:
        print(f"ORCA did not report normal termination. Inspect {output_path}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Build the final Stage 3 assignments, error statistics, and calibration tables."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable


ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "04_analysis"
EXPERIMENT = ROOT / "03_experiment"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict[str, object]]) -> None:
    materialized = list(rows)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in materialized:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def mean(values: Iterable[float]) -> float:
    materialized = list(values)
    if not materialized:
        raise ValueError("Cannot average an empty sequence")
    return sum(materialized) / len(materialized)


def linear_fit(x_values: list[float], y_values: list[float]) -> tuple[float, float, float]:
    if len(x_values) != len(y_values) or len(x_values) < 2:
        raise ValueError("A linear fit requires at least two paired observations")
    x_mean = mean(x_values)
    y_mean = mean(y_values)
    sxx = sum((value - x_mean) ** 2 for value in x_values)
    syy = sum((value - y_mean) ** 2 for value in y_values)
    sxy = sum(
        (x_value - x_mean) * (y_value - y_mean)
        for x_value, y_value in zip(x_values, y_values)
    )
    if sxx <= 0 or syy <= 0:
        raise ValueError("Degenerate linear fit")
    slope = sxy / sxx
    intercept = y_mean - slope * x_mean
    r_squared = (sxy * sxy) / (sxx * syy)
    return intercept, slope, r_squared


@dataclass(frozen=True)
class ShiftSet:
    sigmas: dict[tuple[str, int], float]
    deltas: dict[tuple[str, int], float]


@dataclass(frozen=True)
class Environment:
    label: str
    parent: str
    atom_ids: tuple[int, ...]
    weight: int

    @property
    def family(self) -> str:
        return "methyl_group" if len(self.atom_ids) == 3 else "single_H"


CARBON_ENVIRONMENTS = [
    Environment("C1", "C1", (1,), 1),
    Environment("C2", "C2", (2,), 1),
    Environment("C3", "C3", (3,), 1),
    Environment("C4", "C4", (4,), 1),
    Environment("C5", "C5", (5,), 1),
    Environment("C6", "C6", (6,), 1),
    Environment("C7", "C7", (7,), 1),
    Environment("C8", "C8", (8,), 1),
    Environment("C9", "C9", (9,), 1),
    Environment("C10", "C10", (10,), 1),
]


HYDROGEN_ENVIRONMENTS = [
    Environment("H12", "C3", (12,), 1),
    Environment("H13", "C3", (13,), 1),
    Environment("H14", "C4", (14,), 1),
    Environment("H15", "C5", (15,), 1),
    Environment("H16", "C5", (16,), 1),
    Environment("H17", "C6", (17,), 1),
    Environment("H18", "C6", (18,), 1),
    Environment("H19+H20+H21", "C8", (19, 20, 21), 3),
    Environment("H22+H23+H24", "C9", (22, 23, 24), 3),
    Environment("H25+H26+H27", "C10", (25, 26, 27), 3),
]


CARBON_PEAK_BY_ATOM = {
    1: "BMRB-C10",
    2: "BMRB-C8",
    3: "BMRB-C6",
    4: "BMRB-C7",
    5: "BMRB-C4",
    6: "BMRB-C5",
    7: "BMRB-C9",
    8: "BMRB-C1",
    9: "BMRB-C2",
    10: "BMRB-C3",
}


def grouped_values(
    shifts: ShiftSet,
    nucleus: str,
    environments: list[Environment],
) -> tuple[dict[str, float], dict[str, float]]:
    sigma_values: dict[str, float] = {}
    delta_values: dict[str, float] = {}
    for environment in environments:
        keys = [(nucleus, atom_id) for atom_id in environment.atom_ids]
        sigma_values[environment.label] = mean(shifts.sigmas[key] for key in keys)
        delta_values[environment.label] = mean(shifts.deltas[key] for key in keys)
    return sigma_values, delta_values


def load_main_shifts() -> ShiftSet:
    rows = read_csv(ANALYSIS / "nmr_b3lyp_tzvp.csv")
    sigmas: dict[tuple[str, int], float] = {}
    deltas: dict[tuple[str, int], float] = {}
    for row in rows:
        atom = int(row["atom"])
        nucleus = "13C" if row["element"] == "C" else "1H"
        sigmas[(nucleus, atom)] = float(row["sigma_ppm"])
        deltas[(nucleus, atom)] = float(row["delta_ppm"])
    if set(atom for nucleus, atom in sigmas if nucleus == "13C") != set(range(1, 11)):
        raise ValueError("Main table does not contain C1-C10")
    if set(atom for nucleus, atom in sigmas if nucleus == "1H") != set(range(12, 28)):
        raise ValueError("Main table does not contain H12-H27")
    return ShiftSet(sigmas, deltas)


def load_basis_shifts(basis: str) -> ShiftSet:
    sigmas: dict[tuple[str, int], float] = {}
    deltas: dict[tuple[str, int], float] = {}
    for row in read_csv(ANALYSIS / "basis_convergence.csv"):
        if row["basis"] != basis:
            continue
        key = (row["nucleus"], int(row["atom"]))
        sigmas[key] = float(row["sigma_ppm"])
        deltas[key] = float(row["delta_ppm"])
    if len(sigmas) != 26:
        raise ValueError(f"Basis table {basis} does not contain 26 nuclei")
    return ShiftSet(sigmas, deltas)


def load_functional_shifts(functional: str) -> ShiftSet:
    sigmas: dict[tuple[str, int], float] = {}
    deltas: dict[tuple[str, int], float] = {}
    for row in read_csv(ANALYSIS / "functional.csv"):
        if row["functional"] != functional or row["basis"] != "def2-TZVP":
            continue
        key = (row["nucleus"], int(row["atom"]))
        sigmas[key] = float(row["sigma_ppm"])
        deltas[key] = float(row["delta_ppm"])
    if len(sigmas) != 26:
        raise ValueError(f"Functional table {functional} does not contain 26 nuclei")
    return ShiftSet(sigmas, deltas)


def load_solvent_shifts(model: str) -> ShiftSet:
    sigmas: dict[tuple[str, int], float] = {}
    deltas: dict[tuple[str, int], float] = {}
    for row in read_csv(ANALYSIS / "solvent.csv"):
        if row["model"] != model:
            continue
        key = (row["nucleus"], int(row["atom"]))
        sigmas[key] = float(row["sigma_ppm"])
        deltas[key] = float(row["delta_ppm"])
    if len(sigmas) != 26:
        raise ValueError(f"Solvent table {model} does not contain 26 nuclei")
    return ShiftSet(sigmas, deltas)


def ordered_assignment(
    calculated: dict[str, float],
    experimental: list[dict[str, str]],
    *,
    shift_column: str,
    reverse_calculated: bool = False,
) -> list[tuple[Environment, dict[str, str]]]:
    calculated_order = sorted(
        calculated,
        key=lambda key: calculated[key],
        reverse=not reverse_calculated,
    )
    experimental_order = sorted(
        experimental,
        key=lambda row: float(row[shift_column]),
        reverse=True,
    )
    if len(calculated_order) != len(experimental_order):
        raise ValueError("Calculated and experimental counts differ")
    return [
        (environment, peak)
        for environment, peak in zip(
            sorted(environments_by_label(), key=lambda environment: calculated[environment.label], reverse=True),
            experimental_order,
        )
    ]


def environments_by_label() -> list[Environment]:
    return HYDROGEN_ENVIRONMENTS


def build_hydrogen_assignment(
    main: ShiftSet,
    experimental_1h: list[dict[str, str]],
) -> tuple[list[dict[str, object]], dict[str, str]]:
    sigma_by_label, delta_by_label = grouped_values(
        main, "1H", HYDROGEN_ENVIRONMENTS
    )
    calculated_order = sorted(
        HYDROGEN_ENVIRONMENTS,
        key=lambda environment: delta_by_label[environment.label],
        reverse=True,
    )
    experimental_order = sorted(
        experimental_1h,
        key=lambda row: float(row["shift_ppm"]),
        reverse=True,
    )
    paired = list(zip(calculated_order, experimental_order))
    peak_by_environment = {
        environment.label: peak["peak_id"] for environment, peak in paired
    }
    peaks_by_id = {row["peak_id"]: row for row in experimental_1h}
    rows: list[dict[str, object]] = []
    for environment in calculated_order:
        peak_id = peak_by_environment[environment.label]
        peak = peaks_by_id[peak_id]
        delta_exp = float(peak["shift_ppm"])
        delta_calc = delta_by_label[environment.label]
        if environment.label in {"H19+H20+H21", "H22+H23+H24"}:
            confidence = "ambiguous_pair"
            experimental_status = "not_atom_mapped_in_SDBS; BMRB_methyl_pair_code_4"
            note = (
                "Rank-ordered numerical pairing used for the common error table; "
                "BMRB maps C8/C9 methyl groups as an ambiguous pair (code 4), "
                "and SDBS supplies no atom-specific 1H map. This row is not a "
                "unique experimental assignment."
            )
        elif peak_id in {"SDBS-1H-F", "SDBS-1H-G"}:
            confidence = "ambiguous_overlap"
            experimental_status = "not_atom_mapped_in_SDBS; F_and_G_same_0.001_ppm_rounded_shift"
            note = (
                "F and G are distinct SDBS entries at the same rounded 1.370 ppm; "
                "their position is unresolved and the H16/H18 order is a tentative "
                "rank match only."
            )
        else:
            confidence = "tentative_rank_match"
            experimental_status = "not_atom_mapped_in_SDBS"
            note = (
                "SDBS gives lettered shifts but no atom-specific map, multiplicity, "
                "or integration. Pairing follows the descending calculated and "
                "experimental order as a transparent one-to-one numerical baseline; "
                "it does not establish unique experimental identity."
            )
        rows.append(
            {
                "peak_id": peak_id,
                "atom_assignment": environment.label,
                "atom_group": environment.label,
                "atom_ids": ",".join(f"H{atom}" for atom in environment.atom_ids),
                "parent_carbon": environment.parent,
                "group_size": environment.weight,
                "sigma_calc_ppm": f"{sigma_by_label[environment.label]:.6f}",
                "delta_calc_ppm": f"{delta_calc:.6f}",
                "delta_exp_ppm": f"{delta_exp:.6f}",
                "deviation_ppm": f"{delta_calc - delta_exp:.6f}",
                "multiplicity": peak["multiplicity"],
                "integration": peak["integration"],
                "confidence": confidence,
                "experimental_status": experimental_status,
                "source_id": peak["source_id"],
                "notes": note,
            }
        )
    return rows, peak_by_environment


def build_carbon_assignment(
    main: ShiftSet,
    experimental_13c: list[dict[str, str]],
) -> tuple[list[dict[str, object]], dict[str, str]]:
    sigma_by_label, delta_by_label = grouped_values(
        main, "13C", CARBON_ENVIRONMENTS
    )
    experimental_by_id = {row["peak_id"]: row for row in experimental_13c}
    rows: list[dict[str, object]] = []
    peak_by_environment: dict[str, str] = {}
    for environment in CARBON_ENVIRONMENTS:
        atom_id = environment.atom_ids[0]
        peak_id = CARBON_PEAK_BY_ATOM[atom_id]
        peak_by_environment[environment.label] = peak_id
        if peak_id not in experimental_by_id:
            raise ValueError(f"Missing experimental carbon peak {peak_id}")
        peak = experimental_by_id[peak_id]
        delta_exp = float(peak["shift_ppm"])
        delta_calc = delta_by_label[environment.label]
        if atom_id in {8, 9}:
            experimental_status = "experimental_ambiguous_pair_BMRB_code_4"
            calculation_confirmation = "tentative_calculation_order_only"
            confidence = "ambiguous_pair"
            alternative = 19.7778 if atom_id == 8 else 19.1403
            note = (
                "Existing Stage 2 tentative pairing is preserved so each BMRB "
                "methyl peak is used once. BMRB does not distinguish C8 from C9; "
                f"swapping the two experimental shifts gives deviation "
                f"{delta_calc - alternative:+.4f} ppm for this atom. The numerical "
                "error table must not be read as a unique C8/C9 assignment."
            )
        else:
            experimental_status = "experimentally_unique_BMRB_code_1"
            agrees = atom_id in {2, 5, 6, 10}
            calculation_confirmation = (
                "calculation_order_agrees"
                if agrees
                else "calculation_order_does_not_confirm"
            )
            confidence = (
                "experimentally_unique_calc_agrees"
                if agrees
                else "experimentally_unique_calc_not_confirming"
            )
            note = (
                "BMRB connectivity and ambiguity code 1 provide the experimental "
                "mapping. The B3LYP/def2-TZVP ordering is evaluated separately "
                "and is not used to overwrite the experimental mapping."
            )
        rows.append(
            {
                "peak_id": peak_id,
                "atom_assignment": environment.label,
                "atom_group": environment.label,
                "atom_ids": f"C{atom_id}",
                "sigma_calc_ppm": f"{sigma_by_label[environment.label]:.6f}",
                "delta_calc_ppm": f"{delta_calc:.6f}",
                "delta_exp_ppm": f"{delta_exp:.6f}",
                "deviation_ppm": f"{delta_calc - delta_exp:.6f}",
                "experimental_status": experimental_status,
                "calculation_confirmation": calculation_confirmation,
                "confidence": confidence,
                "source_id": peak["source_id"],
                "notes": note,
            }
        )
    return rows, peak_by_environment


def paired_observations(
    shifts: ShiftSet,
    nucleus: str,
    experimental_by_peak: dict[str, dict[str, str]],
    peak_by_environment: dict[str, str],
) -> list[dict[str, object]]:
    environments = CARBON_ENVIRONMENTS if nucleus == "13C" else HYDROGEN_ENVIRONMENTS
    sigma_by_label, delta_by_label = grouped_values(shifts, nucleus, environments)
    observations = []
    for environment in environments:
        peak_id = peak_by_environment[environment.label]
        peak = experimental_by_peak[peak_id]
        observations.append(
            {
                "environment": environment.label,
                "peak_id": peak_id,
                "sigma": sigma_by_label[environment.label],
                "delta_calc": delta_by_label[environment.label],
                "delta_exp": float(peak["shift_ppm"]),
            }
        )
    return observations


def calculate_metrics(
    observations: list[dict[str, object]],
) -> tuple[dict[str, object], dict[str, object]]:
    sigma_values = [float(row["sigma"]) for row in observations]
    experimental_values = [float(row["delta_exp"]) for row in observations]
    calculated_values = [float(row["delta_calc"]) for row in observations]
    intercept, slope, r_squared = linear_fit(experimental_values, sigma_values)
    corrected_values = [
        (sigma_value - intercept) / slope for sigma_value in sigma_values
    ]
    raw_residuals = [
        calculated_value - experimental_value
        for calculated_value, experimental_value in zip(
            calculated_values, experimental_values
        )
    ]
    corrected_residuals = [
        corrected_value - experimental_value
        for corrected_value, experimental_value in zip(
            corrected_values, experimental_values
        )
    ]
    max_index = max(
        range(len(raw_residuals)), key=lambda index: abs(raw_residuals[index])
    )
    leave_one_out_residuals: list[float] = []
    for held_out in range(len(observations)):
        train_indices = [index for index in range(len(observations)) if index != held_out]
        train_intercept, train_slope, _ = linear_fit(
            [experimental_values[index] for index in train_indices],
            [sigma_values[index] for index in train_indices],
        )
        corrected = (
            sigma_values[held_out] - train_intercept
        ) / train_slope
        leave_one_out_residuals.append(
            corrected - experimental_values[held_out]
        )
    metrics = {
        "n": len(observations),
        "mae_before_ppm": mean(abs(value) for value in raw_residuals),
        "max_abs_dev_ppm": abs(raw_residuals[max_index]),
        "max_abs_entity": observations[max_index]["environment"],
        "mae_after_ppm": mean(abs(value) for value in corrected_residuals),
        "max_abs_dev_after_ppm": max(abs(value) for value in corrected_residuals),
        "loo_mae_after_ppm": mean(abs(value) for value in leave_one_out_residuals),
    }
    fit = {
        "n": len(observations),
        "a_ppm": intercept,
        "b": slope,
        "r2": r_squared,
    }
    return metrics, fit


def model_specs() -> list[dict[str, object]]:
    return [
        {
            "comparison": "main",
            "model": "B3LYP/def2-TZVP gas",
            "dataset": "main:B3LYP/def2-TZVP:gas",
            "loader": load_main_shifts,
        },
        {
            "comparison": "basis",
            "model": "B3LYP/def2-SVP gas",
            "dataset": "basis:B3LYP/def2-SVP:gas",
            "loader": lambda: load_basis_shifts("def2-SVP"),
        },
        {
            "comparison": "basis",
            "model": "B3LYP/def2-TZVP gas",
            "dataset": "basis:B3LYP/def2-TZVP:gas",
            "loader": lambda: load_basis_shifts("def2-TZVP"),
        },
        {
            "comparison": "basis",
            "model": "B3LYP/pcSseg-2 gas",
            "dataset": "basis:B3LYP/pcSseg-2:gas",
            "loader": lambda: load_basis_shifts("pcSseg-2"),
        },
        {
            "comparison": "functional",
            "model": "B3LYP/def2-TZVP gas",
            "dataset": "functional:B3LYP/def2-TZVP:gas",
            "loader": lambda: load_functional_shifts("B3LYP"),
        },
        {
            "comparison": "functional",
            "model": "PBE0/def2-TZVP gas",
            "dataset": "functional:PBE0/def2-TZVP:gas",
            "loader": lambda: load_functional_shifts("PBE0"),
        },
        {
            "comparison": "functional",
            "model": "TPSSh/def2-TZVP gas",
            "dataset": "functional:TPSSh/def2-TZVP:gas",
            "loader": lambda: load_functional_shifts("TPSSh"),
        },
        {
            "comparison": "solvent",
            "model": "B3LYP/def2-TZVP gas",
            "dataset": "solvent:B3LYP/def2-TZVP:gas",
            "loader": lambda: load_solvent_shifts("gas"),
        },
        {
            "comparison": "solvent",
            "model": "B3LYP/def2-TZVP CPCM(chloroform)",
            "dataset": "solvent:B3LYP/def2-TZVP:CPCM(chloroform)",
            "loader": lambda: load_solvent_shifts("CPCM"),
        },
    ]


def atomic_shift_changes(
    reference: ShiftSet,
    comparison: ShiftSet,
    nucleus: str,
) -> list[tuple[str, float]]:
    atom_ids = range(1, 11) if nucleus == "13C" else range(12, 28)
    prefix = "C" if nucleus == "13C" else "H"
    return [
        (
            f"{prefix}{atom_id}",
            comparison.deltas[(nucleus, atom_id)]
            - reference.deltas[(nucleus, atom_id)],
        )
        for atom_id in atom_ids
    ]


def main() -> None:
    experimental_1h = read_csv(EXPERIMENT / "exp_1H.csv")
    experimental_13c = read_csv(EXPERIMENT / "exp_13C.csv")
    if len(experimental_1h) != 10 or len(experimental_13c) != 10:
        raise ValueError("Expected ten SDBS 1H entries and ten BMRB 13C entries")
    main_shifts = load_main_shifts()
    assignment_1h_rows, peaks_1h = build_hydrogen_assignment(main_shifts, experimental_1h)
    assignment_13c_rows, peaks_13c = build_carbon_assignment(main_shifts, experimental_13c)
    write_csv(
        ANALYSIS / "assignment_1H.csv",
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
        assignment_1h_rows,
    )
    write_csv(
        ANALYSIS / "assignment_13C_stage3.csv",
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
        assignment_13c_rows,
    )

    experimental_1h_by_peak = {row["peak_id"]: row for row in experimental_1h}
    experimental_13c_by_peak = {row["peak_id"]: row for row in experimental_13c}
    mae_rows: list[dict[str, object]] = []
    fit_rows: list[dict[str, object]] = []
    for spec in model_specs():
        shifts = spec["loader"]()
        for nucleus, peaks_by_environment, experimental_by_peak in (
            ("1H", peaks_1h, experimental_1h_by_peak),
            ("13C", peaks_13c, experimental_13c_by_peak),
        ):
            observations = paired_observations(
                shifts,
                nucleus,
                experimental_by_peak,
                peaks_by_environment,
            )
            metrics, fit = calculate_metrics(observations)
            n_note = (
                "n=10 proton environments: seven individual CH/CH2 hydrogens plus "
                "three methyl-group averages (16 H atoms total); F/G overlap and "
                "C8/C9 methyl ambiguity remain explicit."
                if nucleus == "1H"
                else "n=10 carbon atoms; C8/C9 use the fixed tentative pairing "
                "from the preserved Stage 2 table, so neither methyl is uniquely "
                "confirmed."
            )
            mae_rows.append(
                {
                    "nucleus": nucleus,
                    "comparison": spec["comparison"],
                    "dataset": spec["dataset"],
                    "model": spec["model"],
                    "n": metrics["n"],
                    "unit": "ppm",
                    "mae_before_ppm": f"{metrics['mae_before_ppm']:.6f}",
                    "max_abs_dev_ppm": f"{metrics['max_abs_dev_ppm']:.6f}",
                    "max_abs_entity": metrics["max_abs_entity"],
                    "mae_after_ppm": f"{metrics['mae_after_ppm']:.6f}",
                    "max_abs_dev_after_ppm": f"{metrics['max_abs_dev_after_ppm']:.6f}",
                    "loo_mae_after_ppm": f"{metrics['loo_mae_after_ppm']:.6f}",
                    "correction": "sample_in_linear_calibration",
                    "notes": n_note,
                }
            )
            fit_rows.append(
                {
                    "nucleus": nucleus,
                    "comparison": spec["comparison"],
                    "dataset": spec["dataset"],
                    "model": spec["model"],
                    "n": fit["n"],
                    "a_ppm": f"{fit['a_ppm']:.8f}",
                    "b": f"{fit['b']:.8f}",
                    "r2": f"{fit['r2']:.8f}",
                    "units": "a in ppm; b dimensionless",
                    "mae_before_ppm": f"{metrics['mae_before_ppm']:.6f}",
                    "mae_after_ppm": f"{metrics['mae_after_ppm']:.6f}",
                    "loo_mae_after_ppm": f"{metrics['loo_mae_after_ppm']:.6f}",
                    "notes": (
                        "OLS sigma(TMS-matched)=a+b*delta_exp; corrected "
                        "delta=(sigma-a)/b. Sample-in calibration is not an "
                        "independent prediction test. " + n_note
                    ),
                }
            )
    write_csv(
        ANALYSIS / "mae.csv",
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
        mae_rows,
    )
    write_csv(
        ANALYSIS / "linear_fit.csv",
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
        fit_rows,
    )

    main = load_main_shifts()
    contrast_definitions: list[tuple[str, str, ShiftSet, ShiftSet]] = [
        (
            "basis",
            "def2-SVP -> def2-TZVP",
            load_basis_shifts("def2-SVP"),
            load_basis_shifts("def2-TZVP"),
        ),
        (
            "basis",
            "def2-TZVP -> pcSseg-2",
            load_basis_shifts("def2-TZVP"),
            load_basis_shifts("pcSseg-2"),
        ),
        (
            "functional",
            "B3LYP -> PBE0",
            load_functional_shifts("B3LYP"),
            load_functional_shifts("PBE0"),
        ),
        (
            "functional",
            "B3LYP -> TPSSh",
            load_functional_shifts("B3LYP"),
            load_functional_shifts("TPSSh"),
        ),
        (
            "solvent",
            "gas -> CPCM(chloroform)",
            load_solvent_shifts("gas"),
            load_solvent_shifts("CPCM"),
        ),
    ]
    sensitivity_rows: list[dict[str, object]] = []
    for comparison, contrast, reference, compared in contrast_definitions:
        for nucleus in ("13C", "1H"):
            changes = atomic_shift_changes(reference, compared, nucleus)
            max_label, max_change = max(changes, key=lambda item: abs(item[1]))
            n_atoms = len(changes)
            sensitivity_rows.append(
                {
                    "comparison": comparison,
                    "contrast": contrast,
                    "nucleus": nucleus,
                    "n": n_atoms,
                    "unit": "ppm",
                    "mean_abs_change_ppm": f"{mean(abs(value) for _, value in changes):.6f}",
                    "max_abs_change_ppm": f"{abs(max_change):.6f}",
                    "max_change_entity": max_label,
                    "notes": (
                        "Atomic-level matched-nucleus contrast "
                        + (
                            "(all 16 H atoms; no methyl averaging)."
                            if nucleus == "1H"
                            else "(all 10 C atoms)."
                        )
                    ),
                }
            )
    write_csv(
        ANALYSIS / "final_shift_sensitivity.csv",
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
        sensitivity_rows,
    )

    print("Stage 3 tables written:")
    for name in (
        "assignment_1H.csv",
        "assignment_13C_stage3.csv",
        "mae.csv",
        "linear_fit.csv",
        "final_shift_sensitivity.csv",
    ):
        print(f"  {ANALYSIS / name}")


if __name__ == "__main__":
    main()

"""Build the Stage 2C carbon-13 assignment table from experimental and ORCA data."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXP_PATH = ROOT / "03_experiment" / "exp_13C.csv"
CALC_PATH = ROOT / "04_analysis" / "nmr_b3lyp_tzvp.csv"
OUTPUT_PATH = ROOT / "04_analysis" / "assignment_13C.csv"

PROJECT_TO_BMRB = {
    1: "C10",
    2: "C8",
    3: "C6",
    4: "C7",
    5: "C4",
    6: "C5",
    7: "C9",
    10: "C3",
}
AMBIGUOUS_TENTATIVE = {
    8: ("C1", 19.1403),
    9: ("C2", 19.7778),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def descending_ranks(values: dict[int, float]) -> dict[int, int]:
    ordered = sorted(values, key=lambda atom: (-values[atom], atom))
    return {atom: position for position, atom in enumerate(ordered, start=1)}


def main() -> None:
    experimental = {row["peak_id"]: row for row in read_csv(EXP_PATH)}
    calculated = {
        int(row["atom"]): float(row["delta_ppm"])
        for row in read_csv(CALC_PATH)
        if row["element"] == "C"
    }
    if sorted(calculated) != list(range(1, 11)):
        raise RuntimeError("Calculated table does not contain C1-C10")
    if len(experimental) != 10:
        raise RuntimeError(f"Expected 10 experimental 13C shifts, found {len(experimental)}")

    experimental_by_atom: dict[int, float] = {}
    for atom_id, source_atom in PROJECT_TO_BMRB.items():
        key = f"BMRB-{source_atom}"
        if key not in experimental:
            raise RuntimeError(f"Missing experimental row: {key}")
        experimental_by_atom[atom_id] = float(experimental[key]["shift_ppm"])
    for atom_id, (source_atom, value) in AMBIGUOUS_TENTATIVE.items():
        if f"BMRB-{source_atom}" not in experimental:
            raise RuntimeError(f"Missing ambiguous experimental row: BMRB-{source_atom}")
        if abs(float(experimental[f"BMRB-{source_atom}"]["shift_ppm"]) - value) > 1.0e-9:
            raise RuntimeError("Ambiguous trial value differs from exp_13C.csv")
        experimental_by_atom[atom_id] = value

    calc_ranks = descending_ranks(calculated)
    exp_ranks = descending_ranks(experimental_by_atom)
    rows = []
    for atom_id in range(1, 11):
        delta_calc = calculated[atom_id]
        delta_exp = experimental_by_atom[atom_id]
        deviation = delta_calc - delta_exp
        ambiguity_code = 4 if atom_id in AMBIGUOUS_TENTATIVE else 1
        if atom_id in AMBIGUOUS_TENTATIVE:
            source_atom = AMBIGUOUS_TENTATIVE[atom_id][0]
            alternative = (
                AMBIGUOUS_TENTATIVE[9][1]
                if atom_id == 8
                else AMBIGUOUS_TENTATIVE[8][1]
            )
            confidence = "ambiguous_pair"
            rank_note = "tentative mapping follows calculated ordering"
            note = (
                f"BMRB source methyl atoms C1/C2 have ambiguity_code=4; "
                f"tentative BMRB-{source_atom} mapping is not an experimental unique "
                f"assignment; alternative delta_exp={alternative:.4f} ppm gives "
                f"deviation={delta_calc - alternative:.4f} ppm; "
                f"B3LYP/def2-TZVP gas; deviation=delta_calc-delta_exp"
            )
            peak_id = f"BMRB-{source_atom}(or-other-methyl)"
        else:
            source_atom = PROJECT_TO_BMRB[atom_id]
            peak_id = f"BMRB-{source_atom}"
            rank_gap = abs(calc_ranks[atom_id] - exp_ranks[atom_id])
            if rank_gap == 0:
                confidence = "experimentally_unique; calc_rank_agrees"
                rank_note = "calculated and experimental ranks agree"
            elif rank_gap == 1:
                confidence = "experimentally_unique; calc_rank_adjacent_swap"
                rank_note = "calculated and experimental ranks differ by one place"
            else:
                confidence = "experimentally_unique; calc_rank_disagrees"
                rank_note = (
                    f"calculated and experimental ranks differ by {rank_gap} places"
                )
            note = (
                f"BMRB source {source_atom}, ambiguity_code={ambiguity_code}; "
                f"B3LYP/def2-TZVP gas; deviation=delta_calc-delta_exp; "
                f"calc rank {calc_ranks[atom_id]}/10, experimental rank "
                f"{exp_ranks[atom_id]}/10; {rank_note}"
            )
        rows.append(
            [
                peak_id,
                f"C{atom_id}",
                f"{delta_calc:.4f}",
                f"{delta_exp:.4f}",
                f"{deviation:.4f}",
                confidence,
                note,
            ]
        )

    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "peak_id",
                "atom_assignment",
                "delta_calc_ppm",
                "delta_exp_ppm",
                "deviation_ppm",
                "confidence",
                "notes",
            ]
        )
        writer.writerows(rows)
    print(f"Wrote: {OUTPUT_PATH}")
    print("C8/C9 remain explicitly ambiguous; no unique experimental assignment was forced")


if __name__ == "__main__":
    main()

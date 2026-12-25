"""Plot the Stage 2C calculated-versus-experimental carbon-13 shifts."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]
INPUT_PATH = ROOT / "04_analysis" / "assignment_13C.csv"
OUTPUT_PATH = ROOT / "04_analysis" / "plot_13C.png"


def main() -> None:
    with INPUT_PATH.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 10:
        raise RuntimeError(f"Expected 10 13C assignment rows, found {len(rows)}")

    figure, axis = plt.subplots(figsize=(8.2, 7.4))
    unique = [row for row in rows if row["confidence"] != "ambiguous_pair"]
    ambiguous = [row for row in rows if row["confidence"] == "ambiguous_pair"]

    axis.scatter(
        [float(row["delta_exp_ppm"]) for row in unique],
        [float(row["delta_calc_ppm"]) for row in unique],
        s=64,
        color="#1f77b4",
        edgecolor="white",
        linewidth=0.8,
        label="Experimentally unique BMRB assignment",
        zorder=3,
    )
    axis.scatter(
        [float(row["delta_exp_ppm"]) for row in ambiguous],
        [float(row["delta_calc_ppm"]) for row in ambiguous],
        s=76,
        marker="s",
        color="#d95f02",
        edgecolor="white",
        linewidth=0.8,
        label="C8/C9 pair: assignment ambiguous",
        zorder=4,
    )

    low = min(
        min(float(row["delta_exp_ppm"]), float(row["delta_calc_ppm"]))
        for row in rows
    )
    high = max(
        max(float(row["delta_exp_ppm"]), float(row["delta_calc_ppm"]))
        for row in rows
    )
    padding = 4.0
    axis.plot(
        [low - padding, high + padding],
        [low - padding, high + padding],
        linestyle="--",
        linewidth=1.2,
        color="#555555",
        label="delta_calc = delta_exp",
        zorder=1,
    )

    carbon_two = next(row for row in rows if row["atom_assignment"] == "C2")
    axis.annotate(
        "C2",
        (float(carbon_two["delta_exp_ppm"]), float(carbon_two["delta_calc_ppm"])),
        xytext=(-24, -17),
        textcoords="offset points",
        fontsize=9,
    )

    inset = axis.inset_axes((0.10, 0.34, 0.48, 0.43))
    aliphatic = [row for row in rows if row["atom_assignment"] != "C2"]
    inset_unique = [row for row in aliphatic if row["confidence"] != "ambiguous_pair"]
    inset_ambiguous = [row for row in aliphatic if row["confidence"] == "ambiguous_pair"]
    inset.scatter(
        [float(row["delta_exp_ppm"]) for row in inset_unique],
        [float(row["delta_calc_ppm"]) for row in inset_unique],
        s=56,
        color="#1f77b4",
        edgecolor="white",
        linewidth=0.7,
        zorder=3,
    )
    inset.scatter(
        [float(row["delta_exp_ppm"]) for row in inset_ambiguous],
        [float(row["delta_calc_ppm"]) for row in inset_ambiguous],
        s=66,
        marker="s",
        color="#d95f02",
        edgecolor="white",
        linewidth=0.7,
        zorder=4,
    )
    inset.plot([5, 66], [5, 66], linestyle="--", linewidth=1.0, color="#555555")

    offsets = {
        "C1": (5, 5),
        "C3": (5, -12),
        "C4": (-25, 6),
        "C5": (5, 5),
        "C6": (-24, 6),
        "C7": (5, -12),
        "C8": (-22, -14),
        "C9": (5, 5),
        "C10": (5, 5),
    }
    for row in aliphatic:
        atom = row["atom_assignment"]
        inset.annotate(
            atom,
            (float(row["delta_exp_ppm"]), float(row["delta_calc_ppm"])),
            xytext=offsets[atom],
            textcoords="offset points",
            fontsize=7.6,
            color="#222222",
        )

    ambiguous_rows = {row["atom_assignment"]: row for row in ambiguous}
    if set(ambiguous_rows) == {"C8", "C9"}:
        for atom in ("C8", "C9"):
            row = ambiguous_rows[atom]
            alternative = (
                float(ambiguous_rows["C9"]["delta_exp_ppm"])
                if atom == "C8"
                else float(ambiguous_rows["C8"]["delta_exp_ppm"])
            )
            inset.plot(
                [alternative, float(row["delta_exp_ppm"])],
                [float(row["delta_calc_ppm"])] * 2,
                color="#d95f02",
                linewidth=0.9,
                alpha=0.55,
                zorder=2,
            )
        inset.annotate(
            "C8/C9 exchange remains unresolved",
            xy=(19.5, 21.45),
            xytext=(38, 38),
            textcoords="data",
            fontsize=7.6,
            color="#9e3d00",
            arrowprops={"arrowstyle": "->", "color": "#d95f02", "lw": 1.0},
        )
    inset.set_xlim(5, 66)
    inset.set_ylim(5, 66)
    inset.set_aspect("equal", adjustable="box")
    inset.grid(True, color="#e5e5e5", linewidth=0.5)
    inset.tick_params(labelsize=7)
    inset.set_title("Aliphatic region (expanded)", fontsize=8.5)

    axis.set_xlim(low - padding, high + padding)
    axis.set_ylim(low - padding, high + padding)
    axis.set_aspect("equal", adjustable="box")
    axis.set_xlabel("Experimental shift / ppm (BMRB bmse001230, CDCl3, 500 MHz)")
    axis.set_ylabel("Calculated shift / ppm (B3LYP/def2-TZVP, gas phase)")
    axis.set_title("Camphor 13C shifts: calculated versus experimental")
    axis.grid(True, color="#dddddd", linewidth=0.6, alpha=0.7)
    axis.legend(loc="lower right", frameon=True, fontsize=8)
    axis.text(
        0.98,
        0.98,
        "Identity line shown; no regression or empirical correction",
        transform=axis.transAxes,
        ha="right",
        va="top",
        fontsize=8,
        color="#555555",
    )
    figure.tight_layout()
    figure.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight")
    plt.close(figure)
    print(f"Wrote: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()

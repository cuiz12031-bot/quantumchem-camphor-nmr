"""Generate the final Stage 3 comparison figures from the analysis CSV tables."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "04_analysis"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def by_key(rows: list[dict[str, str]], *keys: str) -> dict[tuple[str, ...], dict[str, str]]:
    return {tuple(row[key] for key in keys): row for row in rows}


def style_axis(axis: plt.Axes) -> None:
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.grid(axis="both", color="#d9d9d9", linewidth=0.6, alpha=0.8)
    axis.set_axisbelow(True)


def scatter_comparison(
    *,
    nucleus: str,
    assignment_rows: list[dict[str, str]],
    fit_row: dict[str, str],
    metric_row: dict[str, str],
    output: Path,
    label_points: set[str],
) -> None:
    experimental = [float(row["delta_exp_ppm"]) for row in assignment_rows]
    raw = [float(row["delta_calc_ppm"]) for row in assignment_rows]
    sigma = [float(row["sigma_calc_ppm"]) for row in assignment_rows]
    intercept = float(fit_row["a_ppm"])
    slope = float(fit_row["b"])
    calibrated = [(value - intercept) / slope for value in sigma]
    labels = [row["atom_assignment"] for row in assignment_rows]

    if nucleus == "1H":
        limits = (0.70, 2.48)
        inset_limits = None
    else:
        limits = (-2.0, 238.0)
        inset_limits = (7.5, 68.0)

    figure, axes = plt.subplots(1, 2, figsize=(11.2, 5.2), constrained_layout=True)
    for axis, values, title in zip(
        axes,
        (raw, calibrated),
        ("Direct calculated shifts", "After sample-in linear calibration"),
    ):
        axis.plot(limits, limits, color="#333333", linewidth=1.4, label="Identity line")
        axis.scatter(
            experimental,
            values,
            s=48,
            color="#1f77b4" if title.startswith("Direct") else "#d62728",
            edgecolor="white",
            linewidth=0.6,
            zorder=3,
            label="Carbon atoms" if nucleus == "13C" else "H environments",
        )
        axis.set_xlim(*limits)
        axis.set_ylim(*limits)
        axis.set_aspect("equal", adjustable="box")
        axis.set_xlabel("Experimental $\\delta$ (ppm)")
        axis.set_ylabel("Calculated $\\delta$ (ppm)")
        axis.set_title(title, fontsize=11)
        style_axis(axis)
        for exp_value, calc_value, label in zip(experimental, values, labels):
            if label in label_points:
                if label in {"H13", "C1"}:
                    offset = (-22, -10)
                elif label == "C2":
                    offset = (-18, -10)
                else:
                    offset = (5, 5)
                axis.annotate(
                    label,
                    (exp_value, calc_value),
                    xytext=offset,
                    textcoords="offset points",
                    fontsize=8,
                    color="#222222",
                )
        if inset_limits is not None:
            inset = axis.inset_axes([0.50, 0.09, 0.43, 0.38])
            inset.plot(inset_limits, inset_limits, color="#333333", linewidth=1.0)
            inset.scatter(
                experimental,
                values,
                s=24,
                color="#1f77b4" if title.startswith("Direct") else "#d62728",
                edgecolor="white",
                linewidth=0.4,
                zorder=3,
            )
            inset.set_xlim(*inset_limits)
            inset.set_ylim(*inset_limits)
            inset.set_aspect("equal", adjustable="box")
            inset.tick_params(labelsize=7)
            inset.set_title("Non-carbonyl region", fontsize=8)
            inset.grid(color="#e2e2e2", linewidth=0.4)
        axis.text(
            0.03,
            0.97,
            (
                f"n = {metric_row['n']}\n"
                f"MAE: {float(metric_row['mae_before_ppm']):.3f} ppm\n"
                f"Max |dev.|: {float(metric_row['max_abs_dev_ppm']):.3f} ppm\n"
                "Line: identity"
                if title.startswith("Direct")
                else f"n = {metric_row['n']}\n"
                f"MAE: {float(metric_row['mae_after_ppm']):.3f} ppm\n"
                f"LOO MAE: {float(metric_row['loo_mae_after_ppm']):.3f} ppm\n"
                "Line: identity"
            ),
            transform=axis.transAxes,
            va="top",
            ha="left",
            fontsize=8.5,
            bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "edgecolor": "#cccccc"},
        )
    sample_note = (
        "10 carbon atoms; C8/C9 remains a tentative pair"
        if nucleus == "13C"
        else "10 proton environments: seven single H plus three CH3 averages"
    )
    figure.suptitle(
        f"{nucleus} calculated versus experimental shifts, B3LYP/def2-TZVP gas ({sample_note})",
        fontsize=12,
    )
    figure.savefig(output, dpi=240, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    metrics = read_csv(ANALYSIS / "mae.csv")
    fits = read_csv(ANALYSIS / "linear_fit.csv")
    assignment_1h = read_csv(ANALYSIS / "assignment_1H.csv")
    assignment_13c = read_csv(ANALYSIS / "assignment_13C_stage3.csv")
    metric_by_key = by_key(metrics, "nucleus", "dataset")
    fit_by_key = by_key(fits, "nucleus", "dataset")

    main_dataset = "main:B3LYP/def2-TZVP:gas"
    scatter_comparison(
        nucleus="1H",
        assignment_rows=assignment_1h,
        fit_row=fit_by_key[("1H", main_dataset)],
        metric_row=metric_by_key[("1H", main_dataset)],
        output=ANALYSIS / "final_plot_1H.png",
        label_points={"H12", "H13"},
    )
    scatter_comparison(
        nucleus="13C",
        assignment_rows=assignment_13c,
        fit_row=fit_by_key[("13C", main_dataset)],
        metric_row=metric_by_key[("13C", main_dataset)],
        output=ANALYSIS / "final_plot_13C.png",
        label_points={"C1", "C2", "C7"},
    )

    plot_specs = [
        ("main:B3LYP/def2-TZVP:gas", "B3LYP/TZVP gas (main)", "main"),
        ("basis:B3LYP/def2-SVP:gas", "B3LYP/SVP gas", "basis"),
        ("basis:B3LYP/pcSseg-2:gas", "B3LYP/pcSseg-2 gas", "basis"),
        ("functional:PBE0/def2-TZVP:gas", "PBE0/TZVP gas", "functional"),
        ("functional:TPSSh/def2-TZVP:gas", "TPSSh/TZVP gas", "functional"),
        ("solvent:B3LYP/def2-TZVP:CPCM(chloroform)", "B3LYP/TZVP CPCM", "solvent"),
    ]
    colors = {
        "main": "#4c78a8",
        "basis": "#f58518",
        "functional": "#54a24b",
        "solvent": "#b279a2",
    }
    figure, axes = plt.subplots(2, 1, figsize=(10.5, 8.2), constrained_layout=True)
    for axis, nucleus in zip(axes, ("1H", "13C")):
        labels = [label for _, label, _ in plot_specs]
        raw_values = [
            float(metric_by_key[(nucleus, dataset)]["mae_before_ppm"])
            for dataset, _, _ in plot_specs
        ]
        calibrated_values = [
            float(metric_by_key[(nucleus, dataset)]["mae_after_ppm"])
            for dataset, _, _ in plot_specs
        ]
        y_positions = list(range(len(plot_specs)))
        bar_colors = [colors[kind] for _, _, kind in plot_specs]
        axis.barh(
            [position - 0.18 for position in y_positions],
            raw_values,
            height=0.34,
            color=bar_colors,
            label="Direct MAE",
        )
        axis.barh(
            [position + 0.18 for position in y_positions],
            calibrated_values,
            height=0.34,
            color=bar_colors,
            alpha=0.45,
            hatch="//",
            edgecolor="#444444",
            linewidth=0.5,
            label="Sample-calibrated MAE",
        )
        axis.set_yticks(y_positions, labels)
        axis.invert_yaxis()
        axis.set_xlabel("MAE (ppm)")
        axis.set_title(f"{nucleus}: experimental error before and after sample-in calibration")
        style_axis(axis)
        axis.grid(axis="x")
        axis.grid(axis="y", visible=False)
        for position, (raw, corrected) in enumerate(zip(raw_values, calibrated_values)):
            axis.text(raw + max(raw_values) * 0.012, position - 0.18, f"{raw:.3f}", va="center", fontsize=8)
            axis.text(
                corrected + max(raw_values) * 0.012,
                position + 0.18,
                f"{corrected:.3f}",
                va="center",
                fontsize=8,
            )
    handles = [
        Patch(facecolor=colors[key], label=label)
        for key, label in (
            ("main", "Main result"),
            ("basis", "Basis comparison"),
            ("functional", "Functional comparison"),
            ("solvent", "Solvent comparison"),
        )
    ]
    handles.extend(
        [
            Patch(facecolor="#777777", label="Direct"),
            Patch(facecolor="#cccccc", hatch="//", edgecolor="#444444", label="Calibrated"),
        ]
    )
    axes[0].legend(
        handles=handles,
        loc="center left",
        bbox_to_anchor=(1.01, 0.5),
        borderaxespad=0,
        frameon=False,
        fontsize=8,
        ncol=1,
    )
    figure.suptitle(
        "Model comparison against experiment (n = 10 per nucleus; calibration is sample-in)",
        fontsize=12,
    )
    figure.savefig(ANALYSIS / "final_comparison_mae.png", dpi=240, bbox_inches="tight")
    plt.close(figure)

    sensitivity = read_csv(ANALYSIS / "final_shift_sensitivity.csv")
    order = [
        "def2-SVP -> def2-TZVP",
        "def2-TZVP -> pcSseg-2",
        "B3LYP -> PBE0",
        "B3LYP -> TPSSh",
        "gas -> CPCM(chloroform)",
    ]
    category_colors = {
        "basis": "#f58518",
        "functional": "#54a24b",
        "solvent": "#b279a2",
    }
    figure, axes = plt.subplots(1, 2, figsize=(11.3, 4.8), constrained_layout=True)
    for axis, nucleus in zip(axes, ("1H", "13C")):
        subset = [row for row in sensitivity if row["nucleus"] == nucleus]
        lookup = {row["contrast"]: row for row in subset}
        means = [float(lookup[contrast]["mean_abs_change_ppm"]) for contrast in order]
        maxima = [float(lookup[contrast]["max_abs_change_ppm"]) for contrast in order]
        ns = [int(lookup[contrast]["n"]) for contrast in order]
        categories = [lookup[contrast]["comparison"] for contrast in order]
        x_positions = list(range(len(order)))
        axis.bar(
            x_positions,
            means,
            color=[category_colors[category] for category in categories],
            width=0.68,
            label="Mean absolute change",
        )
        axis.scatter(x_positions, maxima, marker="D", color="#222222", s=32, zorder=3, label="Maximum absolute change")
        for x_value, mean_value, max_value, n_value in zip(x_positions, means, maxima, ns):
            axis.text(
                x_value,
                max(maxima) * 1.04,
                f"mean {mean_value:.3f}\nmax {max_value:.3f}\nn={n_value}",
                ha="center",
                va="bottom",
                fontsize=7.5,
            )
        axis.set_xticks(
            x_positions,
            ["SVP→TZVP", "TZVP→pcSseg-2", "B3LYP→PBE0", "B3LYP→TPSSh", "gas→CPCM"],
            rotation=25,
            ha="right",
        )
        axis.set_ylabel("Absolute $\\delta$ change (ppm)")
        axis.set_title(f"{nucleus}: matched-nucleus method effects")
        axis.set_ylim(0, max(maxima) * 1.33)
        style_axis(axis)
        axis.grid(axis="x", visible=False)
        axis.legend(loc="upper left", frameon=False, fontsize=8)
    figure.suptitle(
        "Method, basis, functional, and solvent sensitivity (13C n=10 atoms; 1H n=16 atoms)",
        fontsize=12,
    )
    figure.savefig(ANALYSIS / "final_shift_sensitivity.png", dpi=240, bbox_inches="tight")
    plt.close(figure)

    print("Wrote:")
    for name in (
        "final_plot_1H.png",
        "final_plot_13C.png",
        "final_comparison_mae.png",
        "final_shift_sensitivity.png",
    ):
        print(f"  {ANALYSIS / name}")


if __name__ == "__main__":
    main()

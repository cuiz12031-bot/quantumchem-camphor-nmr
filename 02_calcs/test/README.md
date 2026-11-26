# Cheapest full-pipeline test

This folder contains the smallest complete test that exercises every step of
the workflow before production calculations begin.

## Required content

- One ORCA input for a short optimization.
- One ORCA input for a frequency calculation.
- One ORCA input for a GIAO NMR calculation.
- A `timing.md` file with wall-clock time, CPU/GPU resources, ORCA version, and
  any failure.
- A selected output excerpt showing normal termination.

## Acceptance

- The complete chain runs without manual repair.
- Output files are readable by the analysis script.
- The estimated production time is recorded before launching expensive runs.

Do not place full `*.out`, `*.gbw`, or `*.densities` files in Git.

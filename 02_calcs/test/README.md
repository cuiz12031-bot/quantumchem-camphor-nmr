# Cheapest full-pipeline test

This folder contains the smallest complete test that exercises every step of
the workflow before production calculations begin.

## Completed test

The 2026-12-05 water test passed. The final, clean job set is stored under
`jobs/`; full outputs are in the external directory recorded in
`../EXTERNAL_DATA.md`. See `timing.md` for commands, version evidence, basis
checks, GIAO evidence, and wall times.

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

# B3LYP-D3/def2-SVP optimization and frequencies

**Owner:** Cui Zhihao  
**Stage:** 1

## Completed run

The 2026-12-05 production run passed. Optimization final energy is
`-465.332244144257 Ha`; the frequency job reports 81 modes and zero imaginary
frequencies. See `summary.md`, `frequencies.csv`, and `jobs/` for inputs,
selected outputs, commands, and metadata.

## Expected files

- `camphor_opt.inp` — geometry optimization input.
- `camphor_freq.inp` — frequency input using the optimized geometry.
- `commands.md` — exact commands and ORCA version.
- `summary.md` — final energy, convergence, frequencies, and timing.
- Small selected output excerpts in `../selected_outputs/`.

## Acceptance

- ORCA terminated normally.
- The optimization reached a stationary point.
- The frequency calculation has zero imaginary frequencies.
- The optimized geometry is copied to `01_structure/camphor_opt.xyz`.

If an imaginary frequency appears, fix the geometry and save a new version.
Do not continue to NMR production with an invalid structure.

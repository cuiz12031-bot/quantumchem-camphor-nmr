# B3LYP-D3/def2-SVP optimization and frequencies

**Owner:** Cui Zhihao  
**Stage:** 1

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

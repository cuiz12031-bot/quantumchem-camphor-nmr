# ORCA/ASE templates

`orca_job.inp.tmpl` is the single-input template used by
`02_calcs/scripts/orca_runner.py`. The runner reads a standard XYZ file with
ASE, writes the coordinate file into the job directory, renders the template,
and executes ORCA in that directory.

## Keyword patterns

| Purpose | Simple keywords |
|---|---|
| Optimization and frequencies | `B3LYP D3 def2-SVP Opt Freq` |
| GIAO NMR | `B3LYP <basis> NMR` |

The production bases are `def2-SVP`, `def2-TZVP`, and `pcSseg-2`. The exact
keywords and software interpretation are recorded from the actual ORCA output,
not inferred from the template.

## Resource blocks

- `%pal nprocs N end` sets the requested MPI processes.
- `%maxcore M` sets memory per process in MB.

Every job keeps its input, geometry, `.out`, `.err`, exact command, and timing
metadata in the calculation directory. Full `.out` files remain outside Git.

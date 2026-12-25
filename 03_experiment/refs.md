# Literature and benchmark notes / Литература

**Nominal task owner:** Liu Yixiang (assignment unchanged)
**Actual preparation:** Cui Zhihao, 2026-12-17, independent local execution
**Submission status:** Prepared locally; no contact, email, chat, or submission from
Liu Yixiang occurred in this round.

## SDBS records

| Spectrum | SDBS record | Official link | Solvent | Frequency recorded | Access date |
|---|---|---|---|---|---|
| 1H | SDBS No. 4329 | <https://sdbs.db.aist.go.jp/sdbs/cgi-bin/direct_frame_disp.cgi?sdbsno=4329> | CDCl3 | 90 MHz spectrum; 89.56 MHz; assigned table obtained at 400 MHz | 2026-12-17 |
| 13C | SDBS No. 4329 | <https://sdbs.db.aist.go.jp/sdbs/cgi-bin/direct_frame_disp.cgi?sdbsno=4329> | CDCl3 | Not transcribed | 2026-12-17 |

The official SDBS endpoint timed out from this computer and through the local
browser on 2026-12-17. The factual 1H table was therefore transcribed from the
accessible ChemicalBook mirror of the SDBS record:
<https://www.chemicalbook.com/SpectrumEN_464-49-3_1HNMR.htm>. The mirror
identifies D-camphor, CAS 464-49-3, and reproduces the SDBS 1H details:

- `90 MHz in CDCl3`, instrument frequency `89.56 MHz`;
- `0.042 g : 0.5 ml CDCl3`, sample named `(+)-camphor`;
- assigned entries A, B, C, D, E, F, G, J, K, and L;
- the statement `THE SHIFT VALUES WERE OBTAINED AT 400MHZ`;
- a 28-row `Hz ppm Int.` listing at the 90 MHz spectrum frequency.

`exp_1H.csv` preserves the ten assigned SDBS entries, including the missing H/I
labels and F/G at the same rounded 1.37 ppm. `sdbs_1H_raw_peaks.csv` preserves
the 28-row Hz/ppm/intensity listing. SDBS does not provide multiplicity or
integration columns in this record, so those fields are explicitly
`not_reported`; no splitting or proton count was inferred.

The ChemicalBook mirror of the 13C record is
<https://www.chemicalbook.com/SpectrumEN_464-49-3_13CNMR.htm>. On the access
date it contained the SDBS/original code `CDS-03-367` as an image but no
numeric peak table. No peak positions were digitized or guessed from the image,
and no SDBS 13C number is placed in `exp_13C.csv`.

## Quantitative experimental source used for 13C

| Short name | Full citation or DOI | Used for | Notes |
|---|---|---|---|
| BMRB bmse001230 | National Magnetic Resonance Facility at Madison, entry `bmse001230`, DOI <https://doi.org/10.13018/BMSE001230>; <https://bmrb.io/metabolomics/mol_summary/show_data.php?id=bmse001230&whichTab=1> | The ten numerical 13C shifts in `exp_13C.csv` | 100 mM in Chloroform-d, TMS internal reference, 298 K, Bruker Avance III, 500 MHz; (1R,4R)-camphor, CAS 464-49-3 |

The assigned shifts and ambiguity codes were read from the BMRB NMR-STAR file
`bmse001230.str`, not from a secondary rounded table. BMRB assigns ambiguity
code 1 to eight carbon sites and code 4 to the C1/C2 methyl pair. Its connectivity
maps that pair to project C8/C9, so the experiment does not uniquely select C8
versus C9. The individual hydrogen ambiguity sets were not used to create a
Stage 3 assignment.

NP-MRD entry `NP0331949` was checked as an independent CDCl3 13C record:
<https://np-mrd.org/natural_products/5590/external_spectrum_view>. Its displayed
conditions are 201 MHz (the nmrML/view records 202 MHz), CDCl3, 300 K. This
processed spectrum was not merged into `exp_13C.csv`; the BMRB assigned shifts
remain the single quantitative 13C dataset used in Stage 2C.

## Papers and database guides

| Short name | Full citation or DOI | Used for | Notes |
|---|---|---|---|
| Toomsalu and Burk 2015 | Eve Toomsalu and Peeter Burk, “Critical test of some computational methods for prediction of NMR 1H and 13C chemical shifts,” *Journal of Molecular Modeling* **21**, article 224 (2015), DOI <https://doi.org/10.1007/s00894-015-2787-x> | Benchmark context and terminology | The indexed abstract reports tested GIAO, CSGT, and IGAIM methods. Its best tested 13C MAE is 1.66 ppm (PBE0/aug-cc-pVDZ; CSGT/IGAIM family), and its best tested 1H MAE is 0.28 ppm (several hybrid functionals with cc-pVTZ; CSGT/IGAIM family). These are literature benchmark results, not this project's values; the production protocol here remains the frozen GIAO baseline. |
| Willoughby, Jansma, and Hoye 2014 | Patrick H. Willoughby, Matthew J. Jansma, and Thomas R. Hoye, “A guide to small-molecule structure assignment through computation of (1H and 13C) NMR chemical shifts,” *Nature Protocols* **9**, 643–660 (2014), DOI <https://doi.org/10.1038/nprot.2014.042> | Methodological guide | Describes GIAO DFT shielding calculations, TMS referencing, conformer treatment, and assignment workflow. It is a protocol rather than a single-protocol numerical MAE benchmark. |

## Reliability notes

- SDBS names the sample `(+)-camphor`; BMRB identifies
  (1R,4R)-1,7,7-trimethylbicyclo[2.2.1]heptan-2-one, CAS 464-49-3. Both are
  consistent with the project stereoisomer.
- The SDBS 1H record contains two frequencies for different operations: the
  spectrum itself is 90 MHz (89.56 MHz), while the assigned table says its
  shifts were obtained at 400 MHz. `exp_1H.csv` retains the spectrum frequency
  in `frequency_MHz` and records the 400 MHz statement in every relevant note.
- SDBS does not report 1H multiplicity or integration in this record. Those
  values must not be invented during Stage 2.
- SDBS 1H and BMRB use different frequencies and reporting precision. They are
  not averaged or combined. BMRB also contains 1H assignments, but its values
  are not silently substituted into the SDBS-based `exp_1H.csv`.
- BMRB C1/C2 and their attached H12–H17 carry ambiguity codes; any later
  assignment must preserve that uncertainty even if a calculated ranking
  appears to choose one ordering.
- No copyrighted spectrum image or PDF was copied into the repository.

## Copyright rule

Only links, citations, conditions, and manually transcribed numeric peak tables
are stored. The repository contains no SDBS, ChemicalBook, BMRB, or NP-MRD image.

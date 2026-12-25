# Stage 2C: Experimental and calculated 13C shifts

**Prepared by:** Cui Zhihao, 2026-12-17, independently on this computer
**Nominal task owner:** Liu Yixiang (assignment unchanged)
**Scope:** Stage 2C only. This section does not present the final 1H assignment,
regression correction, MAE comparison, or final report.

## Experimental source

The SDBS record for (+)-camphor is SDBS No. 4329. Its 1H spectrum and the
corresponding raw 90 MHz peak listing are preserved as links and numeric tables
in `03_experiment/`. The official SDBS server timed out on 2026-12-17. A
ChemicalBook mirror provided the tabulated SDBS 1H entries, but its 13C page
contained only an image (code `CDS-03-367`), without a reliable numeric peak
table. No positions were read or guessed from that image.

The quantitative 13C dataset therefore comes from BMRB entry `bmse001230`, DOI
`10.13018/BMSE001230`. The entry identifies (1R,4R)-camphor, CAS 464-49-3, and
reports 100 mM in Chloroform-d, with TMS as the internal reference, at 298 K on
a 500 MHz Bruker Avance III spectrometer. The ten sigma-independent chemical
shifts and their ambiguity codes were taken from the BMRB NMR-STAR file. The
SDBS 13C image and BMRB values were not merged or averaged.

BMRB uses its own atom labels. A connectivity comparison maps BMRB C1/C2 to the
project's gem-dimethyl pair C8/C9, but cannot distinguish the two atoms. BMRB
also assigns ambiguity code 4 to that pair. The other eight carbon assignments
have ambiguity code 1 in the BMRB record. `03_experiment/numbering_check.md`
contains the full map.

## Calculation and reference

The primary comparison uses the fixed Stage 1 production model:
B3LYP/def2-TZVP GIAO NMR in the gas phase. The camphor geometry is the validated
minimum in `01_structure/camphor_opt.xyz`. TMS is evaluated with the same
functional and basis on the fixed TMS geometry, giving mean shieldings of
181.575750 ppm for 13C and 31.595000 ppm for 1H. Every carbon shift follows

```text
delta(13C) = mean[sigma(13C, TMS)] - sigma(13C, camphor).
```

Stage 2B adds independent PBE0/def2-TZVP, TPSSh/def2-TZVP and
B3LYP/def2-TZVP/CPCM(chloroform) datasets, each with its own matched TMS. Those
datasets are retained for the later method and solvent comparison. The
assignment table below does not select whichever functional happens to give
the smallest numerical error.

## 13C assignments and comparison

`sigma`, `delta_calc`, and `delta_exp` are in ppm. Deviation is
`delta_calc - delta_exp`. “Experimental uniqueness” describes the BMRB source
assignment, not a claim that the DFT calculation independently confirms it.
“Calculation ordering” compares the rank of the calculated shift with the rank
of the experimentally assigned shift.

| Atom | Sigma | Delta calc. | Delta exp. | Deviation | Experimental uniqueness | Calculation ordering |
|---|---:|---:|---:|---:|---|---|
| C1 | 119.0940 | 62.4818 | 46.7954 | +15.6864 | BMRB unique, code 1 | Adjacent rank swap with C7; calculation much too high |
| C2 | -42.3100 | 223.8858 | 219.8218 | +4.0640 | BMRB unique, code 1 | Carbonyl ranks first in both datasets |
| C3 | 134.8000 | 46.7757 | 43.2936 | +3.4821 | BMRB unique, code 1 | Adjacent rank swap with C4 |
| C4 | 132.8660 | 48.7097 | 43.0116 | +5.6981 | BMRB unique, code 1 | Adjacent rank swap with C3 |
| C5 | 150.7510 | 30.8247 | 27.0316 | +3.7931 | BMRB unique, code 1 | Rank agrees |
| C6 | 147.6110 | 33.9648 | 29.8916 | +4.0732 | BMRB unique, code 1 | Rank agrees |
| C7 | 129.4230 | 52.1527 | 57.7090 | -5.5563 | BMRB unique, code 1 | Adjacent rank swap with C1; calculation too low |
| C8 | 160.6080 | 20.9677 | 19.1403 | +1.8274 | Ambiguous with C9, code 4 | Tentative order only; experiment does not choose C8/C9 |
| C9 | 159.7510 | 21.8247 | 19.7778 | +2.0469 | Ambiguous with C8, code 4 | Tentative order only; experiment does not choose C9/C8 |
| C10 | 170.1420 | 11.4338 | 9.2534 | +2.1804 | BMRB unique, code 1 | Rank agrees |

The full precision and provenance are in `04_analysis/assignment_13C.csv`.
`04_analysis/plot_13C.png` shows the same ten points against the identity line;
it contains no fitted slope, intercept, empirical correction, or Stage 3 error
summary.

### What the comparison supports

- Carbonyl C2 is calculated at 223.8858 ppm and experimentally reported at
  219.8218 ppm. It is the most distinctive signal and the carbonyl structural
  assignment is unambiguous.
- C5, C6, and C10 reproduce the experimental rank. C2 is also rank-correct.
  These statements describe numerical agreement; the experimental uniqueness
  still comes from the BMRB connectivity and assigned-shift record.
- C3/C4 and C1/C7 exchange adjacent positions in the calculated ordering. A
  purely rank-based assignment from this calculation would therefore reverse
  each pair. The assignment table keeps the BMRB structural assignment and
  reports the mismatch rather than changing labels to improve the plot.
- C1 has a particularly large positive deviation (+15.6864 ppm), while C7 has
  a -5.5563 ppm deviation. The calculation treats these two saturated
  quaternary/bridge environments less accurately than the methylene and methyl
  sites. The PBE0, TPSSh, and CPCM datasets retained separately show the same
  difficult C1/C7 behavior and are not hidden by an empirical shift.
- The two methyl signals at 19.1403 and 19.7778 ppm belong to C8/C9 as a pair.
  The tentative rows in `assignment_13C.csv` follow the calculated ordering
  only to make a numerical table possible; they are not an experimental unique
  assignment. Either exchange changes a deviation by at most about 0.64 ppm
  for the two tentative choices recorded in the table.

## Limits of the conclusion

1. A computed numerical match is not proof of a unique experimental
   assignment. C8 and C9 remain experimentally ambiguous and must stay marked
   as a pair.
2. The BMRB record itself supplies the ambiguity codes. The raw BMRB spectra
   were not reprocessed in this stage.
3. Only one fixed conformer is considered; no conformational averaging,
   rovibrational correction, explicit solvent, or empirical linear correction is
   applied here.
4. The Stage 1 basis check found that 13C is not fully basis-converged at
   def2-TZVP, especially at C2. This stage keeps the fixed production basis and
   records that limitation rather than changing the method.
5. The SDBS 13C peak table could not be obtained from the official server on
   the access date. The BMRB CDCl3 dataset is therefore the single quantitative
   13C source; no values from the SDBS image or the NP-MRD processed spectrum
   were mixed into it.

Within these limits, the defensible Stage 2C conclusion is: the calculation
supports the distinctive carbonyl and several aliphatic assignments, but it
does **not** uniquely recover every signal by itself. C8/C9 are experimentally
ambiguous, and the adjacent-order reversals for C1/C7 and C3/C4 preclude an
unqualified claim of unique assignment from calculated shifts alone.

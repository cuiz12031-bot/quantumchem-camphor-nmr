# Atom-numbering check / Проверка нумерации

**Nominal task owner:** Liu Yixiang (assignment unchanged)
**Actual preparation:** Cui Zhihao, 2026-12-17, independent local execution
**Submission status:** Prepared locally; this is not a Liu Yixiang submission.

## Sources compared

| Source | Numbering convention | Figure or file | Notes |
|---|---|---|---|
| Project structure | IUPAC camphor skeleton C1–C10, O11, H12–H27 | `01_structure/camphor_numbered.png`, `atom_mapping.csv`, `structure_notes.md` | C1 = methyl-bearing bridgehead; C2 = carbonyl; C4 = other bridgehead; C7 = gem-dimethyl-bearing bridge carbon |
| SDBS 1H, record 4329 | Peak letters A–G, J–L only | `03_experiment/exp_1H.csv` | SDBS supplies no carbon-number mapping and no 2D connectivity in the record used here |
| BMRB bmse001230 | Component atom names C1–C10, O11, H12–H27 | `03_experiment/exp_13C.csv`, `refs.md` | Connectivity and ambiguity codes come from the BMRB NMR-STAR file; these labels are not automatically the project's IUPAC labels |

## Carbon mapping

The BMRB component connectivity was compared with the project connectivity. The
graph has one automorphism that exchanges the two methyl carbons BMRB C1/C2.
BMRB also gives that pair ambiguity code 4, so the mapping to project C8/C9
remains intentionally non-unique.

| Project atom | Element | Project role | SDBS label | BMRB source label | Confidence | Notes |
|---|---|---|---|---|---|---|
| C1 | C | methyl-bearing bridgehead adjacent to carbonyl | not stated | C10 | mapped, BMRB code 1 | Neighbors map to project C2, C6, C7, C10 |
| C2 | C | carbonyl carbon | not stated | C8 | mapped, BMRB code 1 | Carbonyl O maps to O11 |
| C3 | C | methylene adjacent to carbonyl | not stated | C6 | mapped, BMRB code 1 | Between project C2 and C4 |
| C4 | C | bridgehead bearing H | not stated | C7 | mapped, BMRB code 1 | Neighbors map to C3, C5, C7 |
| C5 | C | methylene adjacent to C4 | not stated | C4 | mapped, BMRB code 1 | Between project C4 and C6 |
| C6 | C | methylene adjacent to C1 | not stated | C5 | mapped, BMRB code 1 | Between project C1 and C5 |
| C7 | C | quaternary bridge with gem-dimethyl | not stated | C9 | mapped, BMRB code 1 | Neighbors map to C1, C4, C8, C9 |
| C8 | C | methyl on C7 | not stated | C1 or C2 | ambiguous pair, BMRB code 4 | BMRB connectivity cannot distinguish C8 from C9 |
| C9 | C | methyl on C7 | not stated | C2 or C1 | ambiguous pair, BMRB code 4 | BMRB connectivity cannot distinguish C9 from C8 |
| C10 | C | methyl on C1 | not stated | C3 | mapped, BMRB code 1 | Only methyl attached to BMRB C10/project C1 |

SDBS peak letters are 1H signal labels, not atom numbers. Mapping those letters
to individual project hydrogens is a Stage 3 assignment task and is not done
here.

## Hydrogen parent mapping

BMRB hydrogen labels can be related to project hydrogen groups through their
attached carbon. Several BMRB hydrogen pairs or methyl groups are explicitly
ambiguous.

| Project group | Project H atoms | BMRB source H labels | BMRB status | Notes |
|---|---|---|---|---|
| C3 | H12, H13 | H25, H26 | ambiguity pair, code 2 | Two CH2 protons may exchange within the pair |
| C4 | H14 | H27 | ambiguity code 1 | One C–H |
| C5 | H15, H16 | H21, H22 | ambiguity pair, code 2 | Two CH2 protons may exchange within the pair |
| C6 | H17, H18 | H23, H24 | ambiguity pair, code 2 | Two CH2 protons may exchange within the pair |
| C8 or C9 | H19–H21 or H22–H24 | H12–H14 or H15–H17 | ambiguity code 4 | Whole methyl-group exchange is unresolved |
| C9 or C8 | H22–H24 or H19–H21 | H15–H17 or H12–H14 | ambiguity code 4 | Whole methyl-group exchange is unresolved |
| C10 | H25–H27 | H18–H20 | ambiguity code 1 | Methyl protons share one reported shift |

## Ambiguous positions

- Project **C8 and C9** are the only ambiguous carbon pair. The BMRB graph can
  exchange them, and BMRB labels both source atoms with ambiguity code 4.
- Three BMRB methylene pairs allow exchange of the two hydrogens within the
  pair. This does not change the parent-carbon mapping but prevents an
  experiment-only stereospecific H assignment.
- The two gem-dimethyl methyl groups are diastereotopic in the fixed chiral
  project structure and must remain separate calculation atom IDs C8 and C9.

## Conclusion

The project numbering can be mapped to the BMRB carbon connectivity without
ambiguity for C1–C7 and C10. C8/C9 cannot be uniquely mapped from the
experimental assignment and must be reported as an ambiguous pair. SDBS does
not provide an atom-numbering map for the 1H record and therefore cannot resolve
that pair.

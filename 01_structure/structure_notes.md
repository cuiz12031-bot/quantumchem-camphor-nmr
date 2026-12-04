# Structure notes / Примечания к структуре

**Owner:** Cui Zhihao  
**Date:** 2026-12-05  
**Status:** 1.1 complete; DFT optimization and frequencies complete

## Identity

- Name: camphor
- Formula: C10H16O
- Stereoisomer: natural (1R,4R)-(+)-camphor
- PubChem CID: 159055 (D-camphor)
- PubChem IUPAC name: (1R,4R)-1,7,7-trimethylbicyclo[2.2.1]heptan-2-one
- Isomeric SMILES: `C[C@@]12CC[C@@H](C1(C)C)CC2=O`
- InChIKey: `DSSYKIVIOFKYAU-XCBNKYQSSA-N`
- Charge: 0
- Multiplicity: 1
- Conformers considered: one

## Sources

- Initial stereochemistry: PubChem CID 159055, queried 2026-12-05:
  <https://pubchem.ncbi.nlm.nih.gov/compound/159055>
- Initial 3D coordinates: RDKit ETKDGv3, random seed `20261205`, followed by
  MMFF94 optimization. The structure was built locally from the PubChem
  isomeric SMILES; no PubChem 3D conformer file was used.
- Generator: `01_structure/build_camphor_structure.py`
- RDKit version used: 2026.09.3

The PubChem record reports `DefinedAtomStereoCount = 2` and
`UndefinedAtomStereoCount = 0`. RDKit parsed the SMILES as C10H16O and assigned
CIP labels `R` at both atom 1 and atom 4. The same CIP labels were recovered
from the embedded 3D geometry with `AssignStereochemistryFrom3D`.

## Geometry checks

- [x] All 27 atoms are present: C10 H16 O11.
- [x] The carbonyl carbon C2 and oxygen O11 are connected by a double bond;
  the MMFF94 initial C2=O11 distance is 1.2211 A.
- [x] The bridgehead stereochemistry is (1R,4R), confirmed by RDKit CIP labels.
- [x] No atoms overlap; the minimum nonbonded distance is 1.7520 A.
- [x] The structure is a neutral singlet.
- [x] The initial XYZ file is standard format and parses with ASE 3.29.0.

The distances above describe the initial MMFF94 geometry. After the B3LYP-D3(BJ)/
def2-SVP optimization, C2=O11 is 1.2060 A, C1-C2 is 1.5344 A, and C1-C7 is
1.5679 A. RDKit bond perception on the optimized 3D geometry again gives C1=R
and C4=R. The coordinate RMSD from the initial structure is 0.0521 A.

## Atom numbering

The numbering follows the IUPAC camphor skeleton:

| Atom | Element | Position / role | Connected heavy atoms |
|---|---|---|---|
| C1 | C | 1,7,7-trimethyl bridgehead; CIP R | C2, C6, C7, C10 |
| C2 | C | carbonyl carbon | C1, C3, O11 |
| C3 | C | methylene adjacent to carbonyl | C2, C4 |
| C4 | C | other bridgehead; CIP R | C3, C5, C7 |
| C5 | C | methylene adjacent to C4 | C4, C6 |
| C6 | C | methylene adjacent to C1 | C1, C5 |
| C7 | C | one-carbon bridge with gem-dimethyl | C1, C4, C8, C9 |
| C8 | C | methyl on C7 | C7 |
| C9 | C | methyl on C7 | C7 |
| C10 | C | methyl on C1 | C1 |
| O11 | O | carbonyl oxygen | C2 |

Hydrogen numbering is fixed by attached carbon:

| Parent | Hydrogen IDs | Count |
|---|---|---:|
| C3 | H12, H13 | 2 |
| C4 | H14 | 1 |
| C5 | H15, H16 | 2 |
| C6 | H17, H18 | 2 |
| C8 | H19, H20, H21 | 3 |
| C9 | H22, H23, H24 | 3 |
| C10 | H25, H26, H27 | 3 |

Within each carbon, hydrogen IDs increase with the initial x, then y, then z
coordinate. The ORCA atom order is exactly the same as this numbering:
C1-C10, O11, H12-H27. The full machine-readable mapping, including the RDKit
source indices, is in `01_structure/atom_mapping.csv`.

The C8 and C9 methyl groups and the three individual methyl hydrogens are kept
as separate atom IDs in the raw shielding table. Any later equivalence
averageing must be recorded explicitly in the analysis stage.

## Files

| Purpose | Path |
|---|---|
| Initial 3D structure | `01_structure/camphor.xyz` |
| Atom-number and source mapping | `01_structure/atom_mapping.csv` |
| Numbered structure figure | `01_structure/camphor_numbered.png` |
| Reproducible generator | `01_structure/build_camphor_structure.py` |
| DFT-optimized geometry | `01_structure/camphor_opt.xyz` |

## Method and result

- Optimization level: B3LYP-D3/def2-SVP
- Final energy: -465.332244144257 Ha (optimization)
- Number of imaginary frequencies: 0 (81 modes, six near-zero)
- Lowest real frequency: 107.95 cm^-1
- Optimized geometry file: `01_structure/camphor_opt.xyz`
- Frequency summary: `02_calcs/b3lyp_opt_freq/summary.md`
- Corresponding ORCA output: external path recorded in `02_calcs/EXTERNAL_DATA.md`

## Change history

| Version | Date | Change | Reason |
|---|---|---|---|
| v1 | 2026-12-05 | Initial PubChem-stereochemistry build, atom mapping, and numbered figure | Task 1.1 |
| v2 | 2026-12-05 | Added DFT-optimized geometry, energy, and frequency checks | Task 1.3 |

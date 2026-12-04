"""Build the Stage 1 camphor structure and atom-numbering artefacts.

Source stereochemistry: PubChem CID 159055 (D-camphor, natural
(1R,4R)-(+)-camphor), isomeric SMILES
C[C@@]12CC[C@@H](C1(C)C)CC2=O, InChIKey
DSSYKIVIOFKYAU-XCBNKYQSSA-N.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors, rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D
from rdkit.Geometry import Point3D


ROOT = Path(__file__).resolve().parent
SMILES = "C[C@@]12CC[C@@H](C1(C)C)CC2=O"
PUBCHEM_CID = 159055
PUBCHEM_INCHIKEY = "DSSYKIVIOFKYAU-XCBNKYQSSA-N"

STANDARD_HEAVY_ATOMS = {
    0: (10, "C10", "methyl on C1"),
    1: (1, "C1", "bridgehead, CIP R, methyl-bearing"),
    2: (6, "C6", "methylene adjacent to C1"),
    3: (5, "C5", "methylene adjacent to C4"),
    4: (4, "C4", "bridgehead, CIP R, one H"),
    5: (7, "C7", "quaternary bridge with gem-dimethyl"),
    6: (8, "C8", "methyl on C7"),
    7: (9, "C9", "methyl on C7"),
    8: (3, "C3", "methylene adjacent to carbonyl"),
    9: (2, "C2", "carbonyl carbon"),
    10: (11, "O11", "carbonyl oxygen"),
}

HYDROGEN_PARENT_ORDER = {
    3: "C3",
    4: "C4",
    5: "C5",
    6: "C6",
    8: "C8",
    9: "C9",
    10: "C10",
}


def main() -> None:
    molecule = Chem.MolFromSmiles(SMILES)
    if molecule is None:
        raise RuntimeError("RDKit could not parse the PubChem isomeric SMILES")

    Chem.AssignStereochemistry(molecule, cleanIt=True, force=True)
    formula = rdMolDescriptors.CalcMolFormula(molecule)
    inchi_key = Chem.MolToInchiKey(molecule)
    stereocenters = Chem.FindMolChiralCenters(
        molecule, includeUnassigned=True, useLegacyImplementation=False
    )
    if formula != "C10H16O":
        raise RuntimeError(f"Unexpected formula: {formula}")
    if inchi_key != PUBCHEM_INCHIKEY:
        raise RuntimeError(f"Unexpected InChIKey: {inchi_key}")
    if sorted(stereocenters) != [(1, "R"), (4, "R")]:
        raise RuntimeError(f"Unexpected stereocenters: {stereocenters}")

    molecule_with_h = Chem.AddHs(molecule)
    parameters = AllChem.ETKDGv3()
    parameters.randomSeed = 20261205
    parameters.useSmallRingTorsions = True
    if AllChem.EmbedMolecule(molecule_with_h, parameters) != 0:
        raise RuntimeError("RDKit 3D embedding failed")
    if AllChem.MMFFOptimizeMolecule(
        molecule_with_h, mmffVariant="MMFF94", maxIters=2000
    ) != 0:
        raise RuntimeError("RDKit MMFF94 optimisation did not converge")

    Chem.AssignStereochemistryFrom3D(molecule_with_h)
    embedded_stereocenters = Chem.FindMolChiralCenters(
        molecule_with_h, includeUnassigned=True, useLegacyImplementation=False
    )
    if sorted(embedded_stereocenters) != [(1, "R"), (4, "R")]:
        raise RuntimeError(
            f"3D geometry does not encode (1R,4R): {embedded_stereocenters}"
        )

    conformer = molecule_with_h.GetConformer()
    atom_order = []
    for rdkit_index, (standard_number, _, _) in sorted(
        STANDARD_HEAVY_ATOMS.items(), key=lambda item: item[1][0]
    ):
        atom_order.append((rdkit_index, standard_number, molecule.GetAtomWithIdx(rdkit_index).GetSymbol(), "heavy"))

    hydrogen_rows = []
    for standard_parent in sorted(HYDROGEN_PARENT_ORDER):
        parent_tokens = HYDROGEN_PARENT_ORDER[standard_parent].split("C")
        if len(parent_tokens) != 2 or not parent_tokens[1].isdigit():
            raise RuntimeError(f"Bad parent token: {HYDROGEN_PARENT_ORDER[standard_parent]}")
        parent_number = int(parent_tokens[1])
        rdkit_parent = next(
            rdkit_index
            for rdkit_index, (number, _, _) in STANDARD_HEAVY_ATOMS.items()
            if number == parent_number
        )
        hydrogen_indices = [
            neighbor.GetIdx()
            for neighbor in molecule_with_h.GetAtomWithIdx(rdkit_parent).GetNeighbors()
            if neighbor.GetAtomicNum() == 1
        ]
        hydrogen_indices.sort(
            key=lambda index: tuple(
                round(value, 6) for value in conformer.GetAtomPosition(index)
            )
        )
        for hydrogen_index in hydrogen_indices:
            hydrogen_rows.append(
                (
                    hydrogen_index,
                    parent_number,
                    molecule_with_h.GetAtomWithIdx(hydrogen_index).GetSymbol(),
                    f"bound to C{parent_number}",
                )
            )

    if len(hydrogen_rows) != 16:
        raise RuntimeError(f"Expected 16 hydrogens, found {len(hydrogen_rows)}")
    for offset, (rdkit_index, parent_number, symbol, role) in enumerate(hydrogen_rows):
        atom_order.append((rdkit_index, 12 + offset, symbol, role))

    if len(atom_order) != 27:
        raise RuntimeError(f"Expected 27 atoms, found {len(atom_order)}")

    coordinates = [conformer.GetAtomPosition(rdkit_index) for rdkit_index, _, _, _ in atom_order]
    center_x = sum(position.x for position in coordinates) / len(coordinates)
    center_y = sum(position.y for position in coordinates) / len(coordinates)
    center_z = sum(position.z for position in coordinates) / len(coordinates)

    xyz_lines = [
        str(len(atom_order)),
        "camphor C10H16O natural (1R,4R)-(+)-camphor; atom IDs follow atom_mapping.csv; initial RDKit ETKDGv3/MMFF94 geometry",
    ]
    for (_, standard_number, symbol, _), position in zip(atom_order, coordinates):
        xyz_lines.append(
            f"{symbol:<2s} {position.x - center_x:14.8f} {position.y - center_y:14.8f} {position.z - center_z:14.8f}"
        )
    (ROOT / "camphor.xyz").write_text("\n".join(xyz_lines) + "\n", encoding="utf-8")

    mapping_path = ROOT / "atom_mapping.csv"
    with mapping_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "atom_id",
                "element",
                "role",
                "rdkit_pubchem_index",
                "parent_carbon",
                "notes",
            ]
        )
        for rdkit_index, standard_number, symbol, role in atom_order:
            parent = ""
            if role.startswith("bound to C"):
                parent = role.split()[-1]
            writer.writerow(
                [
                    standard_number,
                    symbol,
                    role,
                    rdkit_index,
                    parent,
                    STANDARD_HEAVY_ATOMS.get(rdkit_index, (None, None, ""))[2]
                    if standard_number <= 11
                    else "",
                ]
            )

    verify_connectivity(molecule, molecule_with_h)
    write_numbered_figure(molecule, stereocenters)
    print(f"PubChem CID: {PUBCHEM_CID}")
    print(f"Formula: {formula}")
    print(f"InChIKey: {inchi_key}")
    print(f"Stereocenters: {embedded_stereocenters}")
    print(f"Wrote: {ROOT / 'camphor.xyz'}")
    print(f"Wrote: {mapping_path}")
    print(f"Wrote: {ROOT / 'camphor_numbered.png'}")


def verify_connectivity(molecule: Chem.Mol, molecule_with_h: Chem.Mol) -> None:
    carbonyl_carbon = 9
    carbonyl_oxygen = 10
    bond = molecule.GetBondBetweenAtoms(carbonyl_carbon, carbonyl_oxygen)
    if bond is None or bond.GetBondType() != Chem.BondType.DOUBLE:
        raise RuntimeError("Carbonyl C2=O11 was not preserved")

    conformer = molecule_with_h.GetConformer()
    nonbonded_hydrogen_pairs = []
    for first in range(molecule_with_h.GetNumAtoms()):
        for second in range(first + 1, molecule_with_h.GetNumAtoms()):
            if molecule_with_h.GetBondBetweenAtoms(first, second) is not None:
                continue
            distance = (
                conformer.GetAtomPosition(first) - conformer.GetAtomPosition(second)
            ).Length()
            nonbonded_hydrogen_pairs.append(distance)
            if distance < 1.20:
                raise RuntimeError(
                    f"Implausible nonbonded distance {distance:.3f} A between {first} and {second}"
                )
    print(f"Minimum nonbonded distance: {min(nonbonded_hydrogen_pairs):.4f} A")


def write_numbered_figure(molecule: Chem.Mol, stereocenters: list[tuple[int, str]]) -> None:
    drawing_molecule = Chem.Mol(molecule)
    rdDepictor.Compute2DCoords(drawing_molecule)
    rdDepictor.StraightenDepiction(drawing_molecule)
    drawing_conformer = drawing_molecule.GetConformer()
    display_coordinates = {
        0: (-3.10, 0.00),
        1: (-1.70, 0.00),
        2: (-0.70, -0.35),
        3: (0.70, -0.35),
        4: (1.70, 0.00),
        5: (0.00, 1.40),
        6: (-1.20, 2.25),
        7: (1.20, 2.25),
        8: (0.90, -1.50),
        9: (-1.00, -1.50),
        10: (-2.10, -2.40),
    }
    for rdkit_index, (x_coordinate, y_coordinate) in display_coordinates.items():
        drawing_conformer.SetAtomPosition(
            rdkit_index, Point3D(x_coordinate, y_coordinate, 0.0)
        )
    for rdkit_index, (standard_number, label, _) in STANDARD_HEAVY_ATOMS.items():
        atom = drawing_molecule.GetAtomWithIdx(rdkit_index)
        atom.SetProp("atomLabel", label)
        atom.SetProp("atomNote", "")

    drawer = rdMolDraw2D.MolDraw2DCairo(1700, 1050)
    options = drawer.drawOptions()
    options.addStereoAnnotation = True
    options.bondLineWidth = 4
    options.minFontSize = 30
    options.maxFontSize = 60
    options.padding = 0.08
    options.annotationFontScale = 1.1
    drawer.DrawMolecule(
        drawing_molecule,
        legend="Natural (1R,4R)-(+)-camphor: heavy-atom numbering",
    )
    drawer.FinishDrawing()
    structure_image = Image.open(io.BytesIO(drawer.GetDrawingText())).convert("RGB")

    width, height = structure_image.size
    footer_height = 390
    canvas = Image.new("RGB", (width, height + footer_height), "white")
    canvas.paste(structure_image, (0, 0))
    draw = ImageDraw.Draw(canvas)
    title_font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 31)
    body_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 25)
    small_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
    y = height + 12
    draw.text(
        (28, y),
        "Atom numbering used by all Stage 1 CSV and ORCA files",
        fill="black",
        font=title_font,
    )
    y += 48
    lines = [
        "Heavy atoms: C1-C10 and O11. Stereochemistry: C1 = R, C4 = R (CIP).",
        "Hydrogens: C3 = H12,H13; C4 = H14; C5 = H15,H16; C6 = H17,H18;",
        "C8 = H19,H20,H21; C9 = H22,H23,H24; C10 = H25,H26,H27.",
        "Within each carbon, H IDs increase by initial x, then y, then z coordinate.",
    ]
    for line in lines:
        draw.text((30, y), line, fill=(30, 30, 30), font=body_font)
        y += 38
    draw.text(
        (30, height + footer_height - 34),
        "Source stereochemistry: PubChem CID 159055; initial 3D: RDKit ETKDGv3/MMFF94.",
        fill=(80, 80, 80),
        font=small_font,
    )
    canvas.save(ROOT / "camphor_numbered.png")


if __name__ == "__main__":
    main()

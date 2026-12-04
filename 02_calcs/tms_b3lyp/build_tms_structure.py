"""Build the TMS reference structure and fixed atom mapping for Stage 1."""

from __future__ import annotations

import csv
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors


ROOT = Path(__file__).resolve().parent
SMILES = "C[Si](C)(C)C"
PUBCHEM_CID = 6396
PUBCHEM_INCHIKEY = "CZDYPVPMEAXLPK-UHFFFAOYSA-N"


def main() -> None:
    molecule = Chem.MolFromSmiles(SMILES)
    if molecule is None:
        raise RuntimeError("RDKit could not parse the TMS SMILES")
    if rdMolDescriptors.CalcMolFormula(molecule) != "C4H12Si":
        raise RuntimeError("Unexpected TMS formula")
    if Chem.MolToInchiKey(molecule) != PUBCHEM_INCHIKEY:
        raise RuntimeError("Unexpected TMS InChIKey")

    molecule_with_h = Chem.AddHs(molecule)
    parameters = AllChem.ETKDGv3()
    parameters.randomSeed = 20261205
    if AllChem.EmbedMolecule(molecule_with_h, parameters) != 0:
        raise RuntimeError("RDKit 3D embedding failed for TMS")
    if AllChem.MMFFOptimizeMolecule(
        molecule_with_h, mmffVariant="MMFF94", maxIters=1000
    ) != 0:
        raise RuntimeError("RDKit MMFF94 optimisation did not converge for TMS")

    silicon_indices = [
        atom.GetIdx() for atom in molecule_with_h.GetAtoms() if atom.GetSymbol() == "Si"
    ]
    if len(silicon_indices) != 1:
        raise RuntimeError("Expected exactly one silicon atom")
    silicon_index = silicon_indices[0]
    carbon_indices = sorted(
        atom.GetIdx()
        for atom in molecule_with_h.GetAtomWithIdx(silicon_index).GetNeighbors()
        if atom.GetSymbol() == "C"
    )
    if len(carbon_indices) != 4:
        raise RuntimeError("Expected four methyl carbons")

    atom_order = [(silicon_index, 1, "Si")]
    for offset, carbon_index in enumerate(carbon_indices):
        atom_order.append((carbon_index, 2 + offset, "C"))

    conformer = molecule_with_h.GetConformer()
    hydrogen_number = 6
    for offset, carbon_index in enumerate(carbon_indices):
        carbon_number = 2 + offset
        hydrogen_indices = [
            neighbor.GetIdx()
            for neighbor in molecule_with_h.GetAtomWithIdx(carbon_index).GetNeighbors()
            if neighbor.GetSymbol() == "H"
        ]
        hydrogen_indices.sort(
            key=lambda index: tuple(
                round(value, 6) for value in conformer.GetAtomPosition(index)
            )
        )
        if len(hydrogen_indices) != 3:
            raise RuntimeError(f"Expected three hydrogens on C{carbon_number}")
        for hydrogen_index in hydrogen_indices:
            atom_order.append((hydrogen_index, hydrogen_number, "H"))
            hydrogen_number += 1

    if len(atom_order) != 17:
        raise RuntimeError(f"Expected 17 atoms, found {len(atom_order)}")

    coordinates = [conformer.GetAtomPosition(index) for index, _, _ in atom_order]
    center_x = sum(position.x for position in coordinates) / len(coordinates)
    center_y = sum(position.y for position in coordinates) / len(coordinates)
    center_z = sum(position.z for position in coordinates) / len(coordinates)

    lines = [
        "17",
        "TMS C4H12Si reference; Si1 C2-C5 H6-H17; initial RDKit ETKDGv3/MMFF94 geometry",
    ]
    for (_, atom_id, symbol), position in zip(atom_order, coordinates):
        lines.append(
            f"{symbol:<2s} {position.x - center_x:14.8f} {position.y - center_y:14.8f} {position.z - center_z:14.8f}"
        )
    (ROOT / "tms.xyz").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with (ROOT / "tms_atom_mapping.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["atom_id", "element", "role", "rdkit_pubchem_index", "parent_carbon"])
        for rdkit_index, atom_id, symbol in atom_order:
            if symbol == "Si":
                role = "central silicon"
                parent = ""
            elif symbol == "C":
                role = f"methyl carbon C{atom_id}"
                parent = ""
            else:
                parent_atom = molecule_with_h.GetAtomWithIdx(rdkit_index).GetNeighbors()[0]
                parent_rdkit_index = parent_atom.GetIdx()
                parent_atom_id = next(
                    assigned
                    for source, assigned, element in atom_order
                    if source == parent_rdkit_index and element == "C"
                )
                role = f"bound to C{parent_atom_id}"
                parent = f"C{parent_atom_id}"
            writer.writerow([atom_id, symbol, role, rdkit_index, parent])

    positions = [position for position in coordinates]
    minimum_nonbonded = None
    for first in range(len(positions)):
        for second in range(first + 1, len(positions)):
            if molecule_with_h.GetBondBetweenAtoms(
                atom_order[first][0], atom_order[second][0]
            ) is not None:
                continue
            distance = (positions[first] - positions[second]).Length()
            if minimum_nonbonded is None or distance < minimum_nonbonded:
                minimum_nonbonded = distance
    if minimum_nonbonded is None or minimum_nonbonded < 1.20:
        raise RuntimeError(f"Implausible TMS nonbonded distance: {minimum_nonbonded}")

    silicon_position = positions[0]
    for offset in range(4):
        carbon_distance = (silicon_position - positions[1 + offset]).Length()
        if not 1.80 <= carbon_distance <= 2.00:
            raise RuntimeError(f"Implausible Si-C distance: {carbon_distance}")

    print(f"PubChem CID: {PUBCHEM_CID}")
    print(f"Formula: {rdMolDescriptors.CalcMolFormula(molecule_with_h)}")
    print(f"InChIKey: {PUBCHEM_INCHIKEY}")
    print(f"Atoms: {len(atom_order)}")
    print(f"Minimum nonbonded distance: {minimum_nonbonded:.4f} A")
    print(f"Wrote: {ROOT / 'tms.xyz'}")
    print(f"Wrote: {ROOT / 'tms_atom_mapping.csv'}")


if __name__ == "__main__":
    main()

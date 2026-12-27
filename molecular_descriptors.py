"""Optional RDKit descriptors for explicitly curated precursor structures."""
import argparse
import csv
import json


def describe(smiles):
    try:
        from rdkit import Chem
        from rdkit.Chem import Descriptors, Lipinski, rdMolDescriptors
    except ImportError as exc:
        raise RuntimeError("Install RDKit in an isolated environment to use this module") from exc
    mol=Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms()==0:
        raise ValueError("Invalid or empty SMILES")
    atoms=list(Chem.AddHs(mol).GetAtoms())
    c=sum(a.GetAtomicNum()==6 for a in atoms)
    n=sum(a.GetAtomicNum()==7 for a in atoms)
    mw=Descriptors.MolWt(mol)
    n_mass=sum(a.GetMass() for a in atoms if a.GetAtomicNum()==7)
    return {"canonical_smiles":Chem.MolToSmiles(mol),"formula":rdMolDescriptors.CalcMolFormula(mol),
            "molecular_weight_g_mol":mw,"theoretical_n_wt_pct":100*n_mass/mw,
            "atomic_n_c":n/c if c else None,"aromatic_rings":Lipinski.NumAromaticRings(mol),
            "h_bond_donors":Lipinski.NumHDonors(mol),"h_bond_acceptors":Lipinski.NumHAcceptors(mol),
            "tpsa_angstrom2":Descriptors.TPSA(mol),"formal_charge":Chem.GetFormalCharge(mol),
            "fragment_count":len(Chem.GetMolFrags(mol))}


def analyze(path):
    with open(path,newline="",encoding="utf-8-sig") as f:
        return [{"precursor_id":row["precursor_id"],**describe(row["smiles"])} for row in csv.DictReader(f)]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    try:
        print(json.dumps(analyze(p.parse_args().csv),indent=2,allow_nan=False))
    except (OSError, RuntimeError, ValueError, KeyError) as error:
        p.error(str(error))

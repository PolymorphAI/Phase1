import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem
import json
from pathlib import Path
import random
import torch
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, global_mean_pool
from rdkit import Chem
import numpy as np
from rdkit.Chem import Descriptors, rdMolDescriptors
class PolymerDataGenerator:
    def __init__(self):
        self.kill_switch_groups = {
            "ester": "[CX3](=O)[OX2H0]", 
            "amide": "[CX3](=O)[NX3]", 
            "acetal": "[OX2][CX4]([OX2])", 
            "hydrazone": "[CX3]=[NX2][NX3]", 
            "imine": "[CX3]=[NX2]",
            "thiol": "[SX2H]",
            "azide": "[NX2]=[NX2]=[NX1]",
            "anhydride": "[CX3](=O)[OX2][CX3]=O",
            "carbonate": "[OX2][CX3](=O)[OX2]", 
            "disulfide": "[SX2D2][SX2D2]",
            "peroxide": "[OX2D2][OX2D2]",
            "thioketal": "[SX2][CX4]([SX2])",
            "boronic_ester": "[BX3]([OX2])[OX2]",
            "siloxane": "[OX2][Si][OX2]" 
        }
        
        self.construction_groups = {
            "ester": "C(=O)O",
            "amide": "C(=O)N",
            "acetal": "OC(O)C",
            "hydrazone": "C=NN",
            "imine": "C=N",
            "thiol": "SH",
            "azide": "N=N=N",
            "anhydride": "C(=O)OC(=O)",
            "carbonate": "OC(=O)O",
            "disulfide": "SS",
            "peroxide": "OO",
            "thioketal": "SC(S)C",
            "boronic_ester": "B(O)O",
            "siloxane": "OSiO"
        }
        
        self.domain_templates = {
            "agriculture": {
                "groups": [
                    self.construction_groups["ester"],
                    self.construction_groups["amide"],
                    self.construction_groups["acetal"],
                    self.construction_groups["hydrazone"],
                    self.construction_groups["imine"]
                ],
                "triggers": ["pH < 5", "temperature > 30", "microbial_presence"],
                "base_structures": [
                    "CCO",      # Simple alcohol
                    "CC(=O)O",  # Carboxylic acid
                    "CC(=O)N",  # Simple amide
                    "CCOC",     # Ether
                    "CC=O"      # Aldehyde
                ]
            },
            "water": {
                "groups": [
                    self.construction_groups["thiol"],
                    self.construction_groups["azide"],
                    self.construction_groups["anhydride"],
                    self.construction_groups["carbonate"],
                    self.construction_groups["disulfide"]
                ],
                "triggers": ["pH > 8", "UV_light", "oxidation"],
                "base_structures": [
                    "CS",       # Sulfide
                    "CN=N=N",   # Azide derivative
                    "CCO",      # Alcohol
                    "CCOC",     # Ether
                    "CSC"       # Thioether
                ]
            },
            "urban": {
                "groups": [
                    self.construction_groups["ester"],
                    self.construction_groups["peroxide"],
                    self.construction_groups["thioketal"],
                    self.construction_groups["boronic_ester"],
                    self.construction_groups["siloxane"]
                ],
                "triggers": ["temperature > 40", "mechanical_stress", "moisture"],
                "base_structures": [
                    "CCO",      # Alcohol
                    "COO",      # Peroxide
                    "CC(=O)O",  # Carboxylic acid
                    "CCOC",     # Ether
                    "CC(C)O"    # Secondary alcohol
                ]
            }
        }

    def generate_polymer(self, domain: str, trigger: str = None, max_attempts: int = 10) -> dict:
        template = self.domain_templates[domain]
        base = random.choice(template["base_structures"])
        
        for attempt in range(max_attempts):
            # Add random number of kill switch groups
            num_groups = random.randint(1, 3)
            groups = random.sample(template["groups"], min(num_groups, len(template["groups"])))
            
            # Create polymer structure with proper connections
            structure = base
            for group in groups:
                # Clean up any potential SMARTS patterns that might have slipped through
                group = ''.join(c for c in group if c not in '[]')
                
                # Handle different connection cases
                if structure.endswith('O') and group.startswith('C'):
                    # Connect oxygen to carbon
                    structure = structure + group
                elif structure.endswith('N') and group.startswith('C'):
                    # Connect nitrogen to carbon
                    structure = structure + group
                elif structure.endswith('C') and (group.startswith('O') or group.startswith('N') or group.startswith('S')):
                    # Connect carbon to heteroatom
                    structure = structure + group
                elif structure.endswith('C') and group.startswith('C'):
                    # Connect carbon to carbon, remove one carbon to avoid duplicates
                    structure = structure[:-1] + group
                else:
                    # Default case: add a carbon linker
                    structure = structure + 'C' + group
            
            # Ensure valid SMILES
            mol = Chem.MolFromSmiles(structure)
            if mol is not None:
                try:
                    # Add hydrogens and clean up
                    mol = Chem.AddHs(mol)
                    AllChem.EmbedMolecule(mol, randomSeed=42)  # Add seed for reproducibility
                    AllChem.MMFFOptimizeMolecule(mol)
                    
                    smiles = Chem.MolToSmiles(mol)
                    
                    # Calculate degradability score
                    score = self._calculate_degradability_score(smiles, domain, trigger)
                    
                    return {
                        "smiles": smiles,
                        "domain": domain,
                        "trigger_condition": trigger or random.choice(template["triggers"]),
                        "degradability_score": score,
                        "has_kill_switch": True
                    }
                except Exception as e:
                    continue  # If embedding fails, try again with a new base
        
        # If all attempts fail, return a simple valid structure
        fallback_smiles = "CCO"  # Simple ethanol as fallback
        score = self._calculate_degradability_score(fallback_smiles, domain, trigger)
        return {
            "smiles": fallback_smiles,
            "domain": domain,
            "trigger_condition": trigger or random.choice(template["triggers"]),
            "degradability_score": score,
            "has_kill_switch": True
        }

    def _calculate_degradability_score(self, smiles: str, domain: str, trigger: str) -> float:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return 0.0  # Return 0.0 instead of empty dict
        
        # 1. Molecular Weight
        mw = Descriptors.ExactMolWt(mol)
        # Normalize to 0-1 given range [5e3, 1e6]
        mw_norm = (mw - 5000) / (1e6 - 5000)
        mw_norm = max(0.0, min(1.0, mw_norm))
        
        # 2. Crystallinity
        # Approximate crystallinity (a higher number of rotatable bonds generally reduces crystallinity)
        rot_bonds = Descriptors.NumRotatableBonds(mol)
        # Using a simple formula: crystallinity = 1/(1 + rot_bonds)
        cryst = 1.0 / (1.0 + rot_bonds)
        # For reporting as a percentage:
        cryst_percent = round(cryst * 100, 2)
        
        # 3. Hydrolyzable Bonds Ratio
        hydrolyzable_keys = ["ester", "amide", "acetal"]
        hydrolyzable_count = 0
        for key in hydrolyzable_keys:
            pattern = Chem.MolFromSmarts(self.kill_switch_groups[key])
            if pattern:
                matches = mol.GetSubstructMatches(pattern)
                hydrolyzable_count += len(matches)
        total_bonds = mol.GetNumBonds()
        hydrolyzable_ratio = hydrolyzable_count / total_bonds if total_bonds > 0 else 0.0
        
        # 4. Reactive Groups Ratio
        # Consider these groups as reactive: thiol, azide, imine
        reactive_keys = ["thiol", "azide", "imine"]
        reactive_count = 0
        for key in reactive_keys:
            pattern = Chem.MolFromSmarts(self.kill_switch_groups[key])
            if pattern:
                matches = mol.GetSubstructMatches(pattern)
                reactive_count += len(matches)
        total_atoms = mol.GetNumAtoms()
        reactive_ratio = reactive_count / total_atoms if total_atoms > 0 else 0.0
        
        # 5. Surface Area (m²/g)
        try:
            from rdkit.Chem import rdMolDescriptors
            tpsa = rdMolDescriptors.CalcTPSA(mol)  # in Å²
            # Estimate surface area: Convert A² to m² (1 A² = 1e-20 m²) and normalize by molecular weight (g/mol ≈ Da)
            surface_area = (tpsa * 1e-20) / (mw / 1e3)  # m²/g
            # Normalize surface area given desired range [0.1, 10] m²/g
            sa_norm = (surface_area - 0.1) / (10 - 0.1)
            sa_norm = max(0.0, min(1.0, sa_norm))
        except Exception:
            surface_area = 0.0
            sa_norm = 0.0
        
        # 6. Hydrophilicity (%)
        # Count hydrophilic groups: hydroxyl ([OH]), amine ([NH2]), and carboxyl ([C](=O)[O])
        hydrophilic_smarts = ["[OH]", "[NH2]", "[C](=O)[O]"]
        hydro_count = 0
        for smarts in hydrophilic_smarts:
            pattern = Chem.MolFromSmarts(smarts)
            if pattern:
                matches = mol.GetSubstructMatches(pattern)
                hydro_count += len(matches)
        hydrophilicity_ratio = hydro_count / total_atoms if total_atoms > 0 else 0.0
        hydrophilicity_percent = hydrophilicity_ratio * 100
        
        # Overall Score Calculation:
        # Define weights for each property. Notice that for molecular weight and crystallinity lower values
        # (i.e., lower molecular weight and lower crystallinity) may favor degradation; hence their contributions are taken as (1 - normalized_value).
        weights = {
            "molecular_weight": 0.15,
            "crystallinity": 0.15,
            "hydrolyzable_bonds": 0.20,
            "reactive_groups": 0.15,
            "surface_area": 0.20,
            "hydrophilicity": 0.15
        }
        overall_score = (
            weights["molecular_weight"] * (1 - mw_norm) +
            weights["crystallinity"] * (1 - cryst) +
            weights["hydrolyzable_bonds"] * hydrolyzable_ratio +
            weights["reactive_groups"] * reactive_ratio +
            weights["surface_area"] * sa_norm +
            weights["hydrophilicity"] * hydrophilicity_ratio
        )
        overall_score = max(0.0, min(1.0, overall_score))
        
        return overall_score

    def generate_dataset(self, num_samples: int = 10000) -> pd.DataFrame:
        data = []
        domains = list(self.domain_templates.keys())
        
        for _ in range(num_samples):
            domain = random.choice(domains)
            trigger = random.choice(self.domain_templates[domain]["triggers"])
            polymer = self.generate_polymer(domain, trigger)
            
            # Only add valid polymers
            if polymer and "smiles" in polymer and polymer["smiles"]:
                data.append(polymer)
            
        return pd.DataFrame(data)

def save_dataset(df: pd.DataFrame, output_dir: str = "data"):
    Path(output_dir).mkdir(exist_ok=True)
    
    # Save as CSV
    df.to_csv(f"{output_dir}/polymer_dataset.csv", index=False)
    
    # Save as JSON
    df.to_json(f"{output_dir}/polymer_dataset.json", orient="records", indent=2)
    
    # Save training and test splits
    train_size = int(0.8 * len(df))
    train_df = df[:train_size]
    test_df = df[train_size:]
    
    train_df.to_csv(f"{output_dir}/train.csv", index=False)
    test_df.to_csv(f"{output_dir}/test.csv", index=False)

if __name__ == "__main__":
    generator = PolymerDataGenerator()
    dataset = generator.generate_dataset(num_samples=1000)
    save_dataset(dataset)
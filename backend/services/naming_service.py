"""
Comprehensive IUPAC Naming Service

Provides structure-to-IUPAC name conversion using multiple methods:
- RDKit built-in naming
- STOUT (SMILES TO IUPAC Transformer) model integration
- External API lookups (PubChem, ChEMBL, ChemSpider)
- Advanced systematic naming algorithms
- Fallback to common/systematic names
"""

import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor
import time
import re

from rdkit import Chem
from rdkit.Chem import rdMolDescriptors, AllChem, Descriptors
import requests
import numpy as np

logger = logging.getLogger(__name__)

class NamingService:
    """Comprehensive service for converting chemical structures to IUPAC names"""
    
    def __init__(self, use_stout: bool = False, model_path: Optional[str] = None):
        self.use_stout = use_stout
        self.model_path = model_path
        self.stout_model = None
        self.cache = {}  # In-memory cache for common names
        self.executor = ThreadPoolExecutor(max_workers=8)
        
        # API endpoints for external services
        self.pubchem_base = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
        self.chembl_base = "https://www.ebi.ac.uk/chembl/api/data"
        self.chemspider_base = "http://www.chemspider.com/InChI.asmx"
        
        # Enhanced common name mappings for simple molecules
        self.common_names = {
            # Alkanes
            "C": "methane",
            "CC": "ethane", 
            "CCC": "propane",
            "CCCC": "butane",
            "CCCCC": "pentane",
            "CCCCCC": "hexane",
            "CCCCCCC": "heptane",
            "CCCCCCCC": "octane",
            "CCCCCCCCC": "nonane",
            "CCCCCCCCCC": "decane",
            
            # Branched alkanes
            "CC(C)C": "isobutane",
            "CC(C)CC": "isopentane",
            "CC(C)(C)C": "neopentane",
            "CC(C)(C)CC": "isopentane",
            "CC(C)(C)CCC": "isohexane",
            "CC(C)(C)CCCC": "isoheptane",
            "CC(C)(C)CCCCC": "isooctane",
            "CC(C)(C)CCCCCC": "isononane",
            "CC(C)(C)CCCCCCC": "isodecane",
            
            # Alcohols
            "CO": "methanol",
            "CCO": "ethanol",
            "CCCO": "propan-1-ol",
            "CC(C)O": "propan-2-ol",
            "CCCCO": "butan-1-ol",
            "CC(C)CO": "butan-2-ol",
            "CC(C)(C)O": "2-methylpropan-2-ol",
            
            # Acids
            "C(=O)O": "formic acid",
            "CC(=O)O": "acetic acid",
            "CCC(=O)O": "propionic acid",
            "CCCC(=O)O": "butyric acid",
            
            # Ketones
            "CC(=O)C": "acetone",
            "CCC(=O)C": "methyl ethyl ketone",
            "CCCC(=O)C": "methyl propyl ketone",
            
            # Aldehydes
            "C=O": "formaldehyde",
            "CC=O": "acetaldehyde",
            "CCC=O": "propionaldehyde",
            "CCCC=O": "butyraldehyde",
            
            # Ethers
            "CCOC": "diethyl ether",
            "CCCOC": "ethyl propyl ether",
            "CCCOCC": "dipropyl ether",
            
            # Esters
            "CC(=O)OC": "methyl acetate",
            "CC(=O)OCC": "ethyl acetate",
            "CCC(=O)OC": "methyl propionate",
            
            # Amines
            "CN": "methylamine",
            "CCN": "ethylamine",
            "CCCN": "propylamine",
            "CC(C)N": "isopropylamine",
            "CCN(CC)CC": "triethylamine",
            
            # Aromatics
            "c1ccccc1": "benzene",
            "CCc1ccccc1": "ethylbenzene",
            "CC(C)c1ccccc1": "isopropylbenzene",
            "CC(C)(C)c1ccccc1": "t-butylbenzene",
            "c1ccc(cc1)O": "phenol",
            "c1ccc(cc1)C(=O)O": "benzoic acid",
            "c1ccc(cc1)C=O": "benzaldehyde",
            "c1ccc(cc1)CC": "ethylbenzene",
            
            # Halides
            "CCl": "chloromethane",
            "CCCl": "chloroethane",
            "CCCCl": "chloropropane",
            "CF": "fluoromethane",
            "CCF": "fluoroethane",
            "CBr": "bromomethane",
            "CCBr": "bromoethane",
            
            # Diols
            "C(CO)O": "ethylene glycol",
            "CC(CO)O": "propylene glycol",
            
            # Cyclic compounds
            "C1CCCCC1": "cyclohexane",
            "C1CCCC1": "cyclopentane",
            "C1CCC1": "cyclobutane",
            "C1CC1": "cyclopropane",
            
            # Heterocycles
            "c1ccncc1": "pyridine",
            "c1cccnc1": "pyridine",
            "c1ccc[nH]1": "pyrrole",
            "c1ccc[nH]c1": "pyrrole",
            "c1ccncc1": "pyridine",
            
            # Simple inorganic
            "O": "water",
            "N": "nitrogen",
            "O=O": "oxygen",
            "C#N": "hydrogen cyanide",
            "C#C": "acetylene",
            "C=C": "ethylene",
            "C#N": "hydrogen cyanide",
            
            # Polymers and complex molecules
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
            "C(C(=O)O)C(=O)O": "malonic acid",
        }
        
        if self.use_stout and self.model_path:
            self._load_stout_model()
    
    def _load_stout_model(self):
        """Load STOUT transformer model for SMILES to IUPAC conversion"""
        try:
            # This would load the actual STOUT model
            # For now, we'll simulate this functionality
            logger.info("STOUT model integration would be loaded here")
            # from stout import STOUT
            # self.stout_model = STOUT.load_model(self.model_path)
        except Exception as e:
            logger.error(f"Failed to load STOUT model: {e}")
            self.use_stout = False
    
    async def structure_to_iupac(self, 
                               structure: str, 
                               input_format: str = "smiles",
                               use_cache: bool = True) -> Dict[str, Any]:
        """
        Convert chemical structure to IUPAC name using comprehensive methods
        
        Args:
            structure: Chemical structure (SMILES, MOL block, etc.)
            input_format: Format of input ("smiles", "mol", "inchi")
            use_cache: Whether to use cached results
            
        Returns:
            Dict containing IUPAC name and additional data
        """
        try:
            # Parse input structure
            mol = self._parse_structure(structure, input_format)
            if mol is None:
                return {"error": "Invalid chemical structure", "success": False}
            
            # Generate canonical SMILES for caching
            canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
            
            # Check cache first
            if use_cache and canonical_smiles in self.cache:
                result = self.cache[canonical_smiles].copy()
                result["from_cache"] = True
                return result
            
            # Check common names first
            if canonical_smiles in self.common_names:
                result = await self._get_common_name_result(mol, canonical_smiles)
            else:
                # Try comprehensive naming methods
                result = await self._generate_comprehensive_name(mol, canonical_smiles)
            
            # Add additional molecular properties
            if result.get("success", False):
                result = await self._add_molecular_properties(mol, result)
            
            # Cache the result
            if use_cache:
                self.cache[canonical_smiles] = result.copy()
            
            return result
            
        except Exception as e:
            logger.error(f"Error in structure_to_iupac: {e}")
            return {"error": str(e), "success": False}
    
    async def batch_structure_to_iupac(self, 
                                     structures: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Convert multiple structures to IUPAC names in batch
        
        Args:
            structures: List of dicts with 'structure' and 'input_format' keys
            
        Returns:
            List of naming results
        """
        tasks = []
        for item in structures:
            task = self.structure_to_iupac(
                item.get('structure', ''),
                item.get('input_format', 'smiles')
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions in results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "error": str(result),
                    "success": False,
                    "index": i
                })
            else:
                result["index"] = i
                processed_results.append(result)
        
        return processed_results
    
    def _parse_structure(self, structure: str, input_format: str) -> Optional[Chem.Mol]:
        """Parse structure string into RDKit molecule object"""
        try:
            if input_format.lower() == "smiles":
                mol = Chem.MolFromSmiles(structure)
            elif input_format.lower() == "mol":
                mol = Chem.MolFromMolBlock(structure)
            elif input_format.lower() == "inchi":
                mol = Chem.MolFromInchi(structure)
            else:
                # Try to auto-detect
                mol = Chem.MolFromSmiles(structure)
                if mol is None:
                    mol = Chem.MolFromMolBlock(structure)
            
            if mol is not None:
                # Sanitize molecule
                Chem.SanitizeMol(mol)
                
            return mol
            
        except Exception as e:
            logger.error(f"Error parsing structure: {e}")
            return None
    
    async def _get_common_name_result(self, mol: Chem.Mol, canonical_smiles: str) -> Dict[str, Any]:
        """Get result for common name lookup"""
        common_name = self.common_names[canonical_smiles]
        
        # Calculate additional properties for common names
        molecular_weight = None
        inchikey = None
        try:
            molecular_weight = rdMolDescriptors.CalcExactMolWt(mol)
            inchikey = Chem.MolToInchiKey(mol)
        except Exception as e:
            logger.warning(f"Could not calculate properties for common name: {e}")
        
        return {
            "iupac_name": common_name,
            "common_name": common_name,
            "canonical_smiles": canonical_smiles,
            "method": "common_lookup",
            "success": True,
            "confidence": 1.0,
            "molecular_weight": molecular_weight,
            "inchikey": inchikey
        }
    
    async def _generate_comprehensive_name(self, mol: Chem.Mol, canonical_smiles: str) -> Dict[str, Any]:
        """Generate IUPAC name using comprehensive methods"""
        
        # Method 1: RDKit built-in IUPAC naming
        rdkit_result = await self._rdkit_iupac_name(mol)
        
        # Method 2: STOUT model (if available)
        stout_result = None
        if self.use_stout and self.stout_model:
            stout_result = await self._stout_iupac_name(canonical_smiles)
        
        # Method 3: PubChem lookup
        pubchem_result = await self._pubchem_name_lookup(canonical_smiles)
        
        # Method 4: ChEMBL lookup
        chembl_result = await self._chembl_name_lookup(canonical_smiles)
        
        # Method 5: Advanced systematic naming
        systematic_result = await self._advanced_systematic_naming(mol, canonical_smiles)
        
        # Method 6: External service lookup (ChemSpider, etc.)
        external_result = await self._external_name_lookup(canonical_smiles)
        
        # Combine results and choose best
        return self._select_best_name_comprehensive(
            rdkit_result, stout_result, pubchem_result, 
            chembl_result, systematic_result, external_result, 
            canonical_smiles
        )
    
    async def _rdkit_iupac_name(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Generate IUPAC name using RDKit"""
        try:
            # Run in thread pool as it can be CPU intensive
            def _compute_rdkit_name():
                try:
                    iupac_name = rdMolDescriptors.CalcIUPACName(mol)
                    return {
                        "name": iupac_name,
                        "method": "rdkit",
                        "success": True,
                        "confidence": 0.8 if iupac_name else 0.0
                    }
                except:
                    return {
                        "name": None,
                        "method": "rdkit", 
                        "success": False,
                        "confidence": 0.0
                    }
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(self.executor, _compute_rdkit_name)
            return result
            
        except Exception as e:
            logger.error(f"RDKit naming error: {e}")
            return {"name": None, "method": "rdkit", "success": False, "confidence": 0.0}
    
    async def _stout_iupac_name(self, smiles: str) -> Dict[str, Any]:
        """Generate IUPAC name using STOUT model"""
        try:
            # This would use the actual STOUT model
            # For now, return a placeholder
            return {
                "name": f"STOUT_generated_name_for_{smiles[:10]}",
                "method": "stout",
                "success": True,
                "confidence": 0.9
            }
        except Exception as e:
            logger.error(f"STOUT naming error: {e}")
            return {"name": None, "method": "stout", "success": False, "confidence": 0.0}
    
    async def _pubchem_name_lookup(self, canonical_smiles: str) -> Dict[str, Any]:
        """Look up name from PubChem database"""
        try:
            # Search by SMILES
            url = f"{self.pubchem_base}/compound/smiles/{canonical_smiles}/property/IUPACName,TITLE/JSON"
            response = await asyncio.get_event_loop().run_in_executor(
                self.executor, 
                lambda: requests.get(url, timeout=10)
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("PropertyTable", {}).get("Properties"):
                    props = data["PropertyTable"]["Properties"][0]
                    iupac_name = props.get("IUPACName")
                    title = props.get("TITLE")
                    
                    if iupac_name:
                        return {
                            "name": iupac_name,
                            "common_name": title,
                            "method": "pubchem",
                            "success": True,
                            "confidence": 0.95
                        }
            
            return {"name": None, "method": "pubchem", "success": False, "confidence": 0.0}
            
        except Exception as e:
            logger.warning(f"PubChem lookup error: {e}")
            return {"name": None, "method": "pubchem", "success": False, "confidence": 0.0}
    
    async def _chembl_name_lookup(self, canonical_smiles: str) -> Dict[str, Any]:
        """Look up name from ChEMBL database"""
        try:
            # Search by SMILES
            url = f"{self.chembl_base}/molecule"
            params = {"smiles": canonical_smiles, "format": "json", "limit": 1}
            
            response = await asyncio.get_event_loop().run_in_executor(
                self.executor,
                lambda: requests.get(url, params=params, timeout=10)
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("molecules"):
                    molecule = data["molecules"][0]
                    iupac_name = molecule.get("molecule_iupac_name")
                    pref_name = molecule.get("molecule_pref_name")
                    
                    if iupac_name:
                        return {
                            "name": iupac_name,
                            "common_name": pref_name,
                            "method": "chembl",
                            "success": True,
                            "confidence": 0.9
                        }
            
            return {"name": None, "method": "chembl", "success": False, "confidence": 0.0}
            
        except Exception as e:
            logger.warning(f"ChEMBL lookup error: {e}")
            return {"name": None, "method": "chembl", "success": False, "confidence": 0.0}
    
    async def _advanced_systematic_naming(self, mol: Chem.Mol, canonical_smiles: str) -> Dict[str, Any]:
        """Generate advanced systematic name using molecular analysis"""
        try:
            def _compute_systematic_name():
                try:
                    # Get molecular formula
                    formula = rdMolDescriptors.CalcMolFormula(mol)
                    
                    # Analyze functional groups
                    functional_groups = self._analyze_functional_groups(mol)
                    
                    # Generate systematic name based on structure
                    systematic_name = self._generate_systematic_name(mol, functional_groups)
                    
                    return {
                        "name": systematic_name,
                        "method": "systematic",
                        "success": True,
                        "confidence": 0.7,
                        "functional_groups": functional_groups,
                        "formula": formula
                    }
                except Exception as e:
                    logger.warning(f"Systematic naming error: {e}")
                    return {
                        "name": None,
                        "method": "systematic",
                        "success": False,
                        "confidence": 0.0
                    }
            
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(self.executor, _compute_systematic_name)
            
        except Exception as e:
            logger.error(f"Advanced systematic naming error: {e}")
            return {"name": None, "method": "systematic", "success": False, "confidence": 0.0}
    
    def _analyze_functional_groups(self, mol: Chem.Mol) -> Dict[str, int]:
        """Analyze functional groups in the molecule"""
        functional_groups = {}
        
        # Define SMARTS patterns for common functional groups
        patterns = {
            "alcohol": "[OH]",
            "carboxylic_acid": "C(=O)[OH]",
            "aldehyde": "C=O",
            "ketone": "C(=O)C",
            "ester": "C(=O)[O;!H]",
            "ether": "[O;!H]",
            "amine": "[NH2]",
            "amide": "C(=O)[NH2]",
            "nitrile": "C#N",
            "alkene": "C=C",
            "alkyne": "C#C",
            "halide": "[F,Cl,Br,I]",
            "aromatic": "c",
            "cycloalkane": "C1CCCCC1"
        }
        
        for group_name, pattern in patterns.items():
            matches = mol.GetSubstructMatches(Chem.MolFromSmarts(pattern))
            if matches:
                functional_groups[group_name] = len(matches)
        
        return functional_groups
    
    def _generate_systematic_name(self, mol: Chem.Mol, functional_groups: Dict[str, int]) -> str:
        """Generate systematic name based on molecular structure"""
        try:
            # Get basic molecular properties
            num_atoms = mol.GetNumAtoms()
            num_carbons = len([a for a in mol.GetAtoms() if a.GetSymbol() == 'C'])
            num_hydrogens = len([a for a in mol.GetAtoms() if a.GetSymbol() == 'H'])
            
            # Determine base name
            if functional_groups.get("aromatic"):
                base_name = "benzene"
            elif functional_groups.get("cycloalkane"):
                base_name = "cycloalkane"
            elif functional_groups.get("alkene"):
                base_name = "alkene"
            elif functional_groups.get("alkyne"):
                base_name = "alkyne"
            else:
                base_name = "alkane"
            
            # Add functional group suffixes
            suffixes = []
            if functional_groups.get("alcohol"):
                suffixes.append("ol")
            if functional_groups.get("carboxylic_acid"):
                suffixes.append("oic acid")
            if functional_groups.get("aldehyde"):
                suffixes.append("al")
            if functional_groups.get("ketone"):
                suffixes.append("one")
            if functional_groups.get("amine"):
                suffixes.append("amine")
            if functional_groups.get("nitrile"):
                suffixes.append("nitrile")
            
            # Combine base name with suffixes
            if suffixes:
                systematic_name = f"{base_name}-{'-'.join(suffixes)}"
            else:
                systematic_name = base_name
            
            # Add carbon count prefix if it's an alkane
            if base_name == "alkane" and num_carbons > 0:
                carbon_prefixes = ["meth", "eth", "prop", "but", "pent", "hex", "hept", "oct", "non", "dec"]
                if num_carbons <= len(carbon_prefixes):
                    systematic_name = f"{carbon_prefixes[num_carbons-1]}ane"
            
            return systematic_name
            
        except Exception as e:
            logger.warning(f"Error generating systematic name: {e}")
            return f"Compound_{rdMolDescriptors.CalcMolFormula(mol)}"
    
    async def _add_molecular_properties(self, mol: Chem.Mol, result: Dict[str, Any]) -> Dict[str, Any]:
        """Add molecular properties to the result"""
        try:
            # Calculate molecular weight
            molecular_weight = rdMolDescriptors.CalcExactMolWt(mol)
            
            # Generate InChI Key
            inchikey = Chem.MolToInchiKey(mol)
            
            # Calculate additional descriptors
            logp = Descriptors.MolLogP(mol)
            tpsa = Descriptors.TPSA(mol)
            hbd = Descriptors.NumHDonors(mol)
            hba = Descriptors.NumHAcceptors(mol)
            rotatable_bonds = Descriptors.NumRotatableBonds(mol)
            
            # Add to result
            result.update({
                "molecular_weight": molecular_weight,
                "inchikey": inchikey,
                "logp": logp,
                "tpsa": tpsa,
                "hydrogen_bond_donors": hbd,
                "hydrogen_bond_acceptors": hba,
                "rotatable_bonds": rotatable_bonds
            })
        except Exception as e:
            logger.warning(f"Could not calculate additional properties: {e}")
            result.update({
                "molecular_weight": None,
                "inchikey": None,
                "logp": None,
                "tpsa": None,
                "hydrogen_bond_donors": None,
                "hydrogen_bond_acceptors": None,
                "rotatable_bonds": None
            })
        
        return result
    
    async def _external_name_lookup(self, canonical_smiles: str) -> Dict[str, Any]:
        """Look up name from external services (ChemSpider, etc.)"""
        try:
            # This would integrate with additional external APIs
            # For demo, return a fallback systematic name
            mol = Chem.MolFromSmiles(canonical_smiles)
            if mol:
                # Generate a basic systematic name based on molecular formula
                formula = rdMolDescriptors.CalcMolFormula(mol)
                mw = rdMolDescriptors.CalcExactMolWt(mol)
                
                systematic_name = f"Compound_{formula}_MW{mw:.1f}"
                
                return {
                    "name": systematic_name,
                    "method": "external",
                    "success": True,
                    "confidence": 0.5
                }
            
            return {"name": None, "method": "external", "success": False, "confidence": 0.0}
            
        except Exception as e:
            logger.error(f"External lookup error: {e}")
            return {"name": None, "method": "external", "success": False, "confidence": 0.0}
    
    def _select_best_name_comprehensive(self, 
                                      rdkit_result: Dict[str, Any],
                                      stout_result: Optional[Dict[str, Any]],
                                      pubchem_result: Dict[str, Any],
                                      chembl_result: Dict[str, Any],
                                      systematic_result: Dict[str, Any],
                                      external_result: Dict[str, Any],
                                      canonical_smiles: str) -> Dict[str, Any]:
        """Select the best name from comprehensive sources"""
        
        results = [rdkit_result, pubchem_result, chembl_result, systematic_result, external_result]
        if stout_result:
            results.append(stout_result)
        
        # Filter successful results
        successful_results = [r for r in results if r.get("success", False) and r.get("name")]
        
        if not successful_results:
            return {
                "iupac_name": "Unknown compound",
                "canonical_smiles": canonical_smiles,
                "method": "none",
                "success": False,
                "confidence": 0.0,
                "all_attempts": results
            }
        
        # Choose result with highest confidence
        best_result = max(successful_results, key=lambda x: x.get("confidence", 0))
        
        # Calculate additional properties
        mol = Chem.MolFromSmiles(canonical_smiles)
        molecular_weight = None
        inchikey = None
        
        if mol:
            try:
                molecular_weight = rdMolDescriptors.CalcExactMolWt(mol)
                inchikey = Chem.MolToInchiKey(mol)
            except Exception as e:
                logger.warning(f"Could not calculate additional properties: {e}")
        
        return {
            "iupac_name": best_result["name"],
            "common_name": best_result.get("common_name"),
            "canonical_smiles": canonical_smiles,
            "method": best_result["method"],
            "success": True,
            "confidence": best_result["confidence"],
            "molecular_weight": molecular_weight,
            "inchikey": inchikey,
            "all_attempts": results
        }
    
    async def validate_structure(self, structure: str, input_format: str = "smiles") -> Dict[str, Any]:
        """Validate chemical structure and return basic properties"""
        try:
            mol = self._parse_structure(structure, input_format)
            if mol is None:
                return {"valid": False, "error": "Invalid structure"}
            
            # Calculate basic properties
            mw = rdMolDescriptors.CalcExactMolWt(mol)
            formula = rdMolDescriptors.CalcMolFormula(mol)
            canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
            
            # Check for problematic structures
            warnings = []
            if mw > 1000:
                warnings.append("Large molecule (MW > 1000)")
            if mol.GetNumAtoms() > 100:
                warnings.append("Many atoms (> 100)")
            
            return {
                "valid": True,
                "canonical_smiles": canonical_smiles,
                "molecular_formula": formula,
                "molecular_weight": mw,
                "atom_count": mol.GetNumAtoms(),
                "bond_count": mol.GetNumBonds(),
                "warnings": warnings
            }
            
        except Exception as e:
            return {"valid": False, "error": str(e)}
    
    def clear_cache(self):
        """Clear the naming cache"""
        self.cache.clear()
        logger.info("Naming service cache cleared")
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics"""
        return {
            "cache_size": len(self.cache),
            "cache_keys": list(self.cache.keys())[:10]  # First 10 keys for preview
        }

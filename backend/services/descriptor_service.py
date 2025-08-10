"""
Molecular Descriptors Service

Calculates 1800+ molecular descriptors using RDKit and Mordred for QSAR analysis.
Supports batch processing and CSV export.
"""

import logging
from typing import Dict, List, Optional, Any, Union
import pandas as pd
import numpy as np
from pathlib import Path
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import json
import tempfile
import csv
from io import StringIO

from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors, AllChem
import rdkit.Chem.Descriptors as Descriptors

logger = logging.getLogger(__name__)

class DescriptorService:
    """Service for calculating molecular descriptors"""
    
    def __init__(self, use_mordred: bool = True, n_workers: int = 4):
        self.use_mordred = use_mordred
        self.n_workers = n_workers
        self.thread_executor = ThreadPoolExecutor(max_workers=n_workers)
        self.process_executor = ProcessPoolExecutor(max_workers=n_workers)
        
        # Initialize descriptor calculators
        self.rdkit_descriptors = self._get_rdkit_descriptors()
        self.mordred_calculator = None
        
        if self.use_mordred:
            self._initialize_mordred()
    
    def _get_rdkit_descriptors(self) -> Dict[str, callable]:
        """Get available RDKit descriptors"""
        descriptor_dict = {}
        
        # Get all descriptor functions from RDKit
        for name, func in Descriptors._descList:
            descriptor_dict[name] = func
        
        # Add additional descriptors
        additional_descriptors = {
            'Mol_ExactMW': rdMolDescriptors.CalcExactMolWt,
            'Mol_HeavyAtomCount': lambda mol: mol.GetNumHeavyAtoms(),
            'Mol_AtomCount': lambda mol: mol.GetNumAtoms(),
            'Mol_BondCount': lambda mol: mol.GetNumBonds(),
            'Mol_RingCount': rdMolDescriptors.CalcNumRings,
            'Mol_AromaticRingCount': rdMolDescriptors.CalcNumAromaticRings,
            'Mol_SaturatedRingCount': rdMolDescriptors.CalcNumSaturatedRings,
            'Mol_AliphaticRingCount': rdMolDescriptors.CalcNumAliphaticRings,
            'Mol_HeteroAtomCount': lambda mol: mol.GetNumHeteroatoms(),
            'Mol_RotatableBondCount': rdMolDescriptors.CalcNumRotatableBonds,
            'Mol_AmideBondCount': rdMolDescriptors.CalcNumAmideBonds,
            'Mol_BridgeheadAtomCount': rdMolDescriptors.CalcNumBridgeheadAtoms,
            'Mol_SpiroAtomCount': rdMolDescriptors.CalcNumSpiroAtoms,
            'Mol_TPSA': rdMolDescriptors.CalcTPSA,
            'Mol_LabuteASA': rdMolDescriptors.CalcLabuteASA,
            'Mol_FormalCharge': Chem.rdmolops.GetFormalCharge,
        }
        
        descriptor_dict.update(additional_descriptors)
        return descriptor_dict
    
    def _initialize_mordred(self):
        """Initialize Mordred calculator if available"""
        try:
            from mordred import Calculator, descriptors
            self.mordred_calculator = Calculator(descriptors, ignore_3D=True)
            logger.info(f"Mordred initialized with {len(self.mordred_calculator.descriptors)} descriptors")
        except ImportError:
            logger.warning("Mordred not available. Only RDKit descriptors will be used.")
            self.use_mordred = False
        except Exception as e:
            logger.error(f"Error initializing Mordred: {e}")
            self.use_mordred = False
    
    async def calculate_descriptors(self, 
                                  structure: str,
                                  input_format: str = "smiles",
                                  descriptor_types: Optional[List[str]] = None,
                                  include_3d: bool = False) -> Dict[str, Any]:
        """
        Calculate molecular descriptors for a single structure
        
        Args:
            structure: Chemical structure (SMILES, MOL block, etc.)
            input_format: Format of input
            descriptor_types: Specific descriptors to calculate (None = all)
            include_3d: Whether to generate 3D coordinates for 3D descriptors
            
        Returns:
            Dict containing calculated descriptors
        """
        try:
            # Parse structure
            mol = self._parse_structure(structure, input_format)
            if mol is None:
                return {"error": "Invalid chemical structure", "success": False}
            
            # Generate 3D coordinates if needed
            if include_3d:
                mol = self._generate_3d_coordinates(mol)
            
            # Calculate descriptors
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.thread_executor,
                self._calculate_mol_descriptors,
                mol, descriptor_types, include_3d
            )
            
            # Add metadata
            canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
            result.update({
                "canonical_smiles": canonical_smiles,
                "input_structure": structure,
                "input_format": input_format,
                "success": True,
                "descriptor_count": len([v for v in result.values() if isinstance(v, (int, float))]),
                "has_3d_coords": include_3d
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating descriptors: {e}")
            return {"error": str(e), "success": False}
    
    async def batch_calculate_descriptors(self,
                                        structures: List[Dict[str, str]],
                                        descriptor_types: Optional[List[str]] = None,
                                        include_3d: bool = False,
                                        return_format: str = "json") -> Union[Dict[str, Any], str]:
        """
        Calculate descriptors for multiple structures in batch
        
        Args:
            structures: List of structure dicts with 'structure' and 'input_format'
            descriptor_types: Specific descriptors to calculate
            include_3d: Whether to include 3D descriptors
            return_format: "json" or "csv"
            
        Returns:
            Results in specified format
        """
        try:
            # Process in parallel
            tasks = []
            for i, item in enumerate(structures):
                task = self.calculate_descriptors(
                    item.get('structure', ''),
                    item.get('input_format', 'smiles'),
                    descriptor_types,
                    include_3d
                )
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    processed_results.append({
                        "index": i,
                        "error": str(result),
                        "success": False
                    })
                else:
                    result["index"] = i
                    processed_results.append(result)
            
            if return_format == "csv":
                return self._results_to_csv(processed_results)
            else:
                return {
                    "results": processed_results,
                    "total_structures": len(structures),
                    "successful": len([r for r in processed_results if r.get("success", False)]),
                    "failed": len([r for r in processed_results if not r.get("success", False)])
                }
                
        except Exception as e:
            logger.error(f"Error in batch calculation: {e}")
            return {"error": str(e), "success": False}
    
    def _parse_structure(self, structure: str, input_format: str) -> Optional[Chem.Mol]:
        """Parse structure string into RDKit molecule"""
        try:
            if input_format.lower() == "smiles":
                mol = Chem.MolFromSmiles(structure)
            elif input_format.lower() == "mol":
                mol = Chem.MolFromMolBlock(structure)
            elif input_format.lower() == "inchi":
                mol = Chem.MolFromInchi(structure)
            else:
                mol = Chem.MolFromSmiles(structure)
            
            if mol is not None:
                Chem.SanitizeMol(mol)
                
            return mol
            
        except Exception as e:
            logger.error(f"Error parsing structure: {e}")
            return None
    
    def _generate_3d_coordinates(self, mol: Chem.Mol) -> Chem.Mol:
        """Generate 3D coordinates for molecule"""
        try:
            mol = Chem.AddHs(mol)
            AllChem.EmbedMolecule(mol, AllChem.ETKDG())
            AllChem.UFFOptimizeMolecule(mol)
            return mol
        except Exception as e:
            logger.warning(f"Could not generate 3D coordinates: {e}")
            return mol
    
    def _calculate_mol_descriptors(self, 
                                 mol: Chem.Mol,
                                 descriptor_types: Optional[List[str]] = None,
                                 include_3d: bool = False) -> Dict[str, Any]:
        """Calculate descriptors for a molecule (runs in thread)"""
        descriptors_result = {}
        
        # Calculate RDKit descriptors
        rdkit_descriptors = self._calculate_rdkit_descriptors(mol, descriptor_types)
        descriptors_result.update(rdkit_descriptors)
        
        # Calculate Mordred descriptors if available
        if self.use_mordred and self.mordred_calculator:
            mordred_descriptors = self._calculate_mordred_descriptors(mol, descriptor_types, include_3d)
            descriptors_result.update(mordred_descriptors)
        
        return descriptors_result
    
    def _calculate_rdkit_descriptors(self, 
                                   mol: Chem.Mol,
                                   descriptor_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """Calculate RDKit descriptors"""
        result = {}
        
        descriptors_to_calc = self.rdkit_descriptors
        if descriptor_types:
            descriptors_to_calc = {k: v for k, v in self.rdkit_descriptors.items() if k in descriptor_types}
        
        for name, func in descriptors_to_calc.items():
            try:
                value = func(mol)
                result[f"RDKit_{name}"] = value
            except Exception as e:
                logger.warning(f"Error calculating {name}: {e}")
                result[f"RDKit_{name}"] = None
        
        return result
    
    def _calculate_mordred_descriptors(self, 
                                     mol: Chem.Mol,
                                     descriptor_types: Optional[List[str]] = None,
                                     include_3d: bool = False) -> Dict[str, Any]:
        """Calculate Mordred descriptors"""
        try:
            # Calculate all descriptors
            desc_values = self.mordred_calculator(mol)
            
            result = {}
            for desc, value in zip(self.mordred_calculator.descriptors, desc_values):
                desc_name = str(desc)
                
                # Skip 3D descriptors if not requested
                if not include_3d and '3D' in desc_name:
                    continue
                
                # Filter by descriptor types if specified
                if descriptor_types and not any(dt in desc_name for dt in descriptor_types):
                    continue
                
                # Convert value to appropriate type
                if value is None or np.isnan(float(value)) if isinstance(value, (int, float)) else False:
                    result[f"Mordred_{desc_name}"] = None
                else:
                    result[f"Mordred_{desc_name}"] = float(value) if isinstance(value, (int, float)) else value
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating Mordred descriptors: {e}")
            return {}
    
    def _results_to_csv(self, results: List[Dict[str, Any]]) -> str:
        """Convert results to CSV format"""
        if not results:
            return ""
        
        # Get all descriptor columns
        all_columns = set()
        for result in results:
            if result.get("success", False):
                all_columns.update(result.keys())
        
        # Remove metadata columns for CSV
        descriptor_columns = sorted([col for col in all_columns 
                                   if col not in ['success', 'error', 'input_structure', 'input_format']])
        
        # Create CSV
        output = StringIO()
        writer = csv.writer(output)
        
        # Write header
        header = ['index', 'canonical_smiles', 'success'] + descriptor_columns
        writer.writerow(header)
        
        # Write data
        for result in results:
            row = [
                result.get('index', ''),
                result.get('canonical_smiles', ''),
                result.get('success', False)
            ]
            
            for col in descriptor_columns:
                row.append(result.get(col, ''))
            
            writer.writerow(row)
        
        return output.getvalue()
    
    async def get_available_descriptors(self) -> Dict[str, Any]:
        """Get list of available descriptors"""
        rdkit_desc = list(self.rdkit_descriptors.keys())
        
        mordred_desc = []
        if self.use_mordred and self.mordred_calculator:
            mordred_desc = [str(desc) for desc in self.mordred_calculator.descriptors]
        
        return {
            "rdkit_descriptors": {
                "count": len(rdkit_desc),
                "names": rdkit_desc[:50]  # First 50 for preview
            },
            "mordred_descriptors": {
                "count": len(mordred_desc),
                "names": mordred_desc[:50]  # First 50 for preview
            },
            "total_available": len(rdkit_desc) + len(mordred_desc),
            "supports_3d": self.use_mordred
        }
    
    async def calculate_qsar_descriptors(self, 
                                       structures: List[Dict[str, str]],
                                       qsar_type: str = "general") -> Dict[str, Any]:
        """
        Calculate specific descriptor sets optimized for QSAR modeling
        
        Args:
            structures: List of structures
            qsar_type: Type of QSAR model ("general", "admet", "toxicity", "solubility")
        """
        # Define descriptor sets for different QSAR types
        qsar_descriptor_sets = {
            "general": [
                "MolWt", "LogP", "NumHDonors", "NumHAcceptors", "TPSA", "NumRotatableBonds",
                "NumAromaticRings", "NumSaturatedRings", "FractionCsp3", "HallKierAlpha"
            ],
            "admet": [
                "MolWt", "LogP", "NumHDonors", "NumHAcceptors", "TPSA", "NumRotatableBonds",
                "LabuteASA", "BalabanJ", "BertzCT", "Ipc"
            ],
            "toxicity": [
                "MolWt", "LogP", "TPSA", "NumAromaticRings", "fr_Ar_N", "fr_halogen",
                "SlogP_VSA", "SMR_VSA", "PEOE_VSA", "EState_VSA"
            ],
            "solubility": [
                "MolWt", "LogP", "NumHDonors", "NumHAcceptors", "TPSA", "NumRotatableBonds",
                "LabuteASA", "MolMR", "FractionCsp3"
            ]
        }
        
        descriptor_types = qsar_descriptor_sets.get(qsar_type, qsar_descriptor_sets["general"])
        
        return await self.batch_calculate_descriptors(
            structures=structures,
            descriptor_types=descriptor_types,
            include_3d=False,
            return_format="json"
        )
    
    def export_descriptor_definitions(self) -> Dict[str, Any]:
        """Export definitions and descriptions of available descriptors"""
        definitions = {
            "rdkit_descriptors": {},
            "mordred_descriptors": {},
            "metadata": {
                "export_time": pd.Timestamp.now().isoformat(),
                "total_descriptors": len(self.rdkit_descriptors)
            }
        }
        
        # RDKit descriptor definitions
        for name in self.rdkit_descriptors.keys():
            definitions["rdkit_descriptors"][name] = {
                "source": "RDKit",
                "description": f"RDKit descriptor: {name}",
                "type": "numeric"
            }
        
        # Mordred descriptor definitions (if available)
        if self.use_mordred and self.mordred_calculator:
            for desc in self.mordred_calculator.descriptors:
                desc_name = str(desc)
                definitions["mordred_descriptors"][desc_name] = {
                    "source": "Mordred",
                    "description": f"Mordred descriptor: {desc_name}",
                    "type": "numeric",
                    "requires_3d": "3D" in desc_name
                }
            
            definitions["metadata"]["total_descriptors"] += len(self.mordred_calculator.descriptors)
        
        return definitions

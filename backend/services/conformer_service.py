"""
3D Conformer Generation Service

Generates 3D molecular conformers using RDKit's ETKDG algorithm.
Provides structures for interactive 3D visualization and export.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import tempfile
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem, rdMolAlign, rdMolDescriptors, rdDistGeom
import numpy as np

logger = logging.getLogger(__name__)

class ConformerService:
    """Service for generating 3D molecular conformers"""
    
    def __init__(self, n_workers: int = 4):
        self.n_workers = n_workers
        self.executor = ThreadPoolExecutor(max_workers=n_workers)
        
        # Default ETKDG parameters
        self.default_params = rdDistGeom.ETKDGv3()
        self.default_params.randomSeed = 42
        self.default_params.useRandomCoords = True
        self.default_params.numThreads = 0  # Use all available threads
    
    async def generate_conformer(self,
                               structure: str,
                               input_format: str = "smiles",
                               num_conformers: int = 1,
                               optimize: bool = True,
                               force_field: str = "UFF") -> Dict[str, Any]:
        """
        Generate 3D conformer(s) for a single structure
        
        Args:
            structure: Chemical structure (SMILES, MOL block, etc.)
            input_format: Format of input
            num_conformers: Number of conformers to generate
            optimize: Whether to optimize geometry with force field
            force_field: Force field to use ("UFF", "MMFF94", "MMFF94s")
            
        Returns:
            Dict containing 3D conformer data
        """
        try:
            # Parse structure
            mol = self._parse_structure(structure, input_format)
            if mol is None:
                return {"error": "Invalid chemical structure", "success": False}
            
            # Generate conformers
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                self._generate_mol_conformers,
                mol, num_conformers, optimize, force_field
            )
            
            if not result["success"]:
                return result
            
            # Add metadata
            canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
            result.update({
                "canonical_smiles": canonical_smiles,
                "input_structure": structure,
                "input_format": input_format,
                "num_requested": num_conformers,
                "optimization_used": optimize,
                "force_field": force_field if optimize else None
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating conformer: {e}")
            return {"error": str(e), "success": False}
    
    async def batch_generate_conformers(self,
                                      structures: List[Dict[str, str]],
                                      num_conformers: int = 1,
                                      optimize: bool = True) -> Dict[str, Any]:
        """
        Generate conformers for multiple structures in batch
        
        Args:
            structures: List of structure dicts
            num_conformers: Number of conformers per structure
            optimize: Whether to optimize geometries
            
        Returns:
            Batch results
        """
        try:
            tasks = []
            for i, item in enumerate(structures):
                task = self.generate_conformer(
                    item.get('structure', ''),
                    item.get('input_format', 'smiles'),
                    num_conformers,
                    optimize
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
            
            return {
                "results": processed_results,
                "total_structures": len(structures),
                "successful": len([r for r in processed_results if r.get("success", False)]),
                "failed": len([r for r in processed_results if not r.get("success", False)])
            }
            
        except Exception as e:
            logger.error(f"Error in batch conformer generation: {e}")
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
    
    def _generate_mol_conformers(self,
                               mol: Chem.Mol,
                               num_conformers: int,
                               optimize: bool,
                               force_field: str) -> Dict[str, Any]:
        """Generate conformers for a molecule (runs in thread)"""
        try:
            # Add hydrogens
            mol_with_h = Chem.AddHs(mol)
            
            # Generate conformers
            if num_conformers == 1:
                conf_ids = [AllChem.EmbedMolecule(mol_with_h, self.default_params)]
            else:
                conf_ids = AllChem.EmbedMultipleConfs(
                    mol_with_h, 
                    numConfs=num_conformers,
                    params=self.default_params
                )
            
            # Check if embedding was successful
            valid_conf_ids = [cid for cid in conf_ids if cid >= 0]
            if not valid_conf_ids:
                return {
                    "error": "Failed to generate any conformers",
                    "success": False
                }
            
            # Optimize conformers if requested
            if optimize:
                self._optimize_conformers(mol_with_h, valid_conf_ids, force_field)
            
            # Extract conformer data
            conformers_data = self._extract_conformer_data(mol_with_h, valid_conf_ids)
            
            # Calculate conformer properties
            properties = self._calculate_conformer_properties(mol_with_h, valid_conf_ids)
            
            return {
                "success": True,
                "num_generated": len(valid_conf_ids),
                "conformers": conformers_data,
                "properties": properties,
                "mol_block_3d": Chem.MolToMolBlock(mol_with_h, confId=valid_conf_ids[0]),
                "sdf_data": self._generate_sdf_data(mol_with_h, valid_conf_ids)
            }
            
        except Exception as e:
            logger.error(f"Error in conformer generation: {e}")
            return {"error": str(e), "success": False}
    
    def _optimize_conformers(self, mol: Chem.Mol, conf_ids: List[int], force_field: str):
        """Optimize conformer geometries with force field"""
        try:
            for conf_id in conf_ids:
                if force_field.upper() == "UFF":
                    AllChem.UFFOptimizeMolecule(mol, confId=conf_id)
                elif force_field.upper() in ["MMFF94", "MMFF94S"]:
                    AllChem.MMFFOptimizeMolecule(mol, confId=conf_id)
                else:
                    # Default to UFF
                    AllChem.UFFOptimizeMolecule(mol, confId=conf_id)
        except Exception as e:
            logger.warning(f"Error optimizing conformers: {e}")
    
    def _extract_conformer_data(self, mol: Chem.Mol, conf_ids: List[int]) -> List[Dict[str, Any]]:
        """Extract coordinates and properties from conformers"""
        conformers_data = []
        
        for i, conf_id in enumerate(conf_ids):
            try:
                conf = mol.GetConformer(conf_id)
                positions = conf.GetPositions()
                
                # Get atom information
                atoms = []
                for j, atom in enumerate(mol.GetAtoms()):
                    atoms.append({
                        "element": atom.GetSymbol(),
                        "atomic_number": atom.GetAtomicNum(),
                        "x": float(positions[j][0]),
                        "y": float(positions[j][1]),
                        "z": float(positions[j][2]),
                        "formal_charge": atom.GetFormalCharge()
                    })
                
                # Get bond information
                bonds = []
                for bond in mol.GetBonds():
                    bonds.append({
                        "atom1": bond.GetBeginAtomIdx(),
                        "atom2": bond.GetEndAtomIdx(),
                        "bond_type": str(bond.GetBondType()),
                        "is_aromatic": bond.GetIsAromatic()
                    })
                
                conformers_data.append({
                    "conformer_id": conf_id,
                    "conformer_index": i,
                    "atoms": atoms,
                    "bonds": bonds,
                    "num_atoms": len(atoms),
                    "num_bonds": len(bonds)
                })
                
            except Exception as e:
                logger.error(f"Error extracting conformer {conf_id}: {e}")
                continue
        
        return conformers_data
    
    def _calculate_conformer_properties(self, mol: Chem.Mol, conf_ids: List[int]) -> Dict[str, Any]:
        """Calculate properties for conformers"""
        properties = {
            "energies": [],
            "rms_matrix": [],
            "geometric_properties": []
        }
        
        try:
            # Calculate energies (if force field available)
            for conf_id in conf_ids:
                try:
                    # UFF energy
                    ff = AllChem.UFFGetMoleculeForceField(mol, confId=conf_id)
                    if ff:
                        energy = ff.CalcEnergy()
                        properties["energies"].append({
                            "conformer_id": conf_id,
                            "uff_energy": energy
                        })
                    else:
                        properties["energies"].append({
                            "conformer_id": conf_id,
                            "uff_energy": None
                        })
                except:
                    properties["energies"].append({
                        "conformer_id": conf_id,
                        "uff_energy": None
                    })
            
            # Calculate RMS matrix between conformers
            if len(conf_ids) > 1:
                rms_matrix = []
                for i, conf_id1 in enumerate(conf_ids):
                    rms_row = []
                    for j, conf_id2 in enumerate(conf_ids):
                        if i == j:
                            rms_row.append(0.0)
                        else:
                            try:
                                rms = rdMolAlign.GetBestRMS(mol, mol, conf_id1, conf_id2)
                                rms_row.append(rms)
                            except:
                                rms_row.append(None)
                    rms_matrix.append(rms_row)
                properties["rms_matrix"] = rms_matrix
            
            # Calculate geometric properties
            for conf_id in conf_ids:
                try:
                    conf = mol.GetConformer(conf_id)
                    positions = conf.GetPositions()
                    
                    # Calculate radius of gyration
                    center = np.mean(positions, axis=0)
                    distances = np.linalg.norm(positions - center, axis=1)
                    radius_of_gyration = np.sqrt(np.mean(distances**2))
                    
                    # Calculate span (max distance between any two atoms)
                    max_distance = 0
                    for i in range(len(positions)):
                        for j in range(i+1, len(positions)):
                            dist = np.linalg.norm(positions[i] - positions[j])
                            max_distance = max(max_distance, dist)
                    
                    properties["geometric_properties"].append({
                        "conformer_id": conf_id,
                        "radius_of_gyration": radius_of_gyration,
                        "molecular_span": max_distance,
                        "center_of_mass": center.tolist()
                    })
                    
                except Exception as e:
                    logger.error(f"Error calculating geometric properties: {e}")
                    properties["geometric_properties"].append({
                        "conformer_id": conf_id,
                        "radius_of_gyration": None,
                        "molecular_span": None,
                        "center_of_mass": None
                    })
            
        except Exception as e:
            logger.error(f"Error calculating conformer properties: {e}")
        
        return properties
    
    def _generate_sdf_data(self, mol: Chem.Mol, conf_ids: List[int]) -> str:
        """Generate SDF data containing all conformers"""
        try:
            sdf_blocks = []
            for conf_id in conf_ids:
                mol_block = Chem.MolToMolBlock(mol, confId=conf_id)
                sdf_blocks.append(mol_block)
            
            return "$$$$\n".join(sdf_blocks) + "\n$$$$"
            
        except Exception as e:
            logger.error(f"Error generating SDF data: {e}")
            return ""
    
    async def align_conformers(self,
                             structure: str,
                             input_format: str = "smiles",
                             num_conformers: int = 5) -> Dict[str, Any]:
        """
        Generate multiple conformers and align them to the first one
        
        Args:
            structure: Chemical structure
            input_format: Format of input
            num_conformers: Number of conformers to generate
            
        Returns:
            Aligned conformers data
        """
        try:
            # Generate conformers
            result = await self.generate_conformer(
                structure, input_format, num_conformers, optimize=True
            )
            
            if not result["success"]:
                return result
            
            # Parse structure again for alignment
            mol = self._parse_structure(structure, input_format)
            mol_with_h = Chem.AddHs(mol)
            
            # Re-generate for alignment (this is a bit redundant but ensures consistency)
            conf_ids = AllChem.EmbedMultipleConfs(mol_with_h, numConfs=num_conformers, params=self.default_params)
            valid_conf_ids = [cid for cid in conf_ids if cid >= 0]
            
            if len(valid_conf_ids) < 2:
                return result  # No alignment needed for single conformer
            
            # Align all conformers to the first one
            loop = asyncio.get_event_loop()
            alignment_result = await loop.run_in_executor(
                self.executor,
                self._align_conformers_to_reference,
                mol_with_h, valid_conf_ids
            )
            
            result.update(alignment_result)
            return result
            
        except Exception as e:
            logger.error(f"Error in conformer alignment: {e}")
            return {"error": str(e), "success": False}
    
    def _align_conformers_to_reference(self, mol: Chem.Mol, conf_ids: List[int]) -> Dict[str, Any]:
        """Align conformers to reference (first conformer)"""
        try:
            reference_id = conf_ids[0]
            alignment_results = []
            
            for conf_id in conf_ids[1:]:
                try:
                    rms = rdMolAlign.AlignMol(mol, mol, conf_id, reference_id)
                    alignment_results.append({
                        "conformer_id": conf_id,
                        "reference_id": reference_id,
                        "rms_after_alignment": rms
                    })
                except Exception as e:
                    logger.error(f"Error aligning conformer {conf_id}: {e}")
                    alignment_results.append({
                        "conformer_id": conf_id,
                        "reference_id": reference_id,
                        "rms_after_alignment": None,
                        "error": str(e)
                    })
            
            return {
                "alignment_performed": True,
                "reference_conformer": reference_id,
                "alignment_results": alignment_results,
                "aligned_sdf": self._generate_sdf_data(mol, conf_ids)
            }
            
        except Exception as e:
            logger.error(f"Error in alignment process: {e}")
            return {"alignment_performed": False, "error": str(e)}
    
    async def export_conformers(self,
                              structure: str,
                              input_format: str = "smiles",
                              num_conformers: int = 1,
                              export_format: str = "sdf") -> Dict[str, Any]:
        """
        Generate conformers and export in specified format
        
        Args:
            structure: Chemical structure
            input_format: Format of input
            num_conformers: Number of conformers
            export_format: Export format ("sdf", "mol2", "pdb", "xyz")
            
        Returns:
            Export data
        """
        try:
            # Generate conformers
            result = await self.generate_conformer(
                structure, input_format, num_conformers, optimize=True
            )
            
            if not result["success"]:
                return result
            
            # Export in requested format
            loop = asyncio.get_event_loop()
            export_result = await loop.run_in_executor(
                self.executor,
                self._export_in_format,
                structure, input_format, num_conformers, export_format
            )
            
            result.update(export_result)
            return result
            
        except Exception as e:
            logger.error(f"Error exporting conformers: {e}")
            return {"error": str(e), "success": False}
    
    def _export_in_format(self,
                         structure: str,
                         input_format: str,
                         num_conformers: int,
                         export_format: str) -> Dict[str, Any]:
        """Export conformers in specified format"""
        try:
            mol = self._parse_structure(structure, input_format)
            mol_with_h = Chem.AddHs(mol)
            
            # Generate conformers
            if num_conformers == 1:
                conf_ids = [AllChem.EmbedMolecule(mol_with_h, self.default_params)]
            else:
                conf_ids = AllChem.EmbedMultipleConfs(mol_with_h, numConfs=num_conformers, params=self.default_params)
            
            valid_conf_ids = [cid for cid in conf_ids if cid >= 0]
            
            if not valid_conf_ids:
                return {"export_success": False, "error": "No valid conformers generated"}
            
            # Optimize
            for conf_id in valid_conf_ids:
                AllChem.UFFOptimizeMolecule(mol_with_h, confId=conf_id)
            
            # Export based on format
            export_data = ""
            
            if export_format.lower() == "sdf":
                export_data = self._generate_sdf_data(mol_with_h, valid_conf_ids)
            elif export_format.lower() == "mol2":
                # Note: RDKit doesn't directly support MOL2, would need additional library
                export_data = "MOL2 export not implemented"
            elif export_format.lower() == "pdb":
                # Generate PDB-like format
                export_data = self._generate_pdb_data(mol_with_h, valid_conf_ids[0])
            elif export_format.lower() == "xyz":
                export_data = self._generate_xyz_data(mol_with_h, valid_conf_ids[0])
            else:
                return {"export_success": False, "error": f"Unsupported format: {export_format}"}
            
            return {
                "export_success": True,
                "export_format": export_format,
                "export_data": export_data,
                "num_conformers_exported": len(valid_conf_ids)
            }
            
        except Exception as e:
            logger.error(f"Error in format export: {e}")
            return {"export_success": False, "error": str(e)}
    
    def _generate_pdb_data(self, mol: Chem.Mol, conf_id: int) -> str:
        """Generate PDB-like format data"""
        try:
            conf = mol.GetConformer(conf_id)
            positions = conf.GetPositions()
            
            pdb_lines = []
            pdb_lines.append("HEADER    CONFORMER GENERATED BY RDKIT")
            
            for i, atom in enumerate(mol.GetAtoms()):
                x, y, z = positions[i]
                atom_line = f"ATOM  {i+1:5d}  {atom.GetSymbol():<3} MOL A   1    {x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00           {atom.GetSymbol()}"
                pdb_lines.append(atom_line)
            
            pdb_lines.append("END")
            return "\n".join(pdb_lines)
            
        except Exception as e:
            logger.error(f"Error generating PDB data: {e}")
            return ""
    
    def _generate_xyz_data(self, mol: Chem.Mol, conf_id: int) -> str:
        """Generate XYZ format data"""
        try:
            conf = mol.GetConformer(conf_id)
            positions = conf.GetPositions()
            
            xyz_lines = []
            xyz_lines.append(str(mol.GetNumAtoms()))
            xyz_lines.append("Generated by RDKit")
            
            for i, atom in enumerate(mol.GetAtoms()):
                x, y, z = positions[i]
                xyz_lines.append(f"{atom.GetSymbol()} {x:12.6f} {y:12.6f} {z:12.6f}")
            
            return "\n".join(xyz_lines)
            
        except Exception as e:
            logger.error(f"Error generating XYZ data: {e}")
            return ""

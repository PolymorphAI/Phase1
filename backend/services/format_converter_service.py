"""
Chemical Format Converter Service

Converts between various chemical file formats including SMILES, MOL, SDF, InChI, etc.
Supports both single molecule and batch conversions.
"""

import logging
from typing import Dict, List, Optional, Any, Union
import asyncio
from concurrent.futures import ThreadPoolExecutor
import tempfile
from pathlib import Path
import json
import csv
from io import StringIO, BytesIO

from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors
import pandas as pd

logger = logging.getLogger(__name__)

class FormatConverterService:
    """Service for converting between chemical file formats"""
    
    def __init__(self, n_workers: int = 4):
        self.n_workers = n_workers
        self.executor = ThreadPoolExecutor(max_workers=n_workers)
        
        # Supported formats
        self.input_formats = {
            'smiles': 'SMILES string',
            'mol': 'MDL MOL format',
            'sdf': 'Structure Data Format',
            'inchi': 'InChI string',
            'inchikey': 'InChI Key',
            'json': 'JSON format with molecular data'
        }
        
        self.output_formats = {
            'smiles': 'SMILES string',
            'mol': 'MDL MOL format', 
            'sdf': 'Structure Data Format',
            'inchi': 'InChI string',
            'inchikey': 'InChI Key',
            'json': 'JSON format with molecular data',
            'csv': 'CSV format with multiple representations',
            'xlsx': 'Excel format with multiple representations'
        }
    
    async def convert_structure(self,
                              structure: str,
                              input_format: str,
                              output_format: str,
                              include_metadata: bool = True,
                              validate: bool = True) -> Dict[str, Any]:
        """
        Convert a single chemical structure between formats
        
        Args:
            structure: Input chemical structure
            input_format: Format of input structure
            output_format: Desired output format
            include_metadata: Whether to include molecular metadata
            validate: Whether to validate the structure
            
        Returns:
            Conversion result with converted structure
        """
        try:
            # Validate input format
            if input_format.lower() not in self.input_formats:
                return {
                    "error": f"Unsupported input format: {input_format}",
                    "supported_inputs": list(self.input_formats.keys()),
                    "success": False
                }
            
            # Validate output format
            if output_format.lower() not in self.output_formats:
                return {
                    "error": f"Unsupported output format: {output_format}",
                    "supported_outputs": list(self.output_formats.keys()),
                    "success": False
                }
            
            # Parse input structure
            mol = await self._parse_structure_async(structure, input_format)
            if mol is None:
                return {
                    "error": "Failed to parse input structure",
                    "input_structure": structure,
                    "input_format": input_format,
                    "success": False
                }
            
            # Validate structure if requested
            if validate:
                validation_result = self._validate_molecule(mol)
                if not validation_result["valid"]:
                    return {
                        "error": f"Structure validation failed: {validation_result['error']}",
                        "validation_details": validation_result,
                        "success": False
                    }
            
            # Convert to output format
            loop = asyncio.get_event_loop()
            conversion_result = await loop.run_in_executor(
                self.executor,
                self._convert_molecule,
                mol, output_format, include_metadata
            )
            
            if not conversion_result["success"]:
                return conversion_result
            
            # Add conversion metadata
            result = {
                "success": True,
                "input_format": input_format,
                "output_format": output_format,
                "converted_structure": conversion_result["converted_structure"],
                "conversion_time": conversion_result.get("conversion_time"),
            }
            
            if include_metadata:
                result["metadata"] = conversion_result.get("metadata", {})
            
            return result
            
        except Exception as e:
            logger.error(f"Error in structure conversion: {e}")
            return {"error": str(e), "success": False}
    
    async def batch_convert(self,
                          structures: List[Dict[str, str]],
                          output_format: str,
                          include_metadata: bool = True,
                          return_as_file: bool = False) -> Union[Dict[str, Any], str]:
        """
        Convert multiple structures in batch
        
        Args:
            structures: List of dicts with 'structure' and 'input_format'
            output_format: Desired output format for all structures
            include_metadata: Whether to include molecular metadata
            return_as_file: Whether to return as downloadable file content
            
        Returns:
            Batch conversion results
        """
        try:
            # Process conversions in parallel
            tasks = []
            for i, item in enumerate(structures):
                task = self.convert_structure(
                    item.get('structure', ''),
                    item.get('input_format', 'smiles'),
                    output_format,
                    include_metadata,
                    validate=True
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
            
            # Generate file content if requested
            if return_as_file:
                file_content = self._generate_file_content(processed_results, output_format)
                return {
                    "file_content": file_content,
                    "file_format": output_format,
                    "total_structures": len(structures),
                    "successful_conversions": len([r for r in processed_results if r.get("success", False)]),
                    "failed_conversions": len([r for r in processed_results if not r.get("success", False)])
                }
            
            return {
                "results": processed_results,
                "output_format": output_format,
                "total_structures": len(structures),
                "successful_conversions": len([r for r in processed_results if r.get("success", False)]),
                "failed_conversions": len([r for r in processed_results if not r.get("success", False)])
            }
            
        except Exception as e:
            logger.error(f"Error in batch conversion: {e}")
            return {"error": str(e), "success": False}
    
    async def _parse_structure_async(self, structure: str, input_format: str) -> Optional[Chem.Mol]:
        """Parse structure asynchronously"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self._parse_structure,
            structure, input_format
        )
    
    def _parse_structure(self, structure: str, input_format: str) -> Optional[Chem.Mol]:
        """Parse structure string into RDKit molecule"""
        try:
            format_lower = input_format.lower()
            
            if format_lower == 'smiles':
                mol = Chem.MolFromSmiles(structure.strip())
            elif format_lower == 'mol':
                mol = Chem.MolFromMolBlock(structure)
            elif format_lower == 'sdf':
                # For SDF, try to get the first molecule
                supplier = Chem.SDMolSupplier()
                supplier.SetData(structure)
                mol = next(supplier) if supplier else None
            elif format_lower == 'inchi':
                mol = Chem.MolFromInchi(structure.strip())
            elif format_lower == 'inchikey':
                # InChI Key cannot be directly converted to molecule
                # Would need database lookup
                return None
            elif format_lower == 'json':
                # Parse JSON structure
                try:
                    data = json.loads(structure)
                    if 'smiles' in data:
                        mol = Chem.MolFromSmiles(data['smiles'])
                    elif 'mol_block' in data:
                        mol = Chem.MolFromMolBlock(data['mol_block'])
                    else:
                        return None
                except json.JSONDecodeError:
                    return None
            else:
                # Try to auto-detect format
                mol = Chem.MolFromSmiles(structure)
                if mol is None:
                    mol = Chem.MolFromMolBlock(structure)
                if mol is None:
                    mol = Chem.MolFromInchi(structure)
            
            if mol is not None:
                try:
                    Chem.SanitizeMol(mol)
                except:
                    return None
                    
            return mol
            
        except Exception as e:
            logger.error(f"Error parsing structure: {e}")
            return None
    
    def _validate_molecule(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Validate RDKit molecule"""
        try:
            if mol is None:
                return {"valid": False, "error": "Null molecule"}
            
            # Basic validation
            if mol.GetNumAtoms() == 0:
                return {"valid": False, "error": "No atoms in molecule"}
            
            # Check for problematic structures
            warnings = []
            
            # Check molecular weight
            mw = rdMolDescriptors.CalcExactMolWt(mol)
            if mw > 2000:
                warnings.append("Very large molecule (MW > 2000)")
            
            # Check atom count
            num_atoms = mol.GetNumAtoms()
            if num_atoms > 200:
                warnings.append("Many atoms (> 200)")
            
            # Check for unusual elements
            unusual_elements = []
            for atom in mol.GetAtoms():
                atomic_num = atom.GetAtomicNum()
                if atomic_num > 86:  # Beyond Radon
                    unusual_elements.append(atom.GetSymbol())
            
            if unusual_elements:
                warnings.append(f"Unusual elements: {', '.join(set(unusual_elements))}")
            
            return {
                "valid": True,
                "warnings": warnings,
                "molecular_weight": mw,
                "atom_count": num_atoms
            }
            
        except Exception as e:
            return {"valid": False, "error": str(e)}
    
    def _convert_molecule(self, mol: Chem.Mol, output_format: str, include_metadata: bool) -> Dict[str, Any]:
        """Convert molecule to specified format"""
        try:
            import time
            start_time = time.time()
            
            format_lower = output_format.lower()
            converted_structure = ""
            
            if format_lower == 'smiles':
                converted_structure = Chem.MolToSmiles(mol, canonical=True)
            elif format_lower == 'mol':
                converted_structure = Chem.MolToMolBlock(mol)
            elif format_lower == 'sdf':
                converted_structure = Chem.MolToMolBlock(mol)
            elif format_lower == 'inchi':
                converted_structure = Chem.MolToInchi(mol)
            elif format_lower == 'inchikey':
                inchi = Chem.MolToInchi(mol)
                converted_structure = Chem.InchiToInchiKey(inchi)
            elif format_lower == 'json':
                converted_structure = self._generate_json_format(mol, include_metadata)
            elif format_lower in ['csv', 'xlsx']:
                converted_structure = self._generate_tabular_format(mol, format_lower, include_metadata)
            else:
                return {"success": False, "error": f"Unsupported output format: {output_format}"}
            
            end_time = time.time()
            
            result = {
                "success": True,
                "converted_structure": converted_structure,
                "conversion_time": end_time - start_time
            }
            
            if include_metadata:
                result["metadata"] = self._generate_metadata(mol)
            
            return result
            
        except Exception as e:
            logger.error(f"Error converting molecule: {e}")
            return {"success": False, "error": str(e)}
    
    def _generate_json_format(self, mol: Chem.Mol, include_metadata: bool) -> str:
        """Generate JSON format representation"""
        try:
            data = {
                "smiles": Chem.MolToSmiles(mol, canonical=True),
                "mol_block": Chem.MolToMolBlock(mol),
            }
            
            try:
                data["inchi"] = Chem.MolToInchi(mol)
                data["inchi_key"] = Chem.InchiToInchiKey(data["inchi"])
            except:
                data["inchi"] = None
                data["inchi_key"] = None
            
            if include_metadata:
                data["metadata"] = self._generate_metadata(mol)
            
            return json.dumps(data, indent=2)
            
        except Exception as e:
            logger.error(f"Error generating JSON format: {e}")
            return "{}"
    
    def _generate_tabular_format(self, mol: Chem.Mol, format_type: str, include_metadata: bool) -> str:
        """Generate CSV or Excel format representation"""
        try:
            # Create base data
            data = {
                "SMILES": Chem.MolToSmiles(mol, canonical=True),
                "Molecular_Formula": rdMolDescriptors.CalcMolFormula(mol),
                "Molecular_Weight": rdMolDescriptors.CalcExactMolWt(mol),
            }
            
            try:
                inchi = Chem.MolToInchi(mol)
                data["InChI"] = inchi
                data["InChI_Key"] = Chem.InchiToInchiKey(inchi)
            except:
                data["InChI"] = ""
                data["InChI_Key"] = ""
            
            if include_metadata:
                metadata = self._generate_metadata(mol)
                data.update(metadata)
            
            if format_type == 'csv':
                output = StringIO()
                writer = csv.DictWriter(output, fieldnames=data.keys())
                writer.writeheader()
                writer.writerow(data)
                return output.getvalue()
            else:  # xlsx
                df = pd.DataFrame([data])
                output = BytesIO()
                df.to_excel(output, index=False)
                return output.getvalue().decode('latin-1')  # For text representation
                
        except Exception as e:
            logger.error(f"Error generating tabular format: {e}")
            return ""
    
    def _generate_metadata(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Generate molecular metadata"""
        try:
            metadata = {
                "molecular_formula": rdMolDescriptors.CalcMolFormula(mol),
                "molecular_weight": rdMolDescriptors.CalcExactMolWt(mol),
                "atom_count": mol.GetNumAtoms(),
                "bond_count": mol.GetNumBonds(),
                "ring_count": rdMolDescriptors.CalcNumRings(mol),
                "aromatic_ring_count": rdMolDescriptors.CalcNumAromaticRings(mol),
                "rotatable_bond_count": rdMolDescriptors.CalcNumRotatableBonds(mol),
                "h_bond_donors": rdMolDescriptors.CalcNumHBD(mol),
                "h_bond_acceptors": rdMolDescriptors.CalcNumHBA(mol),
                "heavy_atom_count": mol.GetNumHeavyAtoms(),
                "formal_charge": Chem.rdmolops.GetFormalCharge(mol)
            }
            
            # Calculate additional properties
            try:
                metadata["tpsa"] = rdMolDescriptors.CalcTPSA(mol)
                metadata["logp"] = rdMolDescriptors.CalcCrippenDescriptors(mol)[0]
            except:
                metadata["tpsa"] = None
                metadata["logp"] = None
            
            # Get atom types
            atom_symbols = [atom.GetSymbol() for atom in mol.GetAtoms()]
            unique_atoms = list(set(atom_symbols))
            metadata["unique_atoms"] = unique_atoms
            metadata["atom_counts"] = {symbol: atom_symbols.count(symbol) for symbol in unique_atoms}
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error generating metadata: {e}")
            return {}
    
    def _generate_file_content(self, results: List[Dict[str, Any]], output_format: str) -> str:
        """Generate file content for batch results"""
        try:
            format_lower = output_format.lower()
            
            if format_lower == 'sdf':
                # Combine all SDF blocks
                sdf_blocks = []
                for result in results:
                    if result.get("success", False):
                        structure = result.get("converted_structure", "")
                        if structure:
                            sdf_blocks.append(structure)
                return "\n$$$$\n".join(sdf_blocks) + "\n$$$$"
            
            elif format_lower == 'smiles':
                # Create SMILES file
                lines = []
                for result in results:
                    if result.get("success", False):
                        smiles = result.get("converted_structure", "")
                        index = result.get("index", "")
                        if smiles:
                            lines.append(f"{smiles}\tMol_{index}")
                return "\n".join(lines)
            
            elif format_lower == 'csv':
                # Create comprehensive CSV
                output = StringIO()
                
                # Collect all successful results
                successful_results = [r for r in results if r.get("success", False)]
                
                if not successful_results:
                    return "No successful conversions"
                
                # Get all possible columns
                all_columns = set(['index', 'converted_structure'])
                for result in successful_results:
                    if 'metadata' in result:
                        all_columns.update(result['metadata'].keys())
                
                all_columns = sorted(list(all_columns))
                
                writer = csv.writer(output)
                writer.writerow(all_columns)
                
                for result in successful_results:
                    row = []
                    for col in all_columns:
                        if col == 'converted_structure':
                            row.append(result.get('converted_structure', ''))
                        elif col == 'index':
                            row.append(result.get('index', ''))
                        elif 'metadata' in result:
                            row.append(result['metadata'].get(col, ''))
                        else:
                            row.append('')
                    writer.writerow(row)
                
                return output.getvalue()
            
            elif format_lower == 'json':
                # Return JSON array
                return json.dumps(results, indent=2)
            
            else:
                return f"File generation not implemented for format: {output_format}"
                
        except Exception as e:
            logger.error(f"Error generating file content: {e}")
            return f"Error generating file: {str(e)}"
    
    async def get_supported_formats(self) -> Dict[str, Any]:
        """Get list of supported input and output formats"""
        return {
            "input_formats": self.input_formats,
            "output_formats": self.output_formats,
            "conversion_features": {
                "batch_conversion": True,
                "metadata_inclusion": True,
                "structure_validation": True,
                "file_export": True
            }
        }
    
    async def validate_conversion_chain(self, format_chain: List[str]) -> Dict[str, Any]:
        """
        Validate a chain of format conversions (e.g., SMILES -> MOL -> SDF)
        
        Args:
            format_chain: List of formats in conversion order
            
        Returns:
            Validation result
        """
        try:
            if len(format_chain) < 2:
                return {"valid": False, "error": "Chain must have at least 2 formats"}
            
            # Check if all formats are supported
            unsupported = []
            for fmt in format_chain:
                if fmt not in self.input_formats and fmt not in self.output_formats:
                    unsupported.append(fmt)
            
            if unsupported:
                return {
                    "valid": False,
                    "error": f"Unsupported formats: {unsupported}",
                    "supported_formats": list(set(list(self.input_formats.keys()) + list(self.output_formats.keys())))
                }
            
            # Check for problematic conversions
            warnings = []
            
            # InChI Key cannot be used as input (except for database lookup)
            if 'inchikey' in format_chain[:-1]:
                warnings.append("InChI Key cannot be converted to other formats directly")
            
            # Check for lossy conversions
            if 'smiles' in format_chain and format_chain.index('smiles') < len(format_chain) - 1:
                next_idx = format_chain.index('smiles') + 1
                if next_idx < len(format_chain) and format_chain[next_idx] in ['mol', 'sdf']:
                    warnings.append("SMILES to 3D format conversion will generate coordinates")
            
            return {
                "valid": True,
                "warnings": warnings,
                "chain_length": len(format_chain),
                "estimated_time": len(format_chain) * 0.1  # Rough estimate
            }
            
        except Exception as e:
            return {"valid": False, "error": str(e)}
    
    async def perform_chain_conversion(self,
                                     structure: str,
                                     format_chain: List[str]) -> Dict[str, Any]:
        """
        Perform a chain of format conversions
        
        Args:
            structure: Initial structure
            format_chain: List of formats to convert through
            
        Returns:
            Chain conversion result
        """
        try:
            # Validate chain first
            validation = await self.validate_conversion_chain(format_chain)
            if not validation["valid"]:
                return validation
            
            current_structure = structure
            current_format = format_chain[0]
            conversion_history = []
            
            for i in range(1, len(format_chain)):
                target_format = format_chain[i]
                
                # Perform conversion
                result = await self.convert_structure(
                    current_structure,
                    current_format,
                    target_format,
                    include_metadata=False,
                    validate=True
                )
                
                if not result["success"]:
                    return {
                        "success": False,
                        "error": f"Conversion failed at step {i}: {current_format} -> {target_format}",
                        "failed_step": i,
                        "conversion_history": conversion_history,
                        "step_error": result.get("error", "Unknown error")
                    }
                
                # Update for next iteration
                current_structure = result["converted_structure"]
                current_format = target_format
                
                conversion_history.append({
                    "step": i,
                    "from_format": format_chain[i-1],
                    "to_format": target_format,
                    "success": True
                })
            
            return {
                "success": True,
                "final_structure": current_structure,
                "final_format": format_chain[-1],
                "chain_length": len(format_chain),
                "conversion_history": conversion_history,
                "warnings": validation.get("warnings", [])
            }
            
        except Exception as e:
            logger.error(f"Error in chain conversion: {e}")
            return {"success": False, "error": str(e)}

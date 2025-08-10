"""
Structure Search and Similarity Service

Provides substructure search and similarity search capabilities using RDKit.
Implements fast indexing for large molecular databases.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import pickle
from pathlib import Path
import time

from rdkit import Chem
from rdkit.Chem import rdSubstructLibrary, AllChem, DataStructs, rdMolDescriptors
from rdkit import rdBase
import numpy as np

logger = logging.getLogger(__name__)

class SearchService:
    """Service for molecular structure search and similarity"""
    
    def __init__(self, 
                 n_workers: int = 4,
                 fingerprint_type: str = "morgan",
                 fingerprint_size: int = 2048):
        self.n_workers = n_workers
        self.executor = ThreadPoolExecutor(max_workers=n_workers)
        self.fingerprint_type = fingerprint_type
        self.fingerprint_size = fingerprint_size
        
        # Initialize libraries
        self.substructure_library = None
        self.molecule_database = []
        self.fingerprint_database = []
        self.molecule_metadata = []
        self.is_indexed = False
        
        # Auto-initialize with sample molecules
        self._initialize_sample_database()
        
        # Search statistics
        self.search_stats = {
            "total_searches": 0,
            "substructure_searches": 0,
            "similarity_searches": 0,
            "average_search_time": 0.0
        }
        
        # Similarity thresholds
        self.similarity_thresholds = {
            "very_high": 0.9,
            "high": 0.8,
            "medium": 0.7,
            "low": 0.6,
            "very_low": 0.5
        }
    
    async def initialize_database(self, 
                                molecules: List[Dict[str, Any]],
                                rebuild_index: bool = False) -> Dict[str, Any]:
        """
        Initialize molecular database for searching
        
        Args:
            molecules: List of molecule dicts with 'smiles', 'id', and optional metadata
            rebuild_index: Whether to rebuild existing index
            
        Returns:
            Initialization result
        """
        try:
            if self.is_indexed and not rebuild_index:
                return {
                    "success": True,
                    "message": "Database already indexed",
                    "molecule_count": len(self.molecule_database)
                }
            
            logger.info(f"Initializing database with {len(molecules)} molecules")
            start_time = time.time()
            
            # Clear existing data
            self.molecule_database = []
            self.fingerprint_database = []
            self.molecule_metadata = []
            
            # Process molecules
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                self._build_database,
                molecules
            )
            
            if not result["success"]:
                return result
            
            # Build substructure library
            await self._build_substructure_library()
            
            self.is_indexed = True
            end_time = time.time()
            
            return {
                "success": True,
                "molecules_processed": len(self.molecule_database),
                "molecules_failed": result["failed_count"],
                "fingerprints_generated": len(self.fingerprint_database),
                "indexing_time": end_time - start_time,
                "fingerprint_type": self.fingerprint_type,
                "fingerprint_size": self.fingerprint_size
            }
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            return {"success": False, "error": str(e)}
    
    def _build_database(self, molecules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build molecular database (runs in thread)"""
        try:
            failed_count = 0
            
            for i, mol_data in enumerate(molecules):
                try:
                    smiles = mol_data.get('smiles', '')
                    mol_id = mol_data.get('id', f'mol_{i}')
                    
                    # Parse molecule
                    mol = Chem.MolFromSmiles(smiles)
                    if mol is None:
                        failed_count += 1
                        continue
                    
                    # Sanitize
                    Chem.SanitizeMol(mol)
                    
                    # Generate fingerprint
                    fingerprint = self._generate_fingerprint(mol)
                    if fingerprint is None:
                        failed_count += 1
                        continue
                    
                    # Store data
                    self.molecule_database.append(mol)
                    self.fingerprint_database.append(fingerprint)
                    
                    # Store metadata
                    metadata = {
                        'id': mol_id,
                        'smiles': Chem.MolToSmiles(mol, canonical=True),
                        'molecular_weight': rdMolDescriptors.CalcExactMolWt(mol),
                        'atom_count': mol.GetNumAtoms(),
                        'bond_count': mol.GetNumBonds()
                    }
                    
                    # Add custom metadata if provided
                    if 'metadata' in mol_data:
                        metadata.update(mol_data['metadata'])
                    
                    self.molecule_metadata.append(metadata)
                    
                except Exception as e:
                    logger.warning(f"Failed to process molecule {i}: {e}")
                    failed_count += 1
                    continue
            
            return {
                "success": True,
                "processed_count": len(self.molecule_database),
                "failed_count": failed_count
            }
            
        except Exception as e:
            logger.error(f"Error building database: {e}")
            return {"success": False, "error": str(e)}
    
    async def _build_substructure_library(self):
        """Build RDKit substructure library for fast substructure search"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                self._create_substructure_library
            )
        except Exception as e:
            logger.error(f"Error building substructure library: {e}")
    
    def _create_substructure_library(self):
        """Create RDKit substructure library (runs in thread)"""
        try:
            # Create library
            self.substructure_library = rdSubstructLibrary.SubstructLibrary()
            
            # Add molecules to library
            for mol in self.molecule_database:
                self.substructure_library.AddMol(mol)
            
            logger.info(f"Substructure library built with {len(self.molecule_database)} molecules")
            
        except Exception as e:
            logger.error(f"Error creating substructure library: {e}")
            self.substructure_library = None
    
    def _generate_fingerprint(self, mol: Chem.Mol) -> Optional[Any]:
        """Generate molecular fingerprint"""
        try:
            if self.fingerprint_type.lower() == "morgan":
                return AllChem.GetMorganFingerprintAsBitVect(
                    mol, 2, nBits=self.fingerprint_size
                )
            elif self.fingerprint_type.lower() == "maccs":
                return AllChem.GetMACCSKeysFingerprint(mol)
            elif self.fingerprint_type.lower() == "rdkit":
                return Chem.RDKFingerprint(mol, fpSize=self.fingerprint_size)
            elif self.fingerprint_type.lower() == "atompair":
                return AllChem.GetAtomPairFingerprint(mol)
            else:
                # Default to Morgan
                return AllChem.GetMorganFingerprintAsBitVect(
                    mol, 2, nBits=self.fingerprint_size
                )
        except Exception as e:
            logger.error(f"Error generating fingerprint: {e}")
            return None
    
    async def substructure_search(self,
                                query_structure: str,
                                input_format: str = "smiles",
                                max_results: int = 100,
                                include_metadata: bool = True) -> Dict[str, Any]:
        """
        Perform substructure search
        
        Args:
            query_structure: Query structure (SMILES, MOL, etc.)
            input_format: Format of query structure
            max_results: Maximum number of results to return
            include_metadata: Whether to include molecule metadata
            
        Returns:
            Search results
        """
        try:
            start_time = time.time()
            
            if not self.is_indexed:
                return {
                    "success": False,
                    "error": "Database not indexed. Call initialize_database first."
                }
            
            # Parse query structure
            query_mol = self._parse_structure(query_structure, input_format)
            if query_mol is None:
                return {
                    "success": False,
                    "error": "Invalid query structure"
                }
            
            # Perform search
            loop = asyncio.get_event_loop()
            matches = await loop.run_in_executor(
                self.executor,
                self._perform_substructure_search,
                query_mol, max_results
            )
            
            # Format results
            results = self._format_search_results(matches, include_metadata)
            
            end_time = time.time()
            search_time = end_time - start_time
            
            # Update statistics
            self.search_stats["total_searches"] += 1
            self.search_stats["substructure_searches"] += 1
            self._update_average_search_time(search_time)
            
            return {
                "success": True,
                "query_structure": query_structure,
                "query_format": input_format,
                "matches_found": len(results),
                "search_time": search_time,
                "results": results[:max_results]
            }
            
        except Exception as e:
            logger.error(f"Error in substructure search: {e}")
            return {"success": False, "error": str(e)}
    
    def _perform_substructure_search(self, query_mol: Chem.Mol, max_results: int) -> List[int]:
        """Perform substructure search (runs in thread)"""
        try:
            if self.substructure_library is not None:
                # Use fast substructure library
                matches = self.substructure_library.GetMatches(query_mol, maxResults=max_results)
                return list(matches)
            else:
                # Fallback to manual search
                matches = []
                for i, mol in enumerate(self.molecule_database):
                    if mol.HasSubstructMatch(query_mol):
                        matches.append(i)
                        if len(matches) >= max_results:
                            break
                return matches
                
        except Exception as e:
            logger.error(f"Error performing substructure search: {e}")
            return []
    
    async def similarity_search(self,
                              query_structure: str,
                              input_format: str = "smiles",
                              similarity_threshold: float = 0.7,
                              max_results: int = 100,
                              include_metadata: bool = True,
                              similarity_metric: str = "tanimoto") -> Dict[str, Any]:
        """
        Perform similarity search
        
        Args:
            query_structure: Query structure
            input_format: Format of query structure
            similarity_threshold: Minimum similarity threshold (0.0-1.0)
            max_results: Maximum number of results
            include_metadata: Whether to include metadata
            similarity_metric: Similarity metric ("tanimoto", "dice", "cosine")
            
        Returns:
            Similarity search results
        """
        try:
            start_time = time.time()
            
            if not self.is_indexed:
                return {
                    "success": False,
                    "error": "Database not indexed. Call initialize_database first."
                }
            
            # Parse query structure
            query_mol = self._parse_structure(query_structure, input_format)
            if query_mol is None:
                return {
                    "success": False,
                    "error": "Invalid query structure"
                }
            
            # Generate query fingerprint
            query_fp = self._generate_fingerprint(query_mol)
            if query_fp is None:
                return {
                    "success": False,
                    "error": "Could not generate fingerprint for query structure"
                }
            
            # Perform similarity search
            loop = asyncio.get_event_loop()
            similarities = await loop.run_in_executor(
                self.executor,
                self._perform_similarity_search,
                query_fp, similarity_threshold, similarity_metric
            )
            
            # Sort by similarity (descending)
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            # Limit results
            similarities = similarities[:max_results]
            
            # Format results
            results = self._format_similarity_results(similarities, include_metadata)
            
            end_time = time.time()
            search_time = end_time - start_time
            
            # Update statistics
            self.search_stats["total_searches"] += 1
            self.search_stats["similarity_searches"] += 1
            self._update_average_search_time(search_time)
            
            return {
                "success": True,
                "query_structure": query_structure,
                "query_format": input_format,
                "similarity_threshold": similarity_threshold,
                "similarity_metric": similarity_metric,
                "matches_found": len(results),
                "search_time": search_time,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return {"success": False, "error": str(e)}
    
    def _perform_similarity_search(self,
                                 query_fp: Any,
                                 threshold: float,
                                 metric: str) -> List[Tuple[int, float]]:
        """Perform similarity search (runs in thread)"""
        try:
            similarities = []
            
            # Choose similarity function
            if metric.lower() == "tanimoto":
                sim_func = DataStructs.TanimotoSimilarity
            elif metric.lower() == "dice":
                sim_func = DataStructs.DiceSimilarity
            elif metric.lower() == "cosine":
                sim_func = DataStructs.CosineSimilarity
            else:
                sim_func = DataStructs.TanimotoSimilarity
            
            # Calculate similarities
            for i, fp in enumerate(self.fingerprint_database):
                try:
                    similarity = sim_func(query_fp, fp)
                    if similarity >= threshold:
                        similarities.append((i, similarity))
                except Exception as e:
                    logger.warning(f"Error calculating similarity for molecule {i}: {e}")
                    continue
            
            return similarities
            
        except Exception as e:
            logger.error(f"Error in similarity calculation: {e}")
            return []
    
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
    
    def _format_search_results(self, matches: List[int], include_metadata: bool) -> List[Dict[str, Any]]:
        """Format substructure search results"""
        results = []
        
        for match_idx in matches:
            try:
                result = {
                    "index": match_idx,
                    "smiles": self.molecule_metadata[match_idx]["smiles"],
                    "id": self.molecule_metadata[match_idx]["id"]
                }
                
                if include_metadata:
                    result["metadata"] = self.molecule_metadata[match_idx]
                
                results.append(result)
                
            except IndexError:
                logger.warning(f"Invalid match index: {match_idx}")
                continue
        
        return results
    
    def _format_similarity_results(self, 
                                 similarities: List[Tuple[int, float]],
                                 include_metadata: bool) -> List[Dict[str, Any]]:
        """Format similarity search results"""
        results = []
        
        for match_idx, similarity in similarities:
            try:
                result = {
                    "index": match_idx,
                    "smiles": self.molecule_metadata[match_idx]["smiles"],
                    "id": self.molecule_metadata[match_idx]["id"],
                    "similarity": round(similarity, 4)
                }
                
                if include_metadata:
                    result["metadata"] = self.molecule_metadata[match_idx]
                
                results.append(result)
                
            except IndexError:
                logger.warning(f"Invalid match index: {match_idx}")
                continue
        
        return results
    
    def _update_average_search_time(self, search_time: float):
        """Update average search time statistics"""
        total_searches = self.search_stats["total_searches"]
        current_avg = self.search_stats["average_search_time"]
        
        # Calculate running average
        new_avg = ((current_avg * (total_searches - 1)) + search_time) / total_searches
        self.search_stats["average_search_time"] = new_avg
    
    async def combined_search(self,
                            query_structure: str,
                            input_format: str = "smiles",
                            similarity_threshold: float = 0.7,
                            max_results: int = 100,
                            include_substructure: bool = True,
                            include_similarity: bool = True) -> Dict[str, Any]:
        """
        Perform combined substructure and similarity search
        
        Args:
            query_structure: Query structure
            input_format: Format of query structure
            similarity_threshold: Minimum similarity threshold
            max_results: Maximum results per search type
            include_substructure: Whether to include substructure search
            include_similarity: Whether to include similarity search
            
        Returns:
            Combined search results
        """
        try:
            start_time = time.time()
            results = {}
            
            # Perform searches in parallel
            tasks = []
            
            if include_substructure:
                task_sub = self.substructure_search(
                    query_structure, input_format, max_results, True
                )
                tasks.append(("substructure", task_sub))
            
            if include_similarity:
                task_sim = self.similarity_search(
                    query_structure, input_format, similarity_threshold, max_results, True
                )
                tasks.append(("similarity", task_sim))
            
            # Execute searches
            search_results = []
            for search_type, task in tasks:
                result = await task
                search_results.append((search_type, result))
            
            # Combine results
            for search_type, result in search_results:
                if result["success"]:
                    results[search_type] = result
                else:
                    results[search_type] = {"success": False, "error": result.get("error", "Unknown error")}
            
            end_time = time.time()
            
            return {
                "success": True,
                "query_structure": query_structure,
                "query_format": input_format,
                "total_search_time": end_time - start_time,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error in combined search: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_database_info(self) -> Dict[str, Any]:
        """Get information about the molecular database"""
        try:
            if not self.is_indexed:
                return {
                    "indexed": False,
                    "message": "Database not indexed"
                }
            
            # Calculate database statistics
            molecular_weights = [meta["molecular_weight"] for meta in self.molecule_metadata]
            atom_counts = [meta["atom_count"] for meta in self.molecule_metadata]
            
            return {
                "indexed": True,
                "molecule_count": len(self.molecule_database),
                "fingerprint_type": self.fingerprint_type,
                "fingerprint_size": self.fingerprint_size,
                "statistics": {
                    "molecular_weight": {
                        "min": min(molecular_weights) if molecular_weights else 0,
                        "max": max(molecular_weights) if molecular_weights else 0,
                        "average": sum(molecular_weights) / len(molecular_weights) if molecular_weights else 0
                    },
                    "atom_count": {
                        "min": min(atom_counts) if atom_counts else 0,
                        "max": max(atom_counts) if atom_counts else 0,
                        "average": sum(atom_counts) / len(atom_counts) if atom_counts else 0
                    }
                },
                "search_statistics": self.search_stats,
                "substructure_library_available": self.substructure_library is not None
            }
            
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {"success": False, "error": str(e)}
    
    async def save_database(self, file_path: str) -> Dict[str, Any]:
        """Save molecular database to file"""
        try:
            if not self.is_indexed:
                return {"success": False, "error": "No database to save"}
            
            database_data = {
                "molecules": self.molecule_metadata,
                "fingerprint_type": self.fingerprint_type,
                "fingerprint_size": self.fingerprint_size,
                "search_stats": self.search_stats
            }
            
            # Save to file
            with open(file_path, 'w') as f:
                json.dump(database_data, f, indent=2)
            
            return {
                "success": True,
                "file_path": file_path,
                "molecules_saved": len(self.molecule_metadata)
            }
            
        except Exception as e:
            logger.error(f"Error saving database: {e}")
            return {"success": False, "error": str(e)}
    
    async def load_database_from_file(self, file_path: str) -> Dict[str, Any]:
        """Load molecular database from file"""
        try:
            with open(file_path, 'r') as f:
                database_data = json.load(f)
            
            molecules = database_data.get("molecules", [])
            self.fingerprint_type = database_data.get("fingerprint_type", "morgan")
            self.fingerprint_size = database_data.get("fingerprint_size", 2048)
            self.search_stats = database_data.get("search_stats", self.search_stats)
            
            # Reinitialize database
            result = await self.initialize_database(molecules, rebuild_index=True)
            
            return result
            
        except Exception as e:
            logger.error(f"Error loading database: {e}")
            return {"success": False, "error": str(e)}

    def _initialize_sample_database(self):
        """Initialize database with sample molecules for demo purposes"""
        try:
            sample_molecules = [
                {"smiles": "CCO", "id": "ethanol", "metadata": {"name": "Ethanol", "type": "alcohol"}},
                {"smiles": "CC(=O)O", "id": "acetic_acid", "metadata": {"name": "Acetic Acid", "type": "acid"}},
                {"smiles": "CC(=O)C", "id": "acetone", "metadata": {"name": "Acetone", "type": "ketone"}},
                {"smiles": "CCOC", "id": "ethyl_ether", "metadata": {"name": "Diethyl Ether", "type": "ether"}},
                {"smiles": "CC(C)O", "id": "isopropanol", "metadata": {"name": "Isopropanol", "type": "alcohol"}},
                {"smiles": "CCCC", "id": "butane", "metadata": {"name": "Butane", "type": "alkane"}},
                {"smiles": "c1ccccc1", "id": "benzene", "metadata": {"name": "Benzene", "type": "aromatic"}},
                {"smiles": "CCc1ccccc1", "id": "ethylbenzene", "metadata": {"name": "Ethylbenzene", "type": "aromatic"}},
                {"smiles": "CC(C)(C)c1ccccc1", "id": "t_butylbenzene", "metadata": {"name": "t-Butylbenzene", "type": "aromatic"}},
                {"smiles": "CC(=O)OC", "id": "methyl_acetate", "metadata": {"name": "Methyl Acetate", "type": "ester"}},
                {"smiles": "CCN(CC)CC", "id": "triethylamine", "metadata": {"name": "Triethylamine", "type": "amine"}},
                {"smiles": "CC(C)CC", "id": "isobutane", "metadata": {"name": "Isobutane", "type": "alkane"}},
                {"smiles": "CC(C)C", "id": "isobutane", "metadata": {"name": "Isobutane", "type": "alkane"}},
                {"smiles": "CC(C)(C)C", "id": "neopentane", "metadata": {"name": "Neopentane", "type": "alkane"}},
                {"smiles": "CC(C)(C)CC", "id": "isopentane", "metadata": {"name": "Isopentane", "type": "alkane"}},
                {"smiles": "CC(C)(C)CCC", "id": "isohexane", "metadata": {"name": "Isohexane", "type": "alkane"}},
                {"smiles": "CC(C)(C)CCCC", "id": "isoheptane", "metadata": {"name": "Isoheptane", "type": "alkane"}},
                {"smiles": "CC(C)(C)CCCCC", "id": "isooctane", "metadata": {"name": "Isooctane", "type": "alkane"}},
                {"smiles": "CC(C)(C)CCCCCC", "id": "isononane", "metadata": {"name": "Isononane", "type": "alkane"}},
                {"smiles": "CC(C)(C)CCCCCCC", "id": "isodecane", "metadata": {"name": "Isodecane", "type": "alkane"}}
            ]
            
            # Build database synchronously for initialization
            result = self._build_database(sample_molecules)
            if result["success"]:
                # Build substructure library
                self._create_substructure_library()
                self.is_indexed = True
                logger.info(f"Sample database initialized with {len(self.molecule_database)} molecules")
            else:
                logger.warning("Failed to initialize sample database")
                
        except Exception as e:
            logger.error(f"Error initializing sample database: {e}")

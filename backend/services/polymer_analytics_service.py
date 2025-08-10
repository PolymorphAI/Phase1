"""
Polymer Analytics Service

Advanced analytics for polymer properties, comparison, and optimization.
Integrates with existing polymer generation and prediction models.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime

from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors, AllChem
from ..models.gnn_model import DegradabilityPredictor
from ..models.polymer_generator import PolymerGenerator

logger = logging.getLogger(__name__)

class PolymerAnalyticsService:
    """Service for advanced polymer analytics and optimization"""
    
    def __init__(self, n_workers: int = 4):
        self.n_workers = n_workers
        self.executor = ThreadPoolExecutor(max_workers=n_workers)
        
        # Initialize models
        self.predictor = DegradabilityPredictor()
        self.generator = PolymerGenerator()
        
        # Analytics cache
        self.analytics_cache = {}
        
        # Comparison metrics
        self.comparison_metrics = {
            'degradability': {'weight': 0.3, 'higher_better': True},
            'synthesizability': {'weight': 0.25, 'higher_better': True},
            'molecular_weight': {'weight': 0.15, 'higher_better': False},
            'kill_switch_presence': {'weight': 0.2, 'higher_better': True},
            'complexity': {'weight': 0.1, 'higher_better': False}
        }
    
    async def analyze_polymer(self, 
                            smiles: str,
                            include_predictions: bool = True,
                            include_descriptors: bool = True,
                            include_safety: bool = True) -> Dict[str, Any]:
        """
        Comprehensive analysis of a single polymer
        
        Args:
            smiles: SMILES string of the polymer
            include_predictions: Whether to include ML predictions
            include_descriptors: Whether to include molecular descriptors
            include_safety: Whether to include safety analysis
            
        Returns:
            Complete polymer analysis
        """
        try:
            # Check cache first
            cache_key = f"{smiles}_{include_predictions}_{include_descriptors}_{include_safety}"
            if cache_key in self.analytics_cache:
                result = self.analytics_cache[cache_key].copy()
                result["from_cache"] = True
                return result
            
            start_time = datetime.now()
            
            # Parse molecule
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return {"error": "Invalid SMILES string", "success": False}
            
            # Run analysis in parallel
            tasks = []
            
            # Basic properties (always included)
            tasks.append(("basic_properties", self._analyze_basic_properties(mol)))
            
            # Predictions
            if include_predictions:
                tasks.append(("predictions", self._analyze_predictions(smiles)))
            
            # Descriptors
            if include_descriptors:
                tasks.append(("descriptors", self._analyze_descriptors(mol)))
            
            # Safety analysis
            if include_safety:
                tasks.append(("safety", self._analyze_safety(mol, smiles)))
            
            # Execute all tasks
            results = {}
            for task_name, task in tasks:
                try:
                    result = await task
                    results[task_name] = result
                except Exception as e:
                    logger.error(f"Error in {task_name} analysis: {e}")
                    results[task_name] = {"error": str(e), "success": False}
            
            # Calculate overall scores
            overall_scores = self._calculate_overall_scores(results)
            
            # Compile final result
            analysis_result = {
                "smiles": smiles,
                "canonical_smiles": Chem.MolToSmiles(mol, canonical=True),
                "analysis_timestamp": start_time.isoformat(),
                "analysis_time": (datetime.now() - start_time).total_seconds(),
                "success": True,
                **results,
                "overall_scores": overall_scores
            }
            
            # Cache result
            self.analytics_cache[cache_key] = analysis_result.copy()
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error in polymer analysis: {e}")
            return {"error": str(e), "success": False}
    
    async def _analyze_basic_properties(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Analyze basic molecular properties"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._compute_basic_properties,
                mol
            )
        except Exception as e:
            logger.error(f"Error in basic properties analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _compute_basic_properties(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Compute basic molecular properties (runs in thread)"""
        try:
            properties = {
                "molecular_weight": rdMolDescriptors.CalcExactMolWt(mol),
                "molecular_formula": rdMolDescriptors.CalcMolFormula(mol),
                "atom_count": mol.GetNumAtoms(),
                "bond_count": mol.GetNumBonds(),
                "heavy_atom_count": mol.GetNumHeavyAtoms(),
                "ring_count": rdMolDescriptors.CalcNumRings(mol),
                "aromatic_ring_count": rdMolDescriptors.CalcNumAromaticRings(mol),
                "saturated_ring_count": rdMolDescriptors.CalcNumSaturatedRings(mol),
                "rotatable_bond_count": rdMolDescriptors.CalcNumRotatableBonds(mol),
                "h_bond_donors": rdMolDescriptors.CalcNumHBD(mol),
                "h_bond_acceptors": rdMolDescriptors.CalcNumHBA(mol),
                "formal_charge": Chem.rdmolops.GetFormalCharge(mol),
                "tpsa": rdMolDescriptors.CalcTPSA(mol)
            }
            
            # Calculate complexity score
            complexity = self._calculate_complexity_score(mol)
            properties["complexity_score"] = complexity
            
            # Calculate drug-likeness indicators
            properties["lipinski_violations"] = self._count_lipinski_violations(properties)
            properties["rule_of_five_compliant"] = properties["lipinski_violations"] == 0
            
            return {"success": True, **properties}
            
        except Exception as e:
            logger.error(f"Error computing basic properties: {e}")
            return {"error": str(e), "success": False}
    
    def _calculate_complexity_score(self, mol: Chem.Mol) -> float:
        """Calculate molecular complexity score"""
        try:
            # Bertz complexity index
            complexity = rdMolDescriptors.BertzCT(mol)
            
            # Normalize to 0-1 scale (typical range 0-100)
            normalized_complexity = min(complexity / 100.0, 1.0)
            
            return normalized_complexity
            
        except Exception as e:
            logger.warning(f"Could not calculate complexity: {e}")
            return 0.0
    
    def _count_lipinski_violations(self, properties: Dict[str, Any]) -> int:
        """Count Lipinski Rule of Five violations"""
        violations = 0
        
        if properties["molecular_weight"] > 500:
            violations += 1
        if properties["h_bond_donors"] > 5:
            violations += 1
        if properties["h_bond_acceptors"] > 10:
            violations += 1
        
        try:
            # Estimate LogP (simplified)
            logp = (properties["molecular_weight"] - properties["tpsa"]) / 100.0
            if logp > 5:
                violations += 1
        except:
            pass
        
        return violations
    
    async def _analyze_predictions(self, smiles: str) -> Dict[str, Any]:
        """Analyze polymer using ML predictions"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._compute_predictions,
                smiles
            )
        except Exception as e:
            logger.error(f"Error in predictions analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _compute_predictions(self, smiles: str) -> Dict[str, Any]:
        """Compute ML predictions (runs in thread)"""
        try:
            # Get predictions from the model
            predictions = self.predictor.predict(smiles)
            
            # Check for kill switch
            has_kill_switch = self.generator.check_kill_switch(smiles)
            
            # Get detailed degradability analysis
            degradability_details = self.predictor.predict_degradability(smiles)
            
            return {
                "success": True,
                "degradability_score": predictions.get("degradability", 0.0),
                "synthesizability_score": predictions.get("synthesizability", 0.0),
                "has_kill_switch": has_kill_switch,
                "degradability_details": degradability_details,
                "prediction_confidence": self._estimate_prediction_confidence(smiles)
            }
            
        except Exception as e:
            logger.error(f"Error computing predictions: {e}")
            return {"error": str(e), "success": False}
    
    def _estimate_prediction_confidence(self, smiles: str) -> float:
        """Estimate confidence in predictions based on molecular features"""
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return 0.0
            
            # Factors affecting confidence
            confidence = 1.0
            
            # Molecular size (very large molecules may be less reliable)
            mw = rdMolDescriptors.CalcExactMolWt(mol)
            if mw > 1000:
                confidence *= 0.8
            elif mw > 2000:
                confidence *= 0.6
            
            # Unusual elements (rare elements may reduce confidence)
            unusual_elements = []
            for atom in mol.GetAtoms():
                if atom.GetAtomicNum() > 53:  # Beyond Iodine
                    unusual_elements.append(atom.GetSymbol())
            
            if unusual_elements:
                confidence *= 0.7
            
            # Complex ring systems
            ring_count = rdMolDescriptors.CalcNumRings(mol)
            if ring_count > 5:
                confidence *= 0.9
            
            return round(confidence, 3)
            
        except Exception as e:
            logger.warning(f"Could not estimate confidence: {e}")
            return 0.5
    
    async def _analyze_descriptors(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Analyze molecular descriptors"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._compute_descriptors,
                mol
            )
        except Exception as e:
            logger.error(f"Error in descriptors analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _compute_descriptors(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Compute molecular descriptors (runs in thread)"""
        try:
            descriptors = {}
            
            # Calculate key descriptors
            descriptor_functions = [
                ('MolLogP', Descriptors.MolLogP),
                ('MolMR', Descriptors.MolMR),
                ('TPSA', Descriptors.TPSA),
                ('NumRotatableBonds', Descriptors.NumRotatableBonds),
                ('NumHBD', Descriptors.NumHBD),
                ('NumHBA', Descriptors.NumHBA),
                ('NumAromaticRings', Descriptors.NumAromaticRings),
                ('NumSaturatedRings', Descriptors.NumSaturatedRings),
                ('RingCount', Descriptors.RingCount),
                ('FractionCsp3', Descriptors.FractionCsp3),
                ('HallKierAlpha', Descriptors.HallKierAlpha),
                ('Kappa1', Descriptors.Kappa1),
                ('Kappa2', Descriptors.Kappa2),
                ('Kappa3', Descriptors.Kappa3)
            ]
            
            for desc_name, desc_func in descriptor_functions:
                try:
                    descriptors[desc_name] = desc_func(mol)
                except Exception as e:
                    logger.warning(f"Could not calculate {desc_name}: {e}")
                    descriptors[desc_name] = None
            
            # Calculate fingerprint-based descriptors
            descriptors.update(self._calculate_fingerprint_descriptors(mol))
            
            return {"success": True, "descriptors": descriptors}
            
        except Exception as e:
            logger.error(f"Error computing descriptors: {e}")
            return {"error": str(e), "success": False}
    
    def _calculate_fingerprint_descriptors(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Calculate fingerprint-based descriptors"""
        try:
            fp_descriptors = {}
            
            # Morgan fingerprint diversity
            morgan_fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)
            fp_descriptors["morgan_fingerprint_density"] = morgan_fp.GetNumOnBits() / 1024.0
            
            # MACCS keys
            maccs_fp = AllChem.GetMACCSKeysFingerprint(mol)
            fp_descriptors["maccs_fingerprint_density"] = maccs_fp.GetNumOnBits() / 167.0
            
            return fp_descriptors
            
        except Exception as e:
            logger.warning(f"Could not calculate fingerprint descriptors: {e}")
            return {}
    
    async def _analyze_safety(self, mol: Chem.Mol, smiles: str) -> Dict[str, Any]:
        """Analyze safety and toxicity indicators"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._compute_safety_analysis,
                mol, smiles
            )
        except Exception as e:
            logger.error(f"Error in safety analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _compute_safety_analysis(self, mol: Chem.Mol, smiles: str) -> Dict[str, Any]:
        """Compute safety analysis (runs in thread)"""
        try:
            safety_analysis = {
                "alerts": [],
                "risk_score": 0.0,
                "recommendations": []
            }
            
            # Check for toxic functional groups
            toxic_patterns = {
                "nitro_group": "[N+](=O)[O-]",
                "azide": "N=[N+]=[N-]",
                "peroxide": "OO",
                "epoxide": "C1OC1",
                "aldehyde": "C=O",
                "halogen": "[F,Cl,Br,I]"
            }
            
            for pattern_name, smarts in toxic_patterns.items():
                pattern = Chem.MolFromSmarts(smarts)
                if pattern and mol.HasSubstructMatch(pattern):
                    matches = mol.GetSubstructMatches(pattern)
                    safety_analysis["alerts"].append({
                        "type": pattern_name,
                        "count": len(matches),
                        "severity": self._get_alert_severity(pattern_name)
                    })
                    safety_analysis["risk_score"] += len(matches) * self._get_alert_severity(pattern_name)
            
            # Check molecular weight (very large molecules may have different safety profiles)
            mw = rdMolDescriptors.CalcExactMolWt(mol)
            if mw > 1000:
                safety_analysis["alerts"].append({
                    "type": "large_molecule",
                    "value": mw,
                    "severity": 0.3
                })
                safety_analysis["risk_score"] += 0.3
            
            # Normalize risk score
            safety_analysis["risk_score"] = min(safety_analysis["risk_score"], 10.0) / 10.0
            
            # Generate recommendations
            if safety_analysis["risk_score"] > 0.7:
                safety_analysis["recommendations"].append("Consider structural modifications to reduce toxicity risk")
            if safety_analysis["risk_score"] > 0.5:
                safety_analysis["recommendations"].append("Perform detailed toxicity testing")
            if len(safety_analysis["alerts"]) == 0:
                safety_analysis["recommendations"].append("Structure appears to have low toxicity risk")
            
            return {"success": True, **safety_analysis}
            
        except Exception as e:
            logger.error(f"Error computing safety analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _get_alert_severity(self, alert_type: str) -> float:
        """Get severity score for safety alerts"""
        severity_map = {
            "nitro_group": 0.8,
            "azide": 0.9,
            "peroxide": 0.7,
            "epoxide": 0.5,
            "aldehyde": 0.3,
            "halogen": 0.2
        }
        return severity_map.get(alert_type, 0.5)
    
    def _calculate_overall_scores(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate overall polymer scores"""
        try:
            scores = {}
            
            # Performance score (based on predictions)
            if "predictions" in results and results["predictions"].get("success", False):
                pred = results["predictions"]
                performance_score = (
                    pred.get("degradability_score", 0) * 0.6 +
                    pred.get("synthesizability_score", 0) * 0.4
                )
                scores["performance_score"] = round(performance_score, 3)
            
            # Manufacturability score (based on complexity and synthesizability)
            if "basic_properties" in results and "predictions" in results:
                basic = results["basic_properties"]
                pred = results["predictions"]
                
                complexity_penalty = 1.0 - basic.get("complexity_score", 0.5)
                synthesizability = pred.get("synthesizability_score", 0.5)
                
                manufacturability = (complexity_penalty + synthesizability) / 2.0
                scores["manufacturability_score"] = round(manufacturability, 3)
            
            # Safety score (inverse of risk)
            if "safety" in results and results["safety"].get("success", False):
                safety = results["safety"]
                safety_score = 1.0 - safety.get("risk_score", 0.5)
                scores["safety_score"] = round(safety_score, 3)
            
            # Overall composite score
            if all(key in scores for key in ["performance_score", "manufacturability_score", "safety_score"]):
                composite_score = (
                    scores["performance_score"] * 0.4 +
                    scores["manufacturability_score"] * 0.35 +
                    scores["safety_score"] * 0.25
                )
                scores["composite_score"] = round(composite_score, 3)
            
            return scores
            
        except Exception as e:
            logger.error(f"Error calculating overall scores: {e}")
            return {}
    
    async def compare_polymers(self, 
                             polymer_data: List[Dict[str, Any]],
                             metrics: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Compare multiple polymers across various metrics
        
        Args:
            polymer_data: List of polymer dicts with 'smiles' and optional analysis data
            metrics: Specific metrics to compare (None = all available)
            
        Returns:
            Comparison results with rankings
        """
        try:
            if len(polymer_data) < 2:
                return {"error": "At least 2 polymers needed for comparison", "success": False}
            
            # Analyze polymers if needed
            analyzed_polymers = []
            for i, polymer in enumerate(polymer_data):
                if 'analysis' not in polymer:
                    # Perform full analysis
                    analysis = await self.analyze_polymer(polymer['smiles'])
                    if analysis.get("success", False):
                        polymer['analysis'] = analysis
                    else:
                        logger.warning(f"Could not analyze polymer {i}: {analysis.get('error', 'Unknown error')}")
                        continue
                
                analyzed_polymers.append(polymer)
            
            if len(analyzed_polymers) < 2:
                return {"error": "Not enough valid polymers for comparison", "success": False}
            
            # Perform comparison
            comparison_result = self._compare_polymer_analyses(analyzed_polymers, metrics)
            
            return {
                "success": True,
                "polymers_compared": len(analyzed_polymers),
                "comparison_metrics": metrics or list(self.comparison_metrics.keys()),
                **comparison_result
            }
            
        except Exception as e:
            logger.error(f"Error comparing polymers: {e}")
            return {"error": str(e), "success": False}
    
    def _compare_polymer_analyses(self, 
                                polymers: List[Dict[str, Any]], 
                                metrics: Optional[List[str]]) -> Dict[str, Any]:
        """Compare analyzed polymers"""
        try:
            comparison_data = []
            
            for i, polymer in enumerate(polymers):
                analysis = polymer['analysis']
                
                # Extract comparison values
                comparison_values = {
                    'index': i,
                    'smiles': polymer['smiles'],
                    'id': polymer.get('id', f'polymer_{i}')
                }
                
                # Basic properties
                if 'basic_properties' in analysis:
                    basic = analysis['basic_properties']
                    comparison_values.update({
                        'molecular_weight': basic.get('molecular_weight', 0),
                        'complexity': basic.get('complexity_score', 0)
                    })
                
                # Predictions
                if 'predictions' in analysis:
                    pred = analysis['predictions']
                    comparison_values.update({
                        'degradability': pred.get('degradability_score', 0),
                        'synthesizability': pred.get('synthesizability_score', 0),
                        'kill_switch_presence': 1.0 if pred.get('has_kill_switch', False) else 0.0
                    })
                
                # Overall scores
                if 'overall_scores' in analysis:
                    scores = analysis['overall_scores']
                    comparison_values.update({
                        'performance_score': scores.get('performance_score', 0),
                        'manufacturability_score': scores.get('manufacturability_score', 0),
                        'safety_score': scores.get('safety_score', 0),
                        'composite_score': scores.get('composite_score', 0)
                    })
                
                comparison_data.append(comparison_values)
            
            # Calculate rankings
            rankings = self._calculate_rankings(comparison_data, metrics)
            
            # Generate comparison summary
            summary = self._generate_comparison_summary(comparison_data, rankings)
            
            return {
                "comparison_data": comparison_data,
                "rankings": rankings,
                "summary": summary
            }
            
        except Exception as e:
            logger.error(f"Error in polymer comparison: {e}")
            return {"error": str(e)}
    
    def _calculate_rankings(self, 
                          comparison_data: List[Dict[str, Any]], 
                          metrics: Optional[List[str]]) -> Dict[str, Any]:
        """Calculate polymer rankings across metrics"""
        try:
            rankings = {}
            available_metrics = list(self.comparison_metrics.keys())
            
            # Use specified metrics or all available
            metrics_to_rank = metrics if metrics else available_metrics
            
            # Filter to available metrics
            metrics_to_rank = [m for m in metrics_to_rank if m in available_metrics]
            
            for metric in metrics_to_rank:
                if metric in comparison_data[0]:
                    # Sort polymers by metric
                    higher_better = self.comparison_metrics[metric]['higher_better']
                    sorted_polymers = sorted(
                        comparison_data,
                        key=lambda x: x.get(metric, 0),
                        reverse=higher_better
                    )
                    
                    # Create ranking
                    rankings[metric] = [
                        {
                            'rank': i + 1,
                            'index': polymer['index'],
                            'id': polymer['id'],
                            'value': polymer.get(metric, 0)
                        }
                        for i, polymer in enumerate(sorted_polymers)
                    ]
            
            # Calculate weighted composite ranking
            if len(rankings) > 1:
                composite_ranking = self._calculate_composite_ranking(comparison_data, rankings, metrics_to_rank)
                rankings['composite'] = composite_ranking
            
            return rankings
            
        except Exception as e:
            logger.error(f"Error calculating rankings: {e}")
            return {}
    
    def _calculate_composite_ranking(self, 
                                   comparison_data: List[Dict[str, Any]],
                                   rankings: Dict[str, Any],
                                   metrics: List[str]) -> List[Dict[str, Any]]:
        """Calculate weighted composite ranking"""
        try:
            composite_scores = []
            
            for polymer in comparison_data:
                total_score = 0.0
                total_weight = 0.0
                
                for metric in metrics:
                    if metric in polymer and metric in self.comparison_metrics:
                        value = polymer[metric]
                        weight = self.comparison_metrics[metric]['weight']
                        
                        # Normalize value to 0-1 scale
                        all_values = [p.get(metric, 0) for p in comparison_data]
                        min_val, max_val = min(all_values), max(all_values)
                        
                        if max_val > min_val:
                            normalized_value = (value - min_val) / (max_val - min_val)
                            if not self.comparison_metrics[metric]['higher_better']:
                                normalized_value = 1.0 - normalized_value
                        else:
                            normalized_value = 1.0
                        
                        total_score += normalized_value * weight
                        total_weight += weight
                
                final_score = total_score / total_weight if total_weight > 0 else 0.0
                
                composite_scores.append({
                    'index': polymer['index'],
                    'id': polymer['id'],
                    'composite_score': final_score
                })
            
            # Sort by composite score
            composite_scores.sort(key=lambda x: x['composite_score'], reverse=True)
            
            # Add ranks
            for i, item in enumerate(composite_scores):
                item['rank'] = i + 1
            
            return composite_scores
            
        except Exception as e:
            logger.error(f"Error calculating composite ranking: {e}")
            return []
    
    def _generate_comparison_summary(self, 
                                   comparison_data: List[Dict[str, Any]],
                                   rankings: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comparison summary statistics"""
        try:
            summary = {
                "best_performers": {},
                "statistics": {},
                "recommendations": []
            }
            
            # Find best performers in each category
            for metric, ranking in rankings.items():
                if ranking:
                    best = ranking[0]
                    summary["best_performers"][metric] = {
                        "polymer_id": best['id'],
                        "polymer_index": best['index'],
                        "value": best.get('value', best.get('composite_score', 0))
                    }
            
            # Calculate statistics for numeric metrics
            numeric_metrics = ['molecular_weight', 'degradability', 'synthesizability', 'composite_score']
            
            for metric in numeric_metrics:
                values = [p.get(metric, 0) for p in comparison_data if metric in p]
                if values:
                    summary["statistics"][metric] = {
                        "mean": np.mean(values),
                        "std": np.std(values),
                        "min": np.min(values),
                        "max": np.max(values),
                        "range": np.max(values) - np.min(values)
                    }
            
            # Generate recommendations
            if 'composite' in rankings and rankings['composite']:
                best_polymer = rankings['composite'][0]
                worst_polymer = rankings['composite'][-1]
                
                summary["recommendations"].append(
                    f"Polymer {best_polymer['id']} shows the best overall performance"
                )
                
                if len(rankings['composite']) > 2:
                    summary["recommendations"].append(
                        f"Consider optimizing polymer {worst_polymer['id']} for better performance"
                    )
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating comparison summary: {e}")
            return {}
    
    async def get_analytics_stats(self) -> Dict[str, Any]:
        """Get analytics service statistics"""
        return {
            "cache_size": len(self.analytics_cache),
            "comparison_metrics": self.comparison_metrics,
            "service_status": "active",
            "models_loaded": {
                "predictor": self.predictor is not None,
                "generator": self.generator is not None
            }
        }
    
    def clear_cache(self):
        """Clear analytics cache"""
        self.analytics_cache.clear()
        logger.info("Analytics cache cleared")

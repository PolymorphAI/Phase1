"""
Polymer Comparison Service

Advanced comparison and ranking of polymers based on multiple criteria.
Supports custom weighting, filtering, and statistical analysis.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
import asyncio
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class ComparisonService:
    """Service for advanced polymer comparison and ranking"""
    
    def __init__(self, n_workers: int = 4):
        self.n_workers = n_workers
        self.executor = ThreadPoolExecutor(max_workers=n_workers)
        
        # Default comparison criteria
        self.default_criteria = {
            'degradability_score': {'weight': 0.25, 'direction': 'maximize', 'importance': 'high'},
            'synthesizability_score': {'weight': 0.20, 'direction': 'maximize', 'importance': 'high'},
            'molecular_weight': {'weight': 0.15, 'direction': 'minimize', 'importance': 'medium'},
            'safety_score': {'weight': 0.20, 'direction': 'maximize', 'importance': 'high'},
            'complexity_score': {'weight': 0.10, 'direction': 'minimize', 'importance': 'medium'},
            'novelty_score': {'weight': 0.10, 'direction': 'maximize', 'importance': 'low'}
        }
        
        # Statistical methods available
        self.stat_methods = {
            'mean': np.mean,
            'median': np.median,
            'std': np.std,
            'min': np.min,
            'max': np.max,
            'percentile_25': lambda x: np.percentile(x, 25),
            'percentile_75': lambda x: np.percentile(x, 75)
        }
    
    async def compare_polymers(self,
                             polymers: List[Dict[str, Any]],
                             criteria: Optional[Dict[str, Dict[str, Any]]] = None,
                             method: str = 'weighted_score',
                             include_clustering: bool = False,
                             include_pca: bool = False) -> Dict[str, Any]:
        """
        Compare polymers using specified criteria and method
        
        Args:
            polymers: List of polymer data with properties
            criteria: Custom comparison criteria (None = use defaults)
            method: Comparison method ('weighted_score', 'rank_sum', 'topsis')
            include_clustering: Whether to perform clustering analysis
            include_pca: Whether to perform PCA analysis
            
        Returns:
            Comprehensive comparison results
        """
        try:
            if len(polymers) < 2:
                return {"error": "At least 2 polymers required for comparison", "success": False}
            
            # Use default criteria if none provided
            comparison_criteria = criteria or self.default_criteria
            
            # Validate and prepare data
            prepared_data = await self._prepare_comparison_data(polymers, comparison_criteria)
            if not prepared_data["success"]:
                return prepared_data
            
            # Perform comparison using specified method
            comparison_result = await self._perform_comparison(
                prepared_data["data"], 
                comparison_criteria, 
                method
            )
            
            # Add advanced analyses if requested
            if include_clustering:
                clustering_result = await self._perform_clustering_analysis(prepared_data["data"])
                comparison_result["clustering"] = clustering_result
            
            if include_pca:
                pca_result = await self._perform_pca_analysis(prepared_data["data"])
                comparison_result["pca"] = pca_result
            
            # Generate insights
            insights = self._generate_comparison_insights(
                comparison_result, 
                prepared_data["data"], 
                comparison_criteria
            )
            
            return {
                "success": True,
                "comparison_method": method,
                "criteria_used": comparison_criteria,
                "polymers_compared": len(polymers),
                "timestamp": datetime.now().isoformat(),
                **comparison_result,
                "insights": insights
            }
            
        except Exception as e:
            logger.error(f"Error in polymer comparison: {e}")
            return {"error": str(e), "success": False}
    
    async def _prepare_comparison_data(self, 
                                     polymers: List[Dict[str, Any]], 
                                     criteria: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Prepare and validate data for comparison"""
        try:
            prepared_polymers = []
            missing_data_report = {}
            
            for i, polymer in enumerate(polymers):
                polymer_data = {
                    'id': polymer.get('id', f'polymer_{i}'),
                    'smiles': polymer.get('smiles', ''),
                    'index': i
                }
                
                missing_criteria = []
                
                # Extract criteria values
                for criterion, config in criteria.items():
                    value = self._extract_criterion_value(polymer, criterion)
                    if value is not None:
                        polymer_data[criterion] = value
                    else:
                        missing_criteria.append(criterion)
                        polymer_data[criterion] = 0.0  # Default value
                
                if missing_criteria:
                    missing_data_report[polymer_data['id']] = missing_criteria
                
                prepared_polymers.append(polymer_data)
            
            return {
                "success": True,
                "data": prepared_polymers,
                "missing_data_report": missing_data_report,
                "criteria_count": len(criteria)
            }
            
        except Exception as e:
            logger.error(f"Error preparing comparison data: {e}")
            return {"success": False, "error": str(e)}
    
    def _extract_criterion_value(self, polymer: Dict[str, Any], criterion: str) -> Optional[float]:
        """Extract criterion value from polymer data"""
        try:
            # Direct property access
            if criterion in polymer:
                return float(polymer[criterion])
            
            # Nested access patterns
            nested_paths = [
                ['analysis', 'predictions', criterion],
                ['analysis', 'basic_properties', criterion],
                ['analysis', 'overall_scores', criterion],
                ['analysis', 'safety', criterion],
                ['predictions', criterion],
                ['properties', criterion]
            ]
            
            for path in nested_paths:
                current = polymer
                try:
                    for key in path:
                        current = current[key]
                    return float(current)
                except (KeyError, TypeError, ValueError):
                    continue
            
            # Special handling for derived metrics
            if criterion == 'safety_score':
                # Try to derive from risk_score
                risk_score = self._extract_criterion_value(polymer, 'risk_score')
                if risk_score is not None:
                    return 1.0 - risk_score
            
            return None
            
        except Exception as e:
            logger.warning(f"Error extracting {criterion}: {e}")
            return None
    
    async def _perform_comparison(self,
                                data: List[Dict[str, Any]],
                                criteria: Dict[str, Dict[str, Any]],
                                method: str) -> Dict[str, Any]:
        """Perform comparison using specified method"""
        try:
            loop = asyncio.get_event_loop()
            
            if method == 'weighted_score':
                return await loop.run_in_executor(
                    self.executor,
                    self._weighted_score_comparison,
                    data, criteria
                )
            elif method == 'rank_sum':
                return await loop.run_in_executor(
                    self.executor,
                    self._rank_sum_comparison,
                    data, criteria
                )
            elif method == 'topsis':
                return await loop.run_in_executor(
                    self.executor,
                    self._topsis_comparison,
                    data, criteria
                )
            else:
                return {"error": f"Unknown comparison method: {method}", "success": False}
                
        except Exception as e:
            logger.error(f"Error performing comparison: {e}")
            return {"error": str(e), "success": False}
    
    def _weighted_score_comparison(self,
                                 data: List[Dict[str, Any]],
                                 criteria: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Perform weighted score comparison"""
        try:
            results = []
            
            # Normalize criteria values
            normalized_data = self._normalize_criteria_values(data, criteria)
            
            for polymer in normalized_data:
                total_score = 0.0
                total_weight = 0.0
                criterion_scores = {}
                
                for criterion, config in criteria.items():
                    if criterion in polymer:
                        value = polymer[criterion]
                        weight = config.get('weight', 1.0)
                        
                        # Apply direction (maximize/minimize)
                        if config.get('direction', 'maximize') == 'minimize':
                            value = 1.0 - value
                        
                        weighted_value = value * weight
                        total_score += weighted_value
                        total_weight += weight
                        
                        criterion_scores[criterion] = {
                            'raw_value': polymer.get(f'{criterion}_raw', value),
                            'normalized_value': value,
                            'weighted_value': weighted_value,
                            'weight': weight
                        }
                
                final_score = total_score / total_weight if total_weight > 0 else 0.0
                
                results.append({
                    'id': polymer['id'],
                    'index': polymer['index'],
                    'final_score': final_score,
                    'criterion_scores': criterion_scores
                })
            
            # Sort by final score
            results.sort(key=lambda x: x['final_score'], reverse=True)
            
            # Add ranks
            for i, result in enumerate(results):
                result['rank'] = i + 1
            
            return {
                "success": True,
                "method": "weighted_score",
                "results": results,
                "total_weight": sum(config.get('weight', 1.0) for config in criteria.values())
            }
            
        except Exception as e:
            logger.error(f"Error in weighted score comparison: {e}")
            return {"error": str(e), "success": False}
    
    def _rank_sum_comparison(self,
                           data: List[Dict[str, Any]],
                           criteria: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Perform rank sum comparison (Borda count method)"""
        try:
            # Calculate ranks for each criterion
            criterion_ranks = {}
            
            for criterion, config in criteria.items():
                # Sort by criterion
                sorted_data = sorted(
                    data,
                    key=lambda x: x.get(criterion, 0),
                    reverse=(config.get('direction', 'maximize') == 'maximize')
                )
                
                # Assign ranks
                criterion_ranks[criterion] = {}
                for i, polymer in enumerate(sorted_data):
                    criterion_ranks[criterion][polymer['id']] = i + 1
            
            # Calculate weighted rank sums
            results = []
            for polymer in data:
                total_rank_score = 0.0
                total_weight = 0.0
                criterion_ranks_detail = {}
                
                for criterion, config in criteria.items():
                    rank = criterion_ranks[criterion][polymer['id']]
                    weight = config.get('weight', 1.0)
                    
                    # Lower rank is better, so invert
                    rank_score = (len(data) + 1 - rank) * weight
                    total_rank_score += rank_score
                    total_weight += weight
                    
                    criterion_ranks_detail[criterion] = {
                        'rank': rank,
                        'rank_score': rank_score,
                        'weight': weight
                    }
                
                final_score = total_rank_score / total_weight if total_weight > 0 else 0.0
                
                results.append({
                    'id': polymer['id'],
                    'index': polymer['index'],
                    'final_score': final_score,
                    'criterion_ranks': criterion_ranks_detail
                })
            
            # Sort by final score
            results.sort(key=lambda x: x['final_score'], reverse=True)
            
            # Add final ranks
            for i, result in enumerate(results):
                result['rank'] = i + 1
            
            return {
                "success": True,
                "method": "rank_sum",
                "results": results,
                "criterion_ranks": criterion_ranks
            }
            
        except Exception as e:
            logger.error(f"Error in rank sum comparison: {e}")
            return {"error": str(e), "success": False}
    
    def _topsis_comparison(self,
                         data: List[Dict[str, Any]],
                         criteria: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Perform TOPSIS (Technique for Order Preference by Similarity to Ideal Solution) comparison"""
        try:
            # Create decision matrix
            matrix = []
            polymer_ids = []
            criterion_names = list(criteria.keys())
            
            for polymer in data:
                row = []
                for criterion in criterion_names:
                    row.append(polymer.get(criterion, 0.0))
                matrix.append(row)
                polymer_ids.append(polymer['id'])
            
            matrix = np.array(matrix)
            
            # Normalize the decision matrix
            normalized_matrix = matrix / np.sqrt(np.sum(matrix**2, axis=0))
            
            # Apply weights
            weights = np.array([criteria[criterion].get('weight', 1.0) for criterion in criterion_names])
            weighted_matrix = normalized_matrix * weights
            
            # Identify ideal and negative ideal solutions
            ideal_solution = np.zeros(len(criterion_names))
            negative_ideal_solution = np.zeros(len(criterion_names))
            
            for i, criterion in enumerate(criterion_names):
                if criteria[criterion].get('direction', 'maximize') == 'maximize':
                    ideal_solution[i] = np.max(weighted_matrix[:, i])
                    negative_ideal_solution[i] = np.min(weighted_matrix[:, i])
                else:
                    ideal_solution[i] = np.min(weighted_matrix[:, i])
                    negative_ideal_solution[i] = np.max(weighted_matrix[:, i])
            
            # Calculate distances to ideal and negative ideal solutions
            distance_to_ideal = np.sqrt(np.sum((weighted_matrix - ideal_solution)**2, axis=1))
            distance_to_negative_ideal = np.sqrt(np.sum((weighted_matrix - negative_ideal_solution)**2, axis=1))
            
            # Calculate relative closeness to ideal solution
            relative_closeness = distance_to_negative_ideal / (distance_to_ideal + distance_to_negative_ideal)
            
            # Create results
            results = []
            for i, polymer in enumerate(data):
                results.append({
                    'id': polymer['id'],
                    'index': polymer['index'],
                    'final_score': relative_closeness[i],
                    'distance_to_ideal': distance_to_ideal[i],
                    'distance_to_negative_ideal': distance_to_negative_ideal[i],
                    'relative_closeness': relative_closeness[i]
                })
            
            # Sort by relative closeness
            results.sort(key=lambda x: x['relative_closeness'], reverse=True)
            
            # Add ranks
            for i, result in enumerate(results):
                result['rank'] = i + 1
            
            return {
                "success": True,
                "method": "topsis",
                "results": results,
                "ideal_solution": ideal_solution.tolist(),
                "negative_ideal_solution": negative_ideal_solution.tolist()
            }
            
        except Exception as e:
            logger.error(f"Error in TOPSIS comparison: {e}")
            return {"error": str(e), "success": False}
    
    def _normalize_criteria_values(self,
                                 data: List[Dict[str, Any]],
                                 criteria: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalize criteria values to 0-1 scale"""
        try:
            # Find min/max for each criterion
            criterion_ranges = {}
            for criterion in criteria.keys():
                values = [polymer.get(criterion, 0.0) for polymer in data]
                criterion_ranges[criterion] = {
                    'min': min(values),
                    'max': max(values),
                    'range': max(values) - min(values)
                }
            
            # Normalize data
            normalized_data = []
            for polymer in data:
                normalized_polymer = polymer.copy()
                
                for criterion in criteria.keys():
                    raw_value = polymer.get(criterion, 0.0)
                    ranges = criterion_ranges[criterion]
                    
                    # Store raw value
                    normalized_polymer[f'{criterion}_raw'] = raw_value
                    
                    # Normalize to 0-1
                    if ranges['range'] > 0:
                        normalized_value = (raw_value - ranges['min']) / ranges['range']
                    else:
                        normalized_value = 1.0
                    
                    normalized_polymer[criterion] = normalized_value
                
                normalized_data.append(normalized_polymer)
            
            return normalized_data
            
        except Exception as e:
            logger.error(f"Error normalizing criteria values: {e}")
            return data
    
    async def _perform_clustering_analysis(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform clustering analysis on polymers"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._compute_clustering,
                data
            )
        except Exception as e:
            logger.error(f"Error in clustering analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _compute_clustering(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compute clustering analysis (runs in thread)"""
        try:
            # Extract numeric features
            numeric_columns = []
            for key in data[0].keys():
                if key not in ['id', 'smiles', 'index'] and isinstance(data[0].get(key), (int, float)):
                    numeric_columns.append(key)
            
            if len(numeric_columns) < 2:
                return {"error": "Insufficient numeric features for clustering", "success": False}
            
            # Create feature matrix
            feature_matrix = []
            for polymer in data:
                row = [polymer.get(col, 0.0) for col in numeric_columns]
                feature_matrix.append(row)
            
            feature_matrix = np.array(feature_matrix)
            
            # Standardize features
            scaler = StandardScaler()
            scaled_features = scaler.fit_transform(feature_matrix)
            
            # Determine optimal number of clusters using elbow method
            max_clusters = min(len(data) - 1, 8)
            inertias = []
            
            for k in range(2, max_clusters + 1):
                kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                kmeans.fit(scaled_features)
                inertias.append(kmeans.inertia_)
            
            # Find elbow point (simplified)
            optimal_k = 2
            if len(inertias) > 1:
                diffs = np.diff(inertias)
                optimal_k = np.argmax(diffs) + 2
            
            # Perform final clustering
            kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
            cluster_labels = kmeans.fit_predict(scaled_features)
            
            # Assign clusters to polymers
            clustered_polymers = []
            for i, polymer in enumerate(data):
                clustered_polymers.append({
                    'id': polymer['id'],
                    'index': polymer['index'],
                    'cluster': int(cluster_labels[i])
                })
            
            # Calculate cluster statistics
            cluster_stats = {}
            for cluster_id in range(optimal_k):
                cluster_members = [p for p in clustered_polymers if p['cluster'] == cluster_id]
                cluster_indices = [p['index'] for p in cluster_members]
                
                # Calculate centroid features
                cluster_features = feature_matrix[cluster_indices]
                centroid = np.mean(cluster_features, axis=0)
                
                cluster_stats[cluster_id] = {
                    'size': len(cluster_members),
                    'members': cluster_members,
                    'centroid': {col: float(centroid[i]) for i, col in enumerate(numeric_columns)}
                }
            
            return {
                "success": True,
                "optimal_clusters": optimal_k,
                "clustered_polymers": clustered_polymers,
                "cluster_statistics": cluster_stats,
                "features_used": numeric_columns,
                "inertias": inertias
            }
            
        except Exception as e:
            logger.error(f"Error computing clustering: {e}")
            return {"error": str(e), "success": False}
    
    async def _perform_pca_analysis(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform PCA analysis on polymers"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor,
                self._compute_pca,
                data
            )
        except Exception as e:
            logger.error(f"Error in PCA analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _compute_pca(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Compute PCA analysis (runs in thread)"""
        try:
            # Extract numeric features
            numeric_columns = []
            for key in data[0].keys():
                if key not in ['id', 'smiles', 'index'] and isinstance(data[0].get(key), (int, float)):
                    numeric_columns.append(key)
            
            if len(numeric_columns) < 2:
                return {"error": "Insufficient numeric features for PCA", "success": False}
            
            # Create feature matrix
            feature_matrix = []
            for polymer in data:
                row = [polymer.get(col, 0.0) for col in numeric_columns]
                feature_matrix.append(row)
            
            feature_matrix = np.array(feature_matrix)
            
            # Standardize features
            scaler = StandardScaler()
            scaled_features = scaler.fit_transform(feature_matrix)
            
            # Perform PCA
            n_components = min(len(numeric_columns), len(data) - 1, 3)
            pca = PCA(n_components=n_components)
            pca_result = pca.fit_transform(scaled_features)
            
            # Create PCA results for each polymer
            pca_polymers = []
            for i, polymer in enumerate(data):
                pca_data = {
                    'id': polymer['id'],
                    'index': polymer['index']
                }
                
                for j in range(n_components):
                    pca_data[f'PC{j+1}'] = float(pca_result[i, j])
                
                pca_polymers.append(pca_data)
            
            # Calculate feature contributions to components
            feature_contributions = {}
            for i in range(n_components):
                feature_contributions[f'PC{i+1}'] = {
                    col: float(pca.components_[i, j]) 
                    for j, col in enumerate(numeric_columns)
                }
            
            return {
                "success": True,
                "pca_polymers": pca_polymers,
                "explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
                "cumulative_variance_ratio": np.cumsum(pca.explained_variance_ratio_).tolist(),
                "feature_contributions": feature_contributions,
                "features_used": numeric_columns,
                "n_components": n_components
            }
            
        except Exception as e:
            logger.error(f"Error computing PCA: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_comparison_insights(self,
                                    comparison_result: Dict[str, Any],
                                    data: List[Dict[str, Any]],
                                    criteria: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Generate insights from comparison results"""
        try:
            insights = {
                "top_performers": {},
                "statistical_insights": {},
                "recommendations": []
            }
            
            if "results" in comparison_result:
                results = comparison_result["results"]
                
                # Top performers
                if results:
                    insights["top_performers"] = {
                        "best_overall": results[0],
                        "worst_overall": results[-1]
                    }
                    
                    # Best in each criterion
                    for criterion in criteria.keys():
                        best_in_criterion = max(
                            results,
                            key=lambda x: x.get('criterion_scores', {}).get(criterion, {}).get('raw_value', 0)
                        )
                        insights["top_performers"][f"best_{criterion}"] = best_in_criterion
                
                # Statistical insights
                scores = [r['final_score'] for r in results]
                if scores:
                    insights["statistical_insights"] = {
                        "score_distribution": {
                            "mean": float(np.mean(scores)),
                            "std": float(np.std(scores)),
                            "min": float(np.min(scores)),
                            "max": float(np.max(scores)),
                            "range": float(np.max(scores) - np.min(scores))
                        }
                    }
                
                # Generate recommendations
                if len(results) >= 3:
                    top_3 = results[:3]
                    formatted_results = []
                    for p in top_3:
                        formatted_results.append(f"{p['id']}: {p['final_score']:.3f}")
                    
                    insights["recommendations"].append(
                        f"Top 3 polymers show {comparison_result.get('method', 'comparison')} scores: {', '.join(formatted_results)}"
                    )
                
                # Check for clear winner
                if len(results) >= 2:
                    score_gap = results[0]['final_score'] - results[1]['final_score']
                    if score_gap > 0.2:
                        insights["recommendations"].append(
                            f"Polymer {results[0]['id']} shows significantly better performance than others"
                        )
                    else:
                        insights["recommendations"].append(
                            "Multiple polymers show similar performance - consider additional criteria for selection"
                        )
            
            return insights
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return {"error": str(e)}
    
    async def sensitivity_analysis(self,
                                 polymers: List[Dict[str, Any]],
                                 base_criteria: Dict[str, Dict[str, Any]],
                                 weight_variations: List[float] = None) -> Dict[str, Any]:
        """
        Perform sensitivity analysis by varying criteria weights
        
        Args:
            polymers: Polymer data
            base_criteria: Base comparison criteria
            weight_variations: Weight multipliers to test
            
        Returns:
            Sensitivity analysis results
        """
        try:
            if weight_variations is None:
                weight_variations = [0.5, 0.75, 1.0, 1.25, 1.5]
            
            sensitivity_results = {}
            
            for criterion_name in base_criteria.keys():
                criterion_results = []
                
                for variation in weight_variations:
                    # Modify criteria
                    modified_criteria = base_criteria.copy()
                    modified_criteria[criterion_name] = modified_criteria[criterion_name].copy()
                    modified_criteria[criterion_name]['weight'] *= variation
                    
                    # Perform comparison
                    comparison = await self.compare_polymers(
                        polymers, 
                        modified_criteria, 
                        method='weighted_score'
                    )
                    
                    if comparison.get("success", False):
                        # Extract ranking
                        ranking = [r['id'] for r in comparison['results']]
                        criterion_results.append({
                            'weight_multiplier': variation,
                            'ranking': ranking,
                            'top_polymer': ranking[0] if ranking else None
                        })
                
                sensitivity_results[criterion_name] = criterion_results
            
            # Calculate ranking stability
            stability_analysis = self._calculate_ranking_stability(sensitivity_results)
            
            return {
                "success": True,
                "sensitivity_results": sensitivity_results,
                "stability_analysis": stability_analysis,
                "weight_variations_tested": weight_variations
            }
            
        except Exception as e:
            logger.error(f"Error in sensitivity analysis: {e}")
            return {"error": str(e), "success": False}
    
    def _calculate_ranking_stability(self, sensitivity_results: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate how stable rankings are across weight variations"""
        try:
            stability_scores = {}
            
            for criterion, results in sensitivity_results.items():
                if not results:
                    continue
                
                # Get all rankings
                rankings = [r['ranking'] for r in results if 'ranking' in r]
                
                if len(rankings) < 2:
                    stability_scores[criterion] = 1.0
                    continue
                
                # Calculate average rank correlation
                correlations = []
                base_ranking = rankings[0]
                
                for ranking in rankings[1:]:
                    # Calculate Spearman correlation
                    try:
                        correlation = stats.spearmanr(
                            [base_ranking.index(polymer) for polymer in ranking if polymer in base_ranking],
                            list(range(len(ranking)))
                        )[0]
                        correlations.append(correlation)
                    except:
                        correlations.append(0.0)
                
                avg_correlation = np.mean(correlations) if correlations else 1.0
                stability_scores[criterion] = max(0.0, avg_correlation)
            
            return {
                "criterion_stability": stability_scores,
                "overall_stability": np.mean(list(stability_scores.values())) if stability_scores else 1.0,
                "most_stable_criterion": max(stability_scores.items(), key=lambda x: x[1])[0] if stability_scores else None,
                "least_stable_criterion": min(stability_scores.items(), key=lambda x: x[1])[0] if stability_scores else None
            }
            
        except Exception as e:
            logger.error(f"Error calculating ranking stability: {e}")
            return {"error": str(e)}
    
    async def multi_criteria_optimization(self,
                                        polymers: List[Dict[str, Any]],
                                        constraints: Dict[str, Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Find optimal polymers subject to constraints
        
        Args:
            polymers: Polymer data
            constraints: Constraints on criteria (e.g., {'molecular_weight': {'max': 500}})
            
        Returns:
            Optimization results
        """
        try:
            # Filter polymers by constraints
            feasible_polymers = polymers
            
            if constraints:
                feasible_polymers = []
                constraint_violations = []
                
                for polymer in polymers:
                    is_feasible = True
                    violations = []
                    
                    for criterion, constraint in constraints.items():
                        value = self._extract_criterion_value(polymer, criterion)
                        
                        if value is not None:
                            if 'min' in constraint and value < constraint['min']:
                                is_feasible = False
                                violations.append(f"{criterion} < {constraint['min']} (actual: {value})")
                            
                            if 'max' in constraint and value > constraint['max']:
                                is_feasible = False
                                violations.append(f"{criterion} > {constraint['max']} (actual: {value})")
                    
                    if is_feasible:
                        feasible_polymers.append(polymer)
                    else:
                        constraint_violations.append({
                            'id': polymer.get('id', 'unknown'),
                            'violations': violations
                        })
            
            if not feasible_polymers:
                return {
                    "success": False,
                    "error": "No feasible polymers found with given constraints",
                    "constraint_violations": constraint_violations if 'constraint_violations' in locals() else []
                }
            
            # Perform comparison on feasible polymers
            comparison_result = await self.compare_polymers(
                feasible_polymers,
                method='weighted_score'
            )
            
            return {
                "success": True,
                "total_polymers": len(polymers),
                "feasible_polymers": len(feasible_polymers),
                "constraints_applied": constraints or {},
                "constraint_violations": constraint_violations if 'constraint_violations' in locals() else [],
                "optimization_result": comparison_result
            }
            
        except Exception as e:
            logger.error(f"Error in multi-criteria optimization: {e}")
            return {"error": str(e), "success": False}

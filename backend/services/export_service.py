"""
Export and Reporting Service

Handles export of polymer data, analysis results, and reports in various formats.
Supports CSV, Excel, PDF, JSON, and custom report generation.
"""

import logging
from typing import Dict, List, Optional, Any, Union
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import csv
from io import StringIO, BytesIO
import base64
from pathlib import Path
from datetime import datetime
import tempfile

import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem import Draw, rdMolDescriptors

logger = logging.getLogger(__name__)

class ExportService:
    """Service for exporting polymer data and reports"""
    
    def __init__(self, n_workers: int = 4):
        self.n_workers = n_workers
        self.executor = ThreadPoolExecutor(max_workers=n_workers)
        
        # Export formats supported
        self.supported_formats = {
            'csv': 'Comma Separated Values',
            'xlsx': 'Excel Spreadsheet',
            'json': 'JSON Format',
            'pdf': 'PDF Report',
            'sdf': 'Structure Data Format',
            'mol': 'MDL MOL Format',
            'smiles': 'SMILES Text File'
        }
        
        # Report templates
        self.report_templates = {
            'summary': 'Basic summary report',
            'detailed': 'Detailed analysis report',
            'comparison': 'Polymer comparison report',
            'qsar': 'QSAR dataset report',
            'safety': 'Safety assessment report'
        }
    
    async def export_polymer_data(self,
                                polymers: List[Dict[str, Any]],
                                format_type: str = 'csv',
                                include_structures: bool = True,
                                include_analysis: bool = True,
                                custom_fields: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Export polymer data in specified format
        
        Args:
            polymers: List of polymer data
            format_type: Export format ('csv', 'xlsx', 'json', 'sdf')
            include_structures: Whether to include molecular structures
            include_analysis: Whether to include analysis results
            custom_fields: Specific fields to include
            
        Returns:
            Export result with file data
        """
        try:
            if format_type not in self.supported_formats:
                return {
                    "error": f"Unsupported format: {format_type}",
                    "supported_formats": list(self.supported_formats.keys()),
                    "success": False
                }
            
            if not polymers:
                return {"error": "No polymer data to export", "success": False}
            
            # Process export
            loop = asyncio.get_event_loop()
            export_result = await loop.run_in_executor(
                self.executor,
                self._export_polymers,
                polymers, format_type, include_structures, include_analysis, custom_fields
            )
            
            if not export_result["success"]:
                return export_result
            
            # Add metadata
            export_result.update({
                "export_format": format_type,
                "export_timestamp": datetime.now().isoformat(),
                "polymers_exported": len(polymers),
                "include_structures": include_structures,
                "include_analysis": include_analysis
            })
            
            return export_result
            
        except Exception as e:
            logger.error(f"Error exporting polymer data: {e}")
            return {"error": str(e), "success": False}
    
    def _export_polymers(self,
                        polymers: List[Dict[str, Any]],
                        format_type: str,
                        include_structures: bool,
                        include_analysis: bool,
                        custom_fields: Optional[List[str]]) -> Dict[str, Any]:
        """Export polymers (runs in thread)"""
        try:
            if format_type == 'csv':
                return self._export_to_csv(polymers, include_structures, include_analysis, custom_fields)
            elif format_type == 'xlsx':
                return self._export_to_excel(polymers, include_structures, include_analysis, custom_fields)
            elif format_type == 'json':
                return self._export_to_json(polymers, include_structures, include_analysis, custom_fields)
            elif format_type == 'sdf':
                return self._export_to_sdf(polymers, include_analysis)
            elif format_type == 'smiles':
                return self._export_to_smiles(polymers, include_analysis)
            else:
                return {"error": f"Export method not implemented for {format_type}", "success": False}
                
        except Exception as e:
            logger.error(f"Error in polymer export: {e}")
            return {"error": str(e), "success": False}
    
    def _export_to_csv(self,
                      polymers: List[Dict[str, Any]],
                      include_structures: bool,
                      include_analysis: bool,
                      custom_fields: Optional[List[str]]) -> Dict[str, Any]:
        """Export to CSV format"""
        try:
            # Flatten polymer data
            flattened_data = []
            all_columns = set()
            
            for i, polymer in enumerate(polymers):
                row = {
                    'polymer_id': polymer.get('id', f'polymer_{i}'),
                    'smiles': polymer.get('smiles', ''),
                    'index': i
                }
                
                # Add basic properties
                if include_structures:
                    mol = Chem.MolFromSmiles(polymer.get('smiles', ''))
                    if mol:
                        row.update({
                            'molecular_formula': rdMolDescriptors.CalcMolFormula(mol),
                            'molecular_weight': rdMolDescriptors.CalcExactMolWt(mol),
                            'atom_count': mol.GetNumAtoms(),
                            'bond_count': mol.GetNumBonds()
                        })
                
                # Add analysis data
                if include_analysis and 'analysis' in polymer:
                    flattened_analysis = self._flatten_dict(polymer['analysis'], prefix='analysis_')
                    row.update(flattened_analysis)
                
                # Add custom fields
                if custom_fields:
                    for field in custom_fields:
                        if field in polymer:
                            row[field] = polymer[field]
                
                all_columns.update(row.keys())
                flattened_data.append(row)
            
            # Create CSV
            output = StringIO()
            if flattened_data:
                writer = csv.DictWriter(output, fieldnames=sorted(all_columns))
                writer.writeheader()
                writer.writerows(flattened_data)
            
            return {
                "success": True,
                "file_content": output.getvalue(),
                "file_extension": "csv",
                "mime_type": "text/csv",
                "columns_exported": len(all_columns),
                "rows_exported": len(flattened_data)
            }
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return {"error": str(e), "success": False}
    
    def _export_to_excel(self,
                        polymers: List[Dict[str, Any]],
                        include_structures: bool,
                        include_analysis: bool,
                        custom_fields: Optional[List[str]]) -> Dict[str, Any]:
        """Export to Excel format"""
        try:
            # Create DataFrame
            flattened_data = []
            
            for i, polymer in enumerate(polymers):
                row = {
                    'polymer_id': polymer.get('id', f'polymer_{i}'),
                    'smiles': polymer.get('smiles', ''),
                    'index': i
                }
                
                # Add basic properties
                if include_structures:
                    mol = Chem.MolFromSmiles(polymer.get('smiles', ''))
                    if mol:
                        row.update({
                            'molecular_formula': rdMolDescriptors.CalcMolFormula(mol),
                            'molecular_weight': rdMolDescriptors.CalcExactMolWt(mol),
                            'atom_count': mol.GetNumAtoms(),
                            'bond_count': mol.GetNumBonds(),
                            'ring_count': rdMolDescriptors.CalcNumRings(mol),
                            'rotatable_bonds': rdMolDescriptors.CalcNumRotatableBonds(mol)
                        })
                
                # Add analysis data
                if include_analysis and 'analysis' in polymer:
                    flattened_analysis = self._flatten_dict(polymer['analysis'], prefix='analysis_')
                    row.update(flattened_analysis)
                
                # Add custom fields
                if custom_fields:
                    for field in custom_fields:
                        if field in polymer:
                            row[field] = polymer[field]
                
                flattened_data.append(row)
            
            # Create Excel file
            df = pd.DataFrame(flattened_data)
            
            # Create multiple sheets if analysis data is extensive
            with BytesIO() as output:
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    # Main data sheet
                    df.to_excel(writer, sheet_name='Polymer_Data', index=False)
                    
                    # Summary statistics sheet
                    if include_analysis:
                        numeric_columns = df.select_dtypes(include=[np.number]).columns
                        if len(numeric_columns) > 0:
                            summary_stats = df[numeric_columns].describe()
                            summary_stats.to_excel(writer, sheet_name='Summary_Statistics')
                    
                    # Metadata sheet
                    metadata = pd.DataFrame([{
                        'Export_Date': datetime.now().isoformat(),
                        'Total_Polymers': len(polymers),
                        'Include_Structures': include_structures,
                        'Include_Analysis': include_analysis,
                        'Custom_Fields': ', '.join(custom_fields) if custom_fields else 'None'
                    }])
                    metadata.to_excel(writer, sheet_name='Export_Metadata', index=False)
                
                excel_content = output.getvalue()
            
            # Encode to base64 for transmission
            excel_b64 = base64.b64encode(excel_content).decode('utf-8')
            
            return {
                "success": True,
                "file_content": excel_b64,
                "file_extension": "xlsx",
                "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "encoding": "base64",
                "columns_exported": len(df.columns),
                "rows_exported": len(df)
            }
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {e}")
            return {"error": str(e), "success": False}
    
    def _export_to_json(self,
                       polymers: List[Dict[str, Any]],
                       include_structures: bool,
                       include_analysis: bool,
                       custom_fields: Optional[List[str]]) -> Dict[str, Any]:
        """Export to JSON format"""
        try:
            export_data = {
                "export_metadata": {
                    "export_date": datetime.now().isoformat(),
                    "total_polymers": len(polymers),
                    "include_structures": include_structures,
                    "include_analysis": include_analysis,
                    "custom_fields": custom_fields or []
                },
                "polymers": []
            }
            
            for i, polymer in enumerate(polymers):
                polymer_data = {
                    "id": polymer.get('id', f'polymer_{i}'),
                    "smiles": polymer.get('smiles', ''),
                    "index": i
                }
                
                # Add structure data
                if include_structures:
                    mol = Chem.MolFromSmiles(polymer.get('smiles', ''))
                    if mol:
                        polymer_data["structure_properties"] = {
                            "molecular_formula": rdMolDescriptors.CalcMolFormula(mol),
                            "molecular_weight": rdMolDescriptors.CalcExactMolWt(mol),
                            "atom_count": mol.GetNumAtoms(),
                            "bond_count": mol.GetNumBonds(),
                            "ring_count": rdMolDescriptors.CalcNumRings(mol),
                            "rotatable_bonds": rdMolDescriptors.CalcNumRotatableBonds(mol),
                            "canonical_smiles": Chem.MolToSmiles(mol, canonical=True)
                        }
                
                # Add analysis data
                if include_analysis and 'analysis' in polymer:
                    polymer_data["analysis"] = polymer['analysis']
                
                # Add custom fields
                if custom_fields:
                    custom_data = {}
                    for field in custom_fields:
                        if field in polymer:
                            custom_data[field] = polymer[field]
                    if custom_data:
                        polymer_data["custom_fields"] = custom_data
                
                export_data["polymers"].append(polymer_data)
            
            json_content = json.dumps(export_data, indent=2, default=str)
            
            return {
                "success": True,
                "file_content": json_content,
                "file_extension": "json",
                "mime_type": "application/json",
                "polymers_exported": len(export_data["polymers"])
            }
            
        except Exception as e:
            logger.error(f"Error exporting to JSON: {e}")
            return {"error": str(e), "success": False}
    
    def _export_to_sdf(self,
                      polymers: List[Dict[str, Any]],
                      include_analysis: bool) -> Dict[str, Any]:
        """Export to SDF format"""
        try:
            sdf_blocks = []
            exported_count = 0
            
            for i, polymer in enumerate(polymers):
                smiles = polymer.get('smiles', '')
                if not smiles:
                    continue
                
                mol = Chem.MolFromSmiles(smiles)
                if mol is None:
                    continue
                
                # Generate 3D coordinates
                try:
                    mol = Chem.AddHs(mol)
                    from rdkit.Chem import AllChem
                    AllChem.EmbedMolecule(mol, AllChem.ETKDG())
                    AllChem.UFFOptimizeMolecule(mol)
                except:
                    # Fall back to 2D coordinates
                    pass
                
                # Create MOL block
                mol_block = Chem.MolToMolBlock(mol)
                
                # Add properties as SDF data
                properties = []
                properties.append(f">  <ID>\n{polymer.get('id', f'polymer_{i}')}\n")
                properties.append(f">  <SMILES>\n{smiles}\n")
                
                if include_analysis and 'analysis' in polymer:
                    analysis = polymer['analysis']
                    
                    # Add key analysis properties
                    if 'predictions' in analysis:
                        pred = analysis['predictions']
                        if 'degradability_score' in pred:
                            properties.append(f">  <DEGRADABILITY_SCORE>\n{pred['degradability_score']}\n")
                        if 'synthesizability_score' in pred:
                            properties.append(f">  <SYNTHESIZABILITY_SCORE>\n{pred['synthesizability_score']}\n")
                    
                    if 'basic_properties' in analysis:
                        basic = analysis['basic_properties']
                        if 'molecular_weight' in basic:
                            properties.append(f">  <MOLECULAR_WEIGHT>\n{basic['molecular_weight']}\n")
                        if 'complexity_score' in basic:
                            properties.append(f">  <COMPLEXITY_SCORE>\n{basic['complexity_score']}\n")
                
                # Combine MOL block with properties
                sdf_entry = mol_block + '\n' + '\n'.join(properties) + '\n$$$$'
                sdf_blocks.append(sdf_entry)
                exported_count += 1
            
            sdf_content = '\n'.join(sdf_blocks)
            
            return {
                "success": True,
                "file_content": sdf_content,
                "file_extension": "sdf",
                "mime_type": "chemical/x-mdl-sdfile",
                "polymers_exported": exported_count
            }
            
        except Exception as e:
            logger.error(f"Error exporting to SDF: {e}")
            return {"error": str(e), "success": False}
    
    def _export_to_smiles(self,
                         polymers: List[Dict[str, Any]],
                         include_analysis: bool) -> Dict[str, Any]:
        """Export to SMILES format"""
        try:
            smiles_lines = []
            exported_count = 0
            
            for i, polymer in enumerate(polymers):
                smiles = polymer.get('smiles', '')
                if not smiles:
                    continue
                
                # Canonicalize SMILES
                mol = Chem.MolFromSmiles(smiles)
                if mol:
                    canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
                else:
                    canonical_smiles = smiles
                
                # Create SMILES line with ID
                polymer_id = polymer.get('id', f'polymer_{i}')
                smiles_line = f"{canonical_smiles}\t{polymer_id}"
                
                # Add analysis data as additional columns
                if include_analysis and 'analysis' in polymer:
                    analysis = polymer['analysis']
                    additional_data = []
                    
                    if 'predictions' in analysis:
                        pred = analysis['predictions']
                        additional_data.append(str(pred.get('degradability_score', '')))
                        additional_data.append(str(pred.get('synthesizability_score', '')))
                    
                    if additional_data:
                        smiles_line += '\t' + '\t'.join(additional_data)
                
                smiles_lines.append(smiles_line)
                exported_count += 1
            
            # Add header
            header = "SMILES\tID"
            if include_analysis:
                header += "\tDegradability\tSynthesizability"
            
            smiles_content = header + '\n' + '\n'.join(smiles_lines)
            
            return {
                "success": True,
                "file_content": smiles_content,
                "file_extension": "smi",
                "mime_type": "text/plain",
                "polymers_exported": exported_count
            }
            
        except Exception as e:
            logger.error(f"Error exporting to SMILES: {e}")
            return {"error": str(e), "success": False}
    
    def _flatten_dict(self, data: Dict[str, Any], prefix: str = '', max_depth: int = 3) -> Dict[str, Any]:
        """Flatten nested dictionary for tabular export"""
        flattened = {}
        
        if max_depth <= 0:
            return flattened
        
        for key, value in data.items():
            new_key = f"{prefix}{key}" if prefix else key
            
            if isinstance(value, dict):
                # Recursively flatten nested dictionaries
                nested = self._flatten_dict(value, f"{new_key}_", max_depth - 1)
                flattened.update(nested)
            elif isinstance(value, list):
                # Handle lists by converting to string or taking first element
                if value and isinstance(value[0], (str, int, float)):
                    flattened[new_key] = ', '.join(map(str, value))
                elif len(value) == 1:
                    flattened[new_key] = value[0]
                else:
                    flattened[new_key] = str(value)
            elif isinstance(value, (str, int, float, bool)) or value is None:
                flattened[new_key] = value
            else:
                # Convert other types to string
                flattened[new_key] = str(value)
        
        return flattened
    
    async def generate_report(self,
                            polymers: List[Dict[str, Any]],
                            report_type: str = 'summary',
                            title: Optional[str] = None,
                            include_charts: bool = True) -> Dict[str, Any]:
        """
        Generate analytical report from polymer data
        
        Args:
            polymers: Polymer data with analysis
            report_type: Type of report ('summary', 'detailed', 'comparison')
            title: Custom report title
            include_charts: Whether to include charts and visualizations
            
        Returns:
            Generated report data
        """
        try:
            if report_type not in self.report_templates:
                return {
                    "error": f"Unknown report type: {report_type}",
                    "available_types": list(self.report_templates.keys()),
                    "success": False
                }
            
            loop = asyncio.get_event_loop()
            report_result = await loop.run_in_executor(
                self.executor,
                self._generate_report,
                polymers, report_type, title, include_charts
            )
            
            return report_result
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_report(self,
                        polymers: List[Dict[str, Any]],
                        report_type: str,
                        title: Optional[str],
                        include_charts: bool) -> Dict[str, Any]:
        """Generate report (runs in thread)"""
        try:
            report_title = title or f"Polymer Analysis Report - {report_type.title()}"
            
            if report_type == 'summary':
                return self._generate_summary_report(polymers, report_title, include_charts)
            elif report_type == 'detailed':
                return self._generate_detailed_report(polymers, report_title, include_charts)
            elif report_type == 'comparison':
                return self._generate_comparison_report(polymers, report_title, include_charts)
            elif report_type == 'qsar':
                return self._generate_qsar_report(polymers, report_title, include_charts)
            elif report_type == 'safety':
                return self._generate_safety_report(polymers, report_title, include_charts)
            else:
                return {"error": f"Report generation not implemented for {report_type}", "success": False}
                
        except Exception as e:
            logger.error(f"Error in report generation: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_summary_report(self,
                               polymers: List[Dict[str, Any]],
                               title: str,
                               include_charts: bool) -> Dict[str, Any]:
        """Generate summary report"""
        try:
            report = {
                "title": title,
                "report_type": "summary",
                "generation_date": datetime.now().isoformat(),
                "total_polymers": len(polymers)
            }
            
            # Basic statistics
            basic_stats = {
                "polymers_analyzed": len([p for p in polymers if 'analysis' in p]),
                "unique_smiles": len(set(p.get('smiles', '') for p in polymers if p.get('smiles')))
            }
            
            # Collect analysis data
            analysis_data = []
            for polymer in polymers:
                if 'analysis' in polymer:
                    analysis = polymer['analysis']
                    data_point = {'id': polymer.get('id', 'unknown')}
                    
                    # Extract key metrics
                    if 'predictions' in analysis:
                        pred = analysis['predictions']
                        data_point.update({
                            'degradability': pred.get('degradability_score', 0),
                            'synthesizability': pred.get('synthesizability_score', 0)
                        })
                    
                    if 'basic_properties' in analysis:
                        basic = analysis['basic_properties']
                        data_point.update({
                            'molecular_weight': basic.get('molecular_weight', 0),
                            'complexity': basic.get('complexity_score', 0)
                        })
                    
                    if 'overall_scores' in analysis:
                        scores = analysis['overall_scores']
                        data_point.update({
                            'performance_score': scores.get('performance_score', 0),
                            'safety_score': scores.get('safety_score', 0)
                        })
                    
                    analysis_data.append(data_point)
            
            # Calculate summary statistics
            if analysis_data:
                df = pd.DataFrame(analysis_data)
                numeric_columns = df.select_dtypes(include=[np.number]).columns
                
                summary_stats = {}
                for col in numeric_columns:
                    summary_stats[col] = {
                        'mean': float(df[col].mean()),
                        'std': float(df[col].std()),
                        'min': float(df[col].min()),
                        'max': float(df[col].max()),
                        'median': float(df[col].median())
                    }
                
                basic_stats['summary_statistics'] = summary_stats
                
                # Top performers
                if 'performance_score' in df.columns:
                    top_performer = df.loc[df['performance_score'].idxmax()]
                    basic_stats['top_performer'] = {
                        'id': top_performer['id'],
                        'performance_score': float(top_performer['performance_score'])
                    }
            
            report['statistics'] = basic_stats
            
            # Generate insights
            insights = []
            if analysis_data:
                insights.append(f"Analyzed {len(analysis_data)} polymers with complete data")
                
                if 'summary_statistics' in basic_stats and 'degradability' in basic_stats['summary_statistics']:
                    avg_degradability = basic_stats['summary_statistics']['degradability']['mean']
                    insights.append(f"Average degradability score: {avg_degradability:.3f}")
                
                if 'top_performer' in basic_stats:
                    insights.append(f"Best performing polymer: {basic_stats['top_performer']['id']}")
            
            report['insights'] = insights
            
            return {
                "success": True,
                "report": report,
                "format": "json"
            }
            
        except Exception as e:
            logger.error(f"Error generating summary report: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_detailed_report(self,
                                polymers: List[Dict[str, Any]],
                                title: str,
                                include_charts: bool) -> Dict[str, Any]:
        """Generate detailed report"""
        try:
            report = {
                "title": title,
                "report_type": "detailed",
                "generation_date": datetime.now().isoformat(),
                "sections": []
            }
            
            # Overview section
            overview = {
                "section_title": "Overview",
                "content": {
                    "total_polymers": len(polymers),
                    "polymers_with_analysis": len([p for p in polymers if 'analysis' in p]),
                    "analysis_timestamp": datetime.now().isoformat()
                }
            }
            report["sections"].append(overview)
            
            # Individual polymer details
            polymer_details = {
                "section_title": "Polymer Details",
                "content": []
            }
            
            for i, polymer in enumerate(polymers[:10]):  # Limit to first 10 for detailed report
                polymer_detail = {
                    "id": polymer.get('id', f'polymer_{i}'),
                    "smiles": polymer.get('smiles', ''),
                    "index": i
                }
                
                if 'analysis' in polymer:
                    analysis = polymer['analysis']
                    polymer_detail['analysis_summary'] = {
                        "analysis_available": True,
                        "key_scores": {}
                    }
                    
                    # Extract key scores
                    if 'predictions' in analysis:
                        pred = analysis['predictions']
                        polymer_detail['analysis_summary']['key_scores'].update({
                            'degradability': pred.get('degradability_score', 0),
                            'synthesizability': pred.get('synthesizability_score', 0),
                            'has_kill_switch': pred.get('has_kill_switch', False)
                        })
                    
                    if 'safety' in analysis:
                        safety = analysis['safety']
                        polymer_detail['analysis_summary']['key_scores'].update({
                            'safety_risk': safety.get('risk_score', 0),
                            'safety_alerts': len(safety.get('alerts', []))
                        })
                else:
                    polymer_detail['analysis_summary'] = {"analysis_available": False}
                
                polymer_details["content"].append(polymer_detail)
            
            report["sections"].append(polymer_details)
            
            # Recommendations section
            recommendations = {
                "section_title": "Recommendations",
                "content": self._generate_recommendations(polymers)
            }
            report["sections"].append(recommendations)
            
            return {
                "success": True,
                "report": report,
                "format": "json"
            }
            
        except Exception as e:
            logger.error(f"Error generating detailed report: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_comparison_report(self,
                                  polymers: List[Dict[str, Any]],
                                  title: str,
                                  include_charts: bool) -> Dict[str, Any]:
        """Generate comparison report"""
        try:
            if len(polymers) < 2:
                return {"error": "At least 2 polymers required for comparison report", "success": False}
            
            report = {
                "title": title,
                "report_type": "comparison",
                "generation_date": datetime.now().isoformat(),
                "comparison_matrix": []
            }
            
            # Create comparison matrix
            metrics = ['degradability_score', 'synthesizability_score', 'molecular_weight', 'complexity_score']
            
            for polymer in polymers:
                polymer_comparison = {
                    "id": polymer.get('id', 'unknown'),
                    "smiles": polymer.get('smiles', ''),
                    "metrics": {}
                }
                
                if 'analysis' in polymer:
                    analysis = polymer['analysis']
                    
                    # Extract comparison metrics
                    if 'predictions' in analysis:
                        pred = analysis['predictions']
                        polymer_comparison['metrics'].update({
                            'degradability_score': pred.get('degradability_score', 0),
                            'synthesizability_score': pred.get('synthesizability_score', 0)
                        })
                    
                    if 'basic_properties' in analysis:
                        basic = analysis['basic_properties']
                        polymer_comparison['metrics'].update({
                            'molecular_weight': basic.get('molecular_weight', 0),
                            'complexity_score': basic.get('complexity_score', 0)
                        })
                
                report["comparison_matrix"].append(polymer_comparison)
            
            # Generate rankings
            rankings = {}
            for metric in metrics:
                polymer_scores = [(p['id'], p['metrics'].get(metric, 0)) for p in report["comparison_matrix"]]
                
                # Sort based on metric (higher is better for most, except molecular_weight and complexity)
                reverse = metric not in ['molecular_weight', 'complexity_score']
                sorted_scores = sorted(polymer_scores, key=lambda x: x[1], reverse=reverse)
                
                rankings[metric] = [{'rank': i+1, 'id': id_score[0], 'value': id_score[1]} 
                                  for i, id_score in enumerate(sorted_scores)]
            
            report["rankings"] = rankings
            
            # Overall winner
            if rankings:
                # Simple scoring: average of normalized ranks
                polymer_ids = [p['id'] for p in report["comparison_matrix"]]
                total_scores = {pid: 0 for pid in polymer_ids}
                
                for metric, ranking in rankings.items():
                    max_rank = len(ranking)
                    for rank_entry in ranking:
                        # Convert rank to score (1st place = max score)
                        score = (max_rank - rank_entry['rank'] + 1) / max_rank
                        total_scores[rank_entry['id']] += score
                
                best_polymer = max(total_scores.items(), key=lambda x: x[1])
                report["overall_winner"] = {
                    "id": best_polymer[0],
                    "composite_score": best_polymer[1] / len(rankings)
                }
            
            return {
                "success": True,
                "report": report,
                "format": "json"
            }
            
        except Exception as e:
            logger.error(f"Error generating comparison report: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_qsar_report(self,
                            polymers: List[Dict[str, Any]],
                            title: str,
                            include_charts: bool) -> Dict[str, Any]:
        """Generate QSAR dataset report"""
        try:
            report = {
                "title": title,
                "report_type": "qsar",
                "generation_date": datetime.now().isoformat()
            }
            
            # QSAR-relevant data extraction
            qsar_data = []
            for polymer in polymers:
                if 'analysis' in polymer:
                    analysis = polymer['analysis']
                    qsar_entry = {
                        'id': polymer.get('id', 'unknown'),
                        'smiles': polymer.get('smiles', '')
                    }
                    
                    # Add descriptors if available
                    if 'descriptors' in analysis:
                        qsar_entry['descriptors'] = analysis['descriptors'].get('descriptors', {})
                    
                    # Add target properties
                    if 'predictions' in analysis:
                        pred = analysis['predictions']
                        qsar_entry['targets'] = {
                            'degradability': pred.get('degradability_score', 0),
                            'synthesizability': pred.get('synthesizability_score', 0)
                        }
                    
                    qsar_data.append(qsar_entry)
            
            report['qsar_dataset'] = qsar_data
            report['dataset_statistics'] = {
                'total_compounds': len(qsar_data),
                'features_available': len(qsar_data[0].get('descriptors', {})) if qsar_data else 0,
                'targets_available': len(qsar_data[0].get('targets', {})) if qsar_data else 0
            }
            
            return {
                "success": True,
                "report": report,
                "format": "json"
            }
            
        except Exception as e:
            logger.error(f"Error generating QSAR report: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_safety_report(self,
                              polymers: List[Dict[str, Any]],
                              title: str,
                              include_charts: bool) -> Dict[str, Any]:
        """Generate safety assessment report"""
        try:
            report = {
                "title": title,
                "report_type": "safety",
                "generation_date": datetime.now().isoformat(),
                "safety_summary": {
                    "total_polymers": len(polymers),
                    "polymers_assessed": 0,
                    "high_risk_polymers": 0,
                    "medium_risk_polymers": 0,
                    "low_risk_polymers": 0
                },
                "risk_assessments": []
            }
            
            for polymer in polymers:
                if 'analysis' in polymer and 'safety' in polymer['analysis']:
                    safety = polymer['analysis']['safety']
                    report['safety_summary']['polymers_assessed'] += 1
                    
                    risk_score = safety.get('risk_score', 0)
                    
                    # Categorize risk
                    if risk_score > 0.7:
                        report['safety_summary']['high_risk_polymers'] += 1
                        risk_category = 'high'
                    elif risk_score > 0.4:
                        report['safety_summary']['medium_risk_polymers'] += 1
                        risk_category = 'medium'
                    else:
                        report['safety_summary']['low_risk_polymers'] += 1
                        risk_category = 'low'
                    
                    # Individual assessment
                    assessment = {
                        'id': polymer.get('id', 'unknown'),
                        'smiles': polymer.get('smiles', ''),
                        'risk_score': risk_score,
                        'risk_category': risk_category,
                        'alerts': safety.get('alerts', []),
                        'recommendations': safety.get('recommendations', [])
                    }
                    
                    report['risk_assessments'].append(assessment)
            
            # Generate overall recommendations
            overall_recommendations = []
            if report['safety_summary']['high_risk_polymers'] > 0:
                overall_recommendations.append(
                    f"{report['safety_summary']['high_risk_polymers']} polymer(s) identified as high risk - require detailed safety evaluation"
                )
            
            if report['safety_summary']['low_risk_polymers'] > 0:
                overall_recommendations.append(
                    f"{report['safety_summary']['low_risk_polymers']} polymer(s) show low safety risk"
                )
            
            report['overall_recommendations'] = overall_recommendations
            
            return {
                "success": True,
                "report": report,
                "format": "json"
            }
            
        except Exception as e:
            logger.error(f"Error generating safety report: {e}")
            return {"error": str(e), "success": False}
    
    def _generate_recommendations(self, polymers: List[Dict[str, Any]]) -> List[str]:
        """Generate general recommendations based on polymer analysis"""
        recommendations = []
        
        analyzed_polymers = [p for p in polymers if 'analysis' in p]
        
        if not analyzed_polymers:
            recommendations.append("No analysis data available for generating specific recommendations")
            return recommendations
        
        # Performance recommendations
        performance_scores = []
        for polymer in analyzed_polymers:
            if 'overall_scores' in polymer['analysis']:
                score = polymer['analysis']['overall_scores'].get('performance_score', 0)
                performance_scores.append((polymer.get('id', 'unknown'), score))
        
        if performance_scores:
            best_performer = max(performance_scores, key=lambda x: x[1])
            recommendations.append(f"Best performing polymer: {best_performer[0]} (score: {best_performer[1]:.3f})")
        
        # Safety recommendations
        high_risk_count = 0
        for polymer in analyzed_polymers:
            if 'safety' in polymer['analysis']:
                risk_score = polymer['analysis']['safety'].get('risk_score', 0)
                if risk_score > 0.7:
                    high_risk_count += 1
        
        if high_risk_count > 0:
            recommendations.append(f"{high_risk_count} polymer(s) require additional safety evaluation")
        else:
            recommendations.append("All analyzed polymers show acceptable safety profiles")
        
        return recommendations
    
    async def get_supported_formats(self) -> Dict[str, Any]:
        """Get list of supported export formats and report types"""
        return {
            "export_formats": self.supported_formats,
            "report_types": self.report_templates,
            "features": {
                "batch_export": True,
                "custom_fields": True,
                "structure_export": True,
                "analysis_export": True,
                "report_generation": True
            }
        }

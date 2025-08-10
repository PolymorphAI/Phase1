"""
Cheminformatics API Routes

New API endpoints for advanced cheminformatics functionality:
- IUPAC naming
- Molecular descriptors
- 3D conformer generation
- Format conversion
- Structure search and similarity
- Advanced analytics and comparison
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, File, UploadFile, Form
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field
import json
import asyncio
from datetime import datetime

from backend.services import (
    NamingService,
    DescriptorService,
    ConformerService,
    FormatConverterService,
    SearchService,
    PolymerAnalyticsService,
    ComparisonService,
    ExportService
)

# Initialize services
naming_service = NamingService()
descriptor_service = DescriptorService()
conformer_service = ConformerService()
format_converter_service = FormatConverterService()
search_service = SearchService()
analytics_service = PolymerAnalyticsService()
comparison_service = ComparisonService()
export_service = ExportService()

router = APIRouter(prefix="/cheminformatics", tags=["cheminformatics"])

# Pydantic models for request/response
class StructureInput(BaseModel):
    structure: str = Field(..., description="Chemical structure (SMILES, MOL, etc.)")
    input_format: str = Field(default="smiles", description="Input format")

class BatchStructureInput(BaseModel):
    structures: List[Dict[str, str]] = Field(..., description="List of structures with format")
    
class NamingRequest(BaseModel):
    structure: str
    input_format: str = "smiles"
    use_cache: bool = True

class DescriptorRequest(BaseModel):
    structure: str
    input_format: str = "smiles"
    descriptor_types: Optional[List[str]] = None
    include_3d: bool = False

class BatchDescriptorRequest(BaseModel):
    structures: List[Dict[str, str]]
    descriptor_types: Optional[List[str]] = None
    include_3d: bool = False
    return_format: str = "json"

class ConformerRequest(BaseModel):
    structure: str
    input_format: str = "smiles"
    num_conformers: int = 1
    optimize: bool = True
    force_field: str = "UFF"

class FormatConversionRequest(BaseModel):
    structure: str
    input_format: str
    output_format: str
    include_metadata: bool = True
    validate: bool = True

class BatchConversionRequest(BaseModel):
    structures: List[Dict[str, str]]
    output_format: str
    include_metadata: bool = True
    return_as_file: bool = False

class SearchInitRequest(BaseModel):
    molecules: List[Dict[str, Any]]
    rebuild_index: bool = False

class SubstructureSearchRequest(BaseModel):
    query_structure: str
    input_format: str = "smiles"
    max_results: int = 100
    include_metadata: bool = True

class SimilaritySearchRequest(BaseModel):
    query_structure: str
    input_format: str = "smiles"
    similarity_threshold: float = 0.7
    max_results: int = 100
    include_metadata: bool = True
    similarity_metric: str = "tanimoto"

class AnalyticsRequest(BaseModel):
    smiles: str
    include_predictions: bool = True
    include_descriptors: bool = True
    include_safety: bool = True

class ComparisonRequest(BaseModel):
    polymers: List[Dict[str, Any]]
    criteria: Optional[Dict[str, Dict[str, Any]]] = None
    method: str = "weighted_score"
    include_clustering: bool = False
    include_pca: bool = False

class ExportRequest(BaseModel):
    polymers: List[Dict[str, Any]]
    format_type: str = "csv"
    include_structures: bool = True
    include_analysis: bool = True
    custom_fields: Optional[List[str]] = None

class ReportRequest(BaseModel):
    polymers: List[Dict[str, Any]]
    report_type: str = "summary"
    title: Optional[str] = None
    include_charts: bool = True

# =============================================================================
# NAMING ENDPOINTS
# =============================================================================

@router.post("/naming/structure-to-iupac")
async def structure_to_iupac(request: NamingRequest):
    """Convert chemical structure to IUPAC name"""
    try:
        result = await naming_service.structure_to_iupac(
            request.structure,
            request.input_format,
            request.use_cache
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/naming/batch-structure-to-iupac")
async def batch_structure_to_iupac(request: BatchStructureInput):
    """Convert multiple structures to IUPAC names"""
    try:
        result = await naming_service.batch_structure_to_iupac(request.structures)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/naming/validate-structure")
async def validate_structure(request: StructureInput):
    """Validate chemical structure"""
    try:
        result = await naming_service.validate_structure(
            request.structure,
            request.input_format
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/naming/cache-stats")
async def get_naming_cache_stats():
    """Get naming service cache statistics"""
    try:
        return naming_service.get_cache_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/naming/clear-cache")
async def clear_naming_cache():
    """Clear naming service cache"""
    try:
        naming_service.clear_cache()
        return {"message": "Cache cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# DESCRIPTOR ENDPOINTS
# =============================================================================

@router.post("/descriptors/calculate")
async def calculate_descriptors(request: DescriptorRequest):
    """Calculate molecular descriptors for a single structure"""
    try:
        result = await descriptor_service.calculate_descriptors(
            request.structure,
            request.input_format,
            request.descriptor_types,
            request.include_3d
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/descriptors/batch-calculate")
async def batch_calculate_descriptors(request: BatchDescriptorRequest):
    """Calculate descriptors for multiple structures"""
    try:
        result = await descriptor_service.batch_calculate_descriptors(
            request.structures,
            request.descriptor_types,
            request.include_3d,
            request.return_format
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/descriptors/available")
async def get_available_descriptors():
    """Get list of available descriptors"""
    try:
        result = await descriptor_service.get_available_descriptors()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/descriptors/qsar")
async def calculate_qsar_descriptors(request: BatchDescriptorRequest):
    """Calculate QSAR-optimized descriptors"""
    try:
        result = await descriptor_service.calculate_qsar_descriptors(
            request.structures,
            "general"  # Could be made configurable
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/descriptors/definitions")
async def export_descriptor_definitions():
    """Export descriptor definitions and descriptions"""
    try:
        return descriptor_service.export_descriptor_definitions()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# 3D CONFORMER ENDPOINTS
# =============================================================================

@router.post("/conformers/generate")
async def generate_conformer(request: ConformerRequest):
    """Generate 3D conformer(s) for a structure"""
    try:
        result = await conformer_service.generate_conformer(
            request.structure,
            request.input_format,
            request.num_conformers,
            request.optimize,
            request.force_field
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/conformers/batch-generate")
async def batch_generate_conformers(request: BatchStructureInput):
    """Generate conformers for multiple structures"""
    try:
        result = await conformer_service.batch_generate_conformers(
            request.structures,
            num_conformers=1,
            optimize=True
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/conformers/align")
async def align_conformers(request: ConformerRequest):
    """Generate and align multiple conformers"""
    try:
        result = await conformer_service.align_conformers(
            request.structure,
            request.input_format,
            request.num_conformers
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/conformers/export")
async def export_conformers(request: ConformerRequest):
    """Export conformers in specified format"""
    try:
        result = await conformer_service.export_conformers(
            request.structure,
            request.input_format,
            request.num_conformers,
            "sdf"  # Could be made configurable
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# FORMAT CONVERSION ENDPOINTS
# =============================================================================

@router.post("/convert/structure")
async def convert_structure(request: FormatConversionRequest):
    """Convert structure between formats"""
    try:
        result = await format_converter_service.convert_structure(
            request.structure,
            request.input_format,
            request.output_format,
            request.include_metadata,
            request.validate
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/convert/batch")
async def batch_convert_structures(request: BatchConversionRequest):
    """Convert multiple structures to specified format"""
    try:
        result = await format_converter_service.batch_convert(
            request.structures,
            request.output_format,
            request.include_metadata,
            request.return_as_file
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/convert/supported-formats")
async def get_supported_formats():
    """Get list of supported conversion formats"""
    try:
        result = await format_converter_service.get_supported_formats()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/convert/validate-chain")
async def validate_conversion_chain(chain: List[str]):
    """Validate a chain of format conversions"""
    try:
        result = await format_converter_service.validate_conversion_chain(chain)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/convert/chain")
async def perform_chain_conversion(structure: str, chain: List[str]):
    """Perform a chain of format conversions"""
    try:
        result = await format_converter_service.perform_chain_conversion(structure, chain)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# SEARCH ENDPOINTS
# =============================================================================

@router.post("/search/initialize-database")
async def initialize_search_database(request: SearchInitRequest):
    """Initialize molecular database for searching"""
    try:
        result = await search_service.initialize_database(
            request.molecules,
            request.rebuild_index
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search/substructure")
async def substructure_search(request: SubstructureSearchRequest):
    """Perform substructure search"""
    try:
        result = await search_service.substructure_search(
            request.query_structure,
            request.input_format,
            request.max_results,
            request.include_metadata
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search/similarity")
async def similarity_search(request: SimilaritySearchRequest):
    """Perform similarity search"""
    try:
        result = await search_service.similarity_search(
            request.query_structure,
            request.input_format,
            request.similarity_threshold,
            request.max_results,
            request.include_metadata,
            request.similarity_metric
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search/combined")
async def combined_search(request: SimilaritySearchRequest):
    """Perform combined substructure and similarity search"""
    try:
        result = await search_service.combined_search(
            request.query_structure,
            request.input_format,
            request.similarity_threshold,
            request.max_results,
            include_substructure=True,
            include_similarity=True
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search/database-info")
async def get_search_database_info():
    """Get information about the search database"""
    try:
        result = await search_service.get_database_info()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search/save-database")
async def save_search_database(file_path: str):
    """Save search database to file"""
    try:
        result = await search_service.save_database(file_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search/load-database")
async def load_search_database(file_path: str):
    """Load search database from file"""
    try:
        result = await search_service.load_database_from_file(file_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# ANALYTICS ENDPOINTS
# =============================================================================

@router.post("/analytics/analyze-polymer")
async def analyze_polymer(request: AnalyticsRequest):
    """Comprehensive analysis of a single polymer"""
    try:
        result = await analytics_service.analyze_polymer(
            request.smiles,
            request.include_predictions,
            request.include_descriptors,
            request.include_safety
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/compare-polymers")
async def compare_polymers_analytics(request: ComparisonRequest):
    """Compare multiple polymers using analytics"""
    try:
        result = await analytics_service.compare_polymers(
            request.polymers,
            request.criteria
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/stats")
async def get_analytics_stats():
    """Get analytics service statistics"""
    try:
        result = await analytics_service.get_analytics_stats()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/clear-cache")
async def clear_analytics_cache():
    """Clear analytics cache"""
    try:
        analytics_service.clear_cache()
        return {"message": "Analytics cache cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# COMPARISON ENDPOINTS
# =============================================================================

@router.post("/comparison/compare")
async def compare_polymers(request: ComparisonRequest):
    """Advanced polymer comparison with multiple methods"""
    try:
        result = await comparison_service.compare_polymers(
            request.polymers,
            request.criteria,
            request.method,
            request.include_clustering,
            request.include_pca
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/comparison/sensitivity-analysis")
async def sensitivity_analysis(
    polymers: List[Dict[str, Any]], 
    base_criteria: Dict[str, Dict[str, Any]],
    weight_variations: Optional[List[float]] = None
):
    """Perform sensitivity analysis on comparison criteria"""
    try:
        result = await comparison_service.sensitivity_analysis(
            polymers,
            base_criteria,
            weight_variations
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/comparison/optimization")
async def multi_criteria_optimization(
    polymers: List[Dict[str, Any]],
    constraints: Optional[Dict[str, Dict[str, float]]] = None
):
    """Multi-criteria optimization with constraints"""
    try:
        result = await comparison_service.multi_criteria_optimization(
            polymers,
            constraints
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# EXPORT ENDPOINTS
# =============================================================================

@router.post("/export/data")
async def export_polymer_data(request: ExportRequest):
    """Export polymer data in specified format"""
    try:
        result = await export_service.export_polymer_data(
            request.polymers,
            request.format_type,
            request.include_structures,
            request.include_analysis,
            request.custom_fields
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/export/report")
async def generate_report(request: ReportRequest):
    """Generate analytical report"""
    try:
        result = await export_service.generate_report(
            request.polymers,
            request.report_type,
            request.title,
            request.include_charts
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/export/supported-formats")
async def get_export_formats():
    """Get supported export formats and report types"""
    try:
        result = await export_service.get_supported_formats()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =============================================================================
# UTILITY ENDPOINTS
# =============================================================================

@router.get("/health")
async def health_check():
    """Health check for cheminformatics services"""
    try:
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "naming": "active",
                "descriptors": "active", 
                "conformers": "active",
                "conversion": "active",
                "search": "active",
                "analytics": "active",
                "comparison": "active",
                "export": "active"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/capabilities")
async def get_capabilities():
    """Get comprehensive list of cheminformatics capabilities"""
    try:
        return {
            "naming": {
                "description": "IUPAC name generation from structures",
                "features": ["batch_processing", "caching", "validation"],
                "formats": ["smiles", "mol", "inchi"]
            },
            "descriptors": {
                "description": "1800+ molecular descriptors for QSAR",
                "features": ["rdkit_descriptors", "mordred_descriptors", "3d_descriptors", "batch_processing"],
                "output_formats": ["json", "csv"]
            },
            "conformers": {
                "description": "3D conformer generation and optimization",
                "features": ["etkdg_algorithm", "force_field_optimization", "alignment", "export"],
                "force_fields": ["UFF", "MMFF94", "MMFF94s"]
            },
            "conversion": {
                "description": "Chemical format interconversion",
                "features": ["batch_conversion", "validation", "metadata_inclusion"],
                "formats": ["smiles", "mol", "sdf", "inchi", "json", "csv", "xlsx"]
            },
            "search": {
                "description": "Substructure and similarity search",
                "features": ["fast_indexing", "multiple_metrics", "large_databases"],
                "metrics": ["tanimoto", "dice", "cosine"]
            },
            "analytics": {
                "description": "Comprehensive polymer analysis",
                "features": ["ml_predictions", "safety_assessment", "performance_scoring"],
                "analyses": ["basic_properties", "predictions", "safety", "descriptors"]
            },
            "comparison": {
                "description": "Multi-criteria polymer comparison",
                "features": ["multiple_methods", "clustering", "pca", "sensitivity_analysis"],
                "methods": ["weighted_score", "rank_sum", "topsis"]
            },
            "export": {
                "description": "Data export and report generation",
                "features": ["multiple_formats", "custom_reports", "batch_export"],
                "formats": ["csv", "xlsx", "json", "pdf", "sdf"],
                "reports": ["summary", "detailed", "comparison", "qsar", "safety"]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Cheminformatics API Guide

## Overview
This document provides comprehensive documentation for the enhanced backend cheminformatics services. The backend now includes 8 major service categories with over 50 API endpoints for advanced chemical analysis and polymer research.

## Service Architecture

### 1. **Naming Service** (`/api/cheminformatics/naming/`)
**IUPAC name generation from chemical structures**

**Features:**
- Multiple naming methods (RDKit, STOUT transformer model)
- Batch processing capabilities
- Caching for performance
- Structure validation
- Fallback to systematic names

**Key Endpoints:**
- `POST /structure-to-iupac` - Convert single structure to IUPAC name
- `POST /batch-structure-to-iupac` - Batch naming conversion
- `POST /validate-structure` - Validate chemical structures
- `GET /cache-stats` - Get naming cache statistics
- `POST /clear-cache` - Clear naming cache

**Example Request:**
```json
{
  "structure": "CCO",
  "input_format": "smiles",
  "use_cache": true
}
```

**Example Response:**
```json
{
  "iupac_name": "ethanol",
  "canonical_smiles": "CCO",
  "method": "common_lookup",
  "success": true,
  "confidence": 1.0
}
```

### 2. **Descriptor Service** (`/api/cheminformatics/descriptors/`)
**1800+ molecular descriptors for QSAR analysis**

**Features:**
- RDKit descriptors (200+)
- Mordred descriptors (1600+)
- 3D descriptors with conformer generation
- Batch processing with parallel computation
- QSAR-optimized descriptor sets
- Export to CSV/JSON formats

**Key Endpoints:**
- `POST /calculate` - Calculate descriptors for single molecule
- `POST /batch-calculate` - Batch descriptor calculation
- `GET /available` - List available descriptors
- `POST /qsar` - Calculate QSAR-optimized descriptors
- `GET /definitions` - Export descriptor definitions

**Example Request:**
```json
{
  "structure": "CC(=O)Oc1ccccc1C(=O)O",
  "input_format": "smiles",
  "descriptor_types": ["MolWt", "LogP", "TPSA"],
  "include_3d": false
}
```

### 3. **Conformer Service** (`/api/cheminformatics/conformers/`)
**3D molecular structure generation and optimization**

**Features:**
- ETKDG algorithm for conformer generation
- Force field optimization (UFF, MMFF94)
- Multiple conformer generation and alignment
- Export in various 3D formats (SDF, MOL2, PDB, XYZ)
- Geometric property calculation

**Key Endpoints:**
- `POST /generate` - Generate 3D conformer(s)
- `POST /batch-generate` - Batch conformer generation
- `POST /align` - Generate and align multiple conformers
- `POST /export` - Export conformers in specified format

**Example Request:**
```json
{
  "structure": "CCO",
  "input_format": "smiles",
  "num_conformers": 5,
  "optimize": true,
  "force_field": "UFF"
}
```

### 4. **Format Converter Service** (`/api/cheminformatics/convert/`)
**Chemical format interconversion**

**Features:**
- Support for 7+ chemical formats (SMILES, MOL, SDF, InChI, JSON, CSV, XLSX)
- Batch conversion capabilities
- Format validation
- Conversion chain validation
- Metadata inclusion

**Key Endpoints:**
- `POST /structure` - Convert single structure between formats
- `POST /batch` - Batch format conversion
- `GET /supported-formats` - List supported formats
- `POST /validate-chain` - Validate conversion chain
- `POST /chain` - Perform chain conversion

**Example Request:**
```json
{
  "structure": "CCO",
  "input_format": "smiles",
  "output_format": "mol",
  "include_metadata": true,
  "validate": true
}
```

### 5. **Search Service** (`/api/cheminformatics/search/`)
**High-performance molecular search and similarity**

**Features:**
- Fast substructure search with fingerprint indexing
- Similarity search with multiple metrics (Tanimoto, Dice, Cosine)
- Large database support (millions of molecules)
- Multi-threaded search algorithms
- Combined search capabilities

**Key Endpoints:**
- `POST /initialize-database` - Initialize search database
- `POST /substructure` - Perform substructure search
- `POST /similarity` - Perform similarity search
- `POST /combined` - Combined substructure and similarity search
- `GET /database-info` - Get database information

**Example Request:**
```json
{
  "query_structure": "c1ccccc1",
  "input_format": "smiles",
  "similarity_threshold": 0.7,
  "max_results": 100,
  "similarity_metric": "tanimoto"
}
```

### 6. **Analytics Service** (`/api/cheminformatics/analytics/`)
**Comprehensive polymer analysis**

**Features:**
- ML-powered property predictions
- Safety assessment with toxicity alerts
- Performance scoring algorithms
- Comprehensive molecular analysis
- Prediction confidence estimation

**Key Endpoints:**
- `POST /analyze-polymer` - Comprehensive polymer analysis
- `POST /compare-polymers` - Compare multiple polymers
- `GET /stats` - Get analytics statistics
- `POST /clear-cache` - Clear analytics cache

**Example Request:**
```json
{
  "smiles": "CC(=O)Oc1ccccc1C(=O)O",
  "include_predictions": true,
  "include_descriptors": true,
  "include_safety": true
}
```

**Example Response:**
```json
{
  "smiles": "CC(=O)Oc1ccccc1C(=O)O",
  "success": true,
  "basic_properties": {
    "molecular_weight": 180.16,
    "molecular_formula": "C9H8O4",
    "complexity_score": 0.45
  },
  "predictions": {
    "degradability_score": 0.78,
    "synthesizability_score": 0.85,
    "has_kill_switch": true
  },
  "safety": {
    "risk_score": 0.2,
    "alerts": [],
    "recommendations": ["Structure appears to have low toxicity risk"]
  },
  "overall_scores": {
    "performance_score": 0.82,
    "safety_score": 0.8,
    "composite_score": 0.81
  }
}
```

### 7. **Comparison Service** (`/api/cheminformatics/comparison/`)
**Advanced multi-criteria polymer comparison**

**Features:**
- Multiple comparison methods (Weighted Score, Rank Sum, TOPSIS)
- Clustering analysis with K-means
- Principal Component Analysis (PCA)
- Sensitivity analysis
- Multi-criteria optimization with constraints

**Key Endpoints:**
- `POST /compare` - Multi-criteria polymer comparison
- `POST /sensitivity-analysis` - Sensitivity analysis on criteria weights
- `POST /optimization` - Multi-criteria optimization with constraints

**Example Request:**
```json
{
  "polymers": [
    {"id": "poly1", "smiles": "CCO", "analysis": {...}},
    {"id": "poly2", "smiles": "CCC", "analysis": {...}}
  ],
  "method": "weighted_score",
  "include_clustering": true,
  "include_pca": true
}
```

### 8. **Export Service** (`/api/cheminformatics/export/`)
**Data export and report generation**

**Features:**
- Multiple export formats (CSV, Excel, JSON, PDF, SDF)
- Custom report generation (Summary, Detailed, Comparison, QSAR, Safety)
- Batch export capabilities
- Metadata inclusion
- Custom field selection

**Key Endpoints:**
- `POST /data` - Export polymer data in specified format
- `POST /report` - Generate analytical reports
- `GET /supported-formats` - Get supported formats and report types

**Example Request:**
```json
{
  "polymers": [...],
  "format_type": "xlsx",
  "include_structures": true,
  "include_analysis": true,
  "custom_fields": ["molecular_weight", "degradability_score"]
}
```

## Performance and Caching (`/api/cache/`)

**Features:**
- Multi-level caching (memory + disk)
- Performance monitoring
- Automatic cache cleanup
- Rate limiting
- System resource monitoring

**Key Endpoints:**
- `GET /stats` - Get cache statistics
- `GET /performance` - Get performance metrics
- `POST /clear` - Clear cache
- `POST /cleanup` - Manual cache cleanup
- `GET /health` - Cache health check

## Error Handling and Logging

**Features:**
- Comprehensive error categorization
- Structured JSON logging
- Error rate limiting
- Performance monitoring
- Automatic error reporting

**Error Categories:**
- Validation errors
- Computation errors
- Network errors
- System errors
- User input errors
- External API errors

## Frontend Integration

### Connecting to Existing Frontend Components

The new backend services integrate seamlessly with your existing frontend components:

#### 1. **Structure to IUPAC Naming** (StructureToNamePage.tsx)
- Use `/api/cheminformatics/naming/structure-to-iupac` endpoint
- Supports batch processing with `/batch-structure-to-iupac`
- Add caching for better performance

#### 2. **Molecular Descriptors** (MolecularDescriptorsPage.tsx) 
- Use `/api/cheminformatics/descriptors/calculate` for single molecules
- Use `/api/cheminformatics/descriptors/batch-calculate` for QSAR datasets
- Export results with `/api/cheminformatics/export/data`

#### 3. **3D Structure Viewer** (ThreeDVisualizationPage.tsx)
- Use `/api/cheminformatics/conformers/generate` for 3D structures
- Export 3D data with `/api/cheminformatics/conformers/export`
- Support multiple conformers with alignment

#### 4. **Format Converter** (FormatConverterPage.tsx)
- Use `/api/cheminformatics/convert/structure` for single conversions
- Use `/api/cheminformatics/convert/batch` for bulk conversions
- Validate conversion chains before processing

#### 5. **Structure Search** (StructureSearchPage.tsx)
- Initialize database with `/api/cheminformatics/search/initialize-database`
- Perform searches with `/api/cheminformatics/search/substructure` and `/api/cheminformatics/search/similarity`
- Combined search for comprehensive results

#### 6. **Dashboard Enhancements**
- Add analytics widgets using `/api/cheminformatics/analytics/analyze-polymer`
- Performance monitoring with `/api/cache/performance`
- Error tracking with error service endpoints

## Database Structure

### Enhanced Polymer Data Model
```json
{
  "id": "polymer_unique_id",
  "smiles": "chemical_structure",
  "analysis": {
    "basic_properties": {
      "molecular_weight": 180.16,
      "molecular_formula": "C9H8O4",
      "complexity_score": 0.45,
      "atom_count": 21,
      "bond_count": 22
    },
    "predictions": {
      "degradability_score": 0.78,
      "synthesizability_score": 0.85,
      "has_kill_switch": true,
      "prediction_confidence": 0.92
    },
    "descriptors": {
      "descriptors": {
        "RDKit_MolWt": 180.16,
        "RDKit_LogP": 1.23,
        "Mordred_TPSA": 63.6
      }
    },
    "safety": {
      "risk_score": 0.2,
      "alerts": [],
      "recommendations": []
    },
    "overall_scores": {
      "performance_score": 0.82,
      "manufacturability_score": 0.75,
      "safety_score": 0.8,
      "composite_score": 0.81
    }
  },
  "metadata": {
    "created_at": "2024-01-01T00:00:00Z",
    "analyzed_at": "2024-01-01T00:00:00Z",
    "domain": "agriculture",
    "trigger_condition": "pH < 5"
  }
}
```

## Performance Optimizations

1. **Caching Strategy:**
   - Memory cache for frequently accessed data
   - Disk cache for larger datasets
   - Service-specific cache partitioning

2. **Parallel Processing:**
   - Async/await patterns throughout
   - ThreadPoolExecutor for CPU-intensive tasks
   - Batch processing for multiple operations

3. **Resource Management:**
   - Connection pooling for database operations
   - Memory monitoring and cleanup
   - Automatic cache expiration

## Security Considerations

1. **Input Validation:**
   - Structure validation before processing
   - File size limits for uploads
   - Rate limiting for API endpoints

2. **Error Handling:**
   - Sanitized error messages
   - Comprehensive logging
   - No sensitive data in responses

3. **Resource Limits:**
   - Maximum batch sizes
   - Timeout configurations
   - Memory usage monitoring

## Deployment Notes

1. **Dependencies:**
   ```bash
   pip install rdkit-pypi mordred pandas numpy scikit-learn
   pip install psutil fastapi uvicorn
   ```

2. **Configuration:**
   - Set cache directories with appropriate permissions
   - Configure log rotation
   - Set up monitoring alerts

3. **Scaling:**
   - Services are stateless and horizontally scalable
   - Cache can be distributed with Redis/Memcached
   - Database can be scaled independently

## API Response Formats

All endpoints follow consistent response patterns:

**Success Response:**
```json
{
  "success": true,
  "data": {...},
  "metadata": {
    "timestamp": "2024-01-01T00:00:00Z",
    "processing_time": 0.123
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Error description",
  "error_code": "VALIDATION_ERROR",
  "details": {...}
}
```

## Getting Started

1. **Initialize Services:**
   ```python
   # In your main application
   from backend.services import CacheService, ErrorService
   
   cache_service = CacheService()
   error_service = ErrorService()
   ```

2. **Test Endpoints:**
   ```bash
   # Health check
   curl http://localhost:8000/api/cheminformatics/health
   
   # Basic naming
   curl -X POST http://localhost:8000/api/cheminformatics/naming/structure-to-iupac \
        -H "Content-Type: application/json" \
        -d '{"structure": "CCO", "input_format": "smiles"}'
   ```

3. **Frontend Integration:**
   - Update API base URLs to include new endpoints
   - Add error handling for new response formats
   - Implement caching on frontend for better UX

This comprehensive backend enhancement provides your polymer research platform with industry-standard cheminformatics capabilities, making it suitable for professional research and development workflows.

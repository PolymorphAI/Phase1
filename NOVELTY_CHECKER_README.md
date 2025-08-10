# Patent Novelty Checker for Polymers

A comprehensive system to check if generated polymers are novel discoveries or already exist in patents. This system searches across multiple patent databases and chemical databases to determine the novelty of polymer structures.

## 🚀 Features

- **Multi-Database Search**: Searches PubChem, ChEMBL, Lens.org, and Google Patents
- **Exact Structure Matching**: Finds exact matches using InChIKey and canonical SMILES
- **Similarity Analysis**: Uses RDKit fingerprints for Tanimoto similarity (≥0.85)
- **Text-Based Search**: Searches patent text for IUPAC names and chemical descriptions
- **Novelty Scoring**: Calculates a 0-1 novelty score with recommendations
- **API Integration**: RESTful API endpoints for easy integration
- **Detailed Reporting**: Saves comprehensive results to JSON files

## 📋 Requirements

### Python Dependencies
```bash
pip install rdkit requests google-cloud-bigquery
```

### API Keys (Optional but Recommended)
- **Lens.org API Key**: For patent text search
- **Google Cloud BigQuery**: For Google Patents search

## 🔧 Setup

### 1. Environment Variables
Create a `.env` file in your project root:

```bash
# Optional API keys for enhanced functionality
LENS_API_KEY=your_lens_api_key_here
GCP_PROJECT_ID=your_google_cloud_project_id
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Get API Keys (Optional)

#### Lens.org API Key
1. Go to [Lens.org](https://www.lens.org/)
2. Create a free account
3. Navigate to API settings
4. Generate an API key

#### Google Cloud BigQuery
1. Create a Google Cloud Project
2. Enable BigQuery API
3. Create a service account and download credentials
4. Set the `GOOGLE_APPLICATION_CREDENTIALS` environment variable

## 🧪 Usage

### Basic Usage

```python
from backend.utils.novelty_checker import PatentNoveltyChecker

# Initialize the checker
checker = PatentNoveltyChecker()

# Check novelty of a polymer
result = checker.check_novelty("CCO")

print(f"Novelty Score: {result.novelty_score:.2f}")
print(f"Recommendation: {result.recommendation}")
print(f"Total Patents Found: {result.total_patents_found}")
```

### API Endpoints

#### 1. Check Novelty of Existing Polymer
```bash
POST /api/novelty-check
Content-Type: application/json

{
  "smiles": "CCO"
}
```

**Response:**
```json
{
  "input_smiles": "CCO",
  "canonical_smiles": "CCO",
  "inchikey": "LFQSCWFLJHTTHZ-UHFFFAOYSA-N",
  "iupac_name": "ethanol",
  "novelty_score": 0.15,
  "recommendation": "KNOWN - Extensive patent coverage detected",
  "total_patents_found": 25,
  "exact_matches": [...],
  "similar_matches": [...],
  "text_matches": [...],
  "search_timestamp": "2024-01-15T10:30:00"
}
```

#### 2. Generate Polymer with Novelty Check
```bash
POST /api/generate-with-novelty-check
Content-Type: application/json

{
  "domain": "agriculture",
  "trigger_condition": "pH < 5"
}
```

**Response:**
```json
{
  "polymer": {
    "smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
    "has_kill_switch": true,
    "degradability_score": 0.85,
    "synthesizability_score": 0.72,
    "visualization": {...},
    "nomenclature": {...}
  },
  "novelty_analysis": {
    "novelty_score": 0.78,
    "recommendation": "LIKELY NOVEL - Consider patent filing with thorough prior art search",
    "total_patents_found": 3,
    "exact_matches": 0,
    "similar_matches": 2,
    "text_matches": 1,
    "canonical_smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
    "inchikey": "ABC123DEF456",
    "iupac_name": "2-methyl-4-phenylbutanoic acid"
  }
}
```

## 📊 Novelty Scoring

The system calculates a novelty score from 0.0 to 1.0:

- **0.8-1.0**: HIGHLY NOVEL - Strong candidate for patent filing
- **0.6-0.8**: LIKELY NOVEL - Consider patent filing with thorough prior art search
- **0.4-0.6**: POTENTIALLY NOVEL - Requires detailed patent attorney review
- **0.2-0.4**: LIKELY KNOWN - Multiple patent references found
- **0.0-0.2**: KNOWN - Extensive patent coverage detected

### Scoring Weights
- **Exact Matches**: 0.8 weight (strongest indicator)
- **Similar Matches**: 0.4 weight (moderate indicator)
- **Text Matches**: 0.2 weight (weakest indicator)

## 🔍 Search Databases

### 1. PubChem
- **Purpose**: Exact structure matching
- **Method**: InChIKey lookup
- **Coverage**: Chemical compounds and their patent references
- **Cost**: Free

### 2. ChEMBL
- **Purpose**: Exact structure matching
- **Method**: SMILES lookup
- **Coverage**: Bioactive molecules and patents
- **Cost**: Free

### 3. Lens.org (Optional)
- **Purpose**: Full-text patent search
- **Method**: Text search for InChIKey, SMILES, IUPAC names
- **Coverage**: Global patent database
- **Cost**: Free tier available

### 4. Google Patents BigQuery (Optional)
- **Purpose**: Large-scale patent text search
- **Method**: SQL queries on patent text
- **Coverage**: US and international patents
- **Cost**: Free for small queries, pay-per-use for large queries

## 🧪 Testing

Run the test script to verify functionality:

```bash
python test_novelty_checker.py
```

This will test:
- Direct novelty checker functionality
- API endpoint integration
- Sample polymers with known novelty status

## 📁 File Structure

```
backend/
├── utils/
│   └── novelty_checker.py    # Main novelty checker class
├── api/
│   └── routes.py             # API endpoints
└── schemas/
    └── polymer.py            # Pydantic models

test_novelty_checker.py       # Test script
NOVELTY_CHECKER_README.md     # This file
```

## 🔧 Configuration

### Customizing Search Parameters

```python
checker = PatentNoveltyChecker(
    lens_api_key="your_key",      # Optional
    gcp_project_id="your_project"  # Optional
)

# Adjust similarity threshold
checker.similarity_threshold = 0.90  # More strict
```

### Saving Results

```python
# Save detailed results to JSON file
filename = checker.save_novelty_result(result)
print(f"Results saved to: {filename}")
```

## 🚀 Performance Tips

### 1. Caching
Implement Redis caching for repeated queries:

```python
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cached_novelty_check(smiles):
    cache_key = f"novelty:{smiles}"
    cached_result = redis_client.get(cache_key)
    
    if cached_result:
        return json.loads(cached_result)
    
    result = checker.check_novelty(smiles)
    redis_client.setex(cache_key, 3600, json.dumps(result.__dict__))
    return result
```

### 2. Batch Processing
For multiple polymers:

```python
def batch_novelty_check(smiles_list):
    results = []
    for smiles in smiles_list:
        try:
            result = checker.check_novelty(smiles)
            results.append(result)
        except Exception as e:
            print(f"Error checking {smiles}: {e}")
    return results
```

### 3. Rate Limiting
Respect API rate limits:

```python
import time

def rate_limited_search(func, delay=1.0):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        time.sleep(delay)
        return result
    return wrapper
```

## ⚠️ Important Notes

### Legal Disclaimer
- This tool is for research purposes only
- Results should be verified by patent attorneys
- Not a substitute for professional patent searches
- Always consult legal professionals before filing patents

### Limitations
- Free APIs have rate limits
- Some databases may be incomplete
- Chemical structure recognition from images not included
- Patent claim analysis is basic

### Recommendations
1. **For Research**: Use as a preliminary screening tool
2. **For Patent Filing**: Always follow up with professional patent searches
3. **For Production**: Implement caching and rate limiting
4. **For Accuracy**: Combine with manual patent searches

## 🔮 Future Enhancements

### Planned Features
- [ ] Image-based structure recognition (OSRA integration)
- [ ] Patent claim analysis
- [ ] Machine learning-based novelty prediction
- [ ] Integration with more patent databases
- [ ] Real-time patent monitoring
- [ ] Patent family analysis

### Contributing
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## 📞 Support

For questions or issues:
1. Check the test script for examples
2. Review the API documentation
3. Check the logs for error messages
4. Verify API keys are correctly set

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

# PolyMorph-AI Testing Guide

## 🚀 **Quick Start**

Your application is now running with improved error handling and validation. Here's how to test each service:

## 📋 **Valid SMILES Examples**

Use these valid SMILES strings for testing:

- `CCO` - Ethanol
- `CC(=O)O` - Acetic acid  
- `CC(=O)C` - Acetone
- `c1ccccc1` - Benzene
- `CCOC` - Diethyl ether
- `CC(C)O` - Isopropanol

## 🧪 **Testing Each Service**

### 1. **Structure → IUPAC Naming**
- **URL**: http://localhost:3001/structure-naming
- **Test Input**: `CC(=O)O`
- **Expected Result**: 
  - IUPAC Name: acetic acid
  - Canonical SMILES: CC(=O)O
  - Molecular Weight: 60.02 g/mol
  - InChI Key: QTBSBXVTEAMEQO-UHFFFAOYSA-N

### 2. **Molecular Descriptors**
- **URL**: http://localhost:3001/molecular-descriptors
- **Test Input**: `CCO`
- **Expected Result**: Table with molecular descriptors and properties

### 3. **3D Structure Viewer**
- **URL**: http://localhost:3001/structure-viewer
- **Test Input**: `c1ccccc1`
- **Expected Result**: 3D conformer data (viewer placeholder will show)

### 4. **Chemical Format Converter**
- **URL**: http://localhost:3001/format-converter
- **Test Input**: `CCO` (SMILES to MOL)
- **Expected Result**: MOL format structure data

### 5. **Structure Search**
- **URL**: http://localhost:3001/structure-search
- **Test Input**: `CCO`
- **Expected Result**: List of similar molecules from the database

## 🔧 **Troubleshooting**

### If you still see "no results":

1. **Check Browser Console** (F12 → Console tab)
   - Look for API request/response logs
   - Check for any error messages

2. **Verify Backend is Running**:
   ```bash
   # Test backend directly
   curl -X POST http://localhost:8000/api/cheminformatics/naming/structure-to-iupac \
     -H "Content-Type: application/json" \
     -d '{"structure": "CCO", "input_format": "smiles"}'
   ```

3. **Common Issues**:
   - **Invalid SMILES**: Don't use "cho" or "cooh" - use valid SMILES like "CCO"
   - **CORS Issues**: Backend should allow requests from localhost:3001
   - **Network Issues**: Check if both servers are running

## 📊 **Expected API Responses**

### Structure Naming Response:
```json
{
  "iupac_name": "acetic acid",
  "canonical_smiles": "CC(=O)O",
  "molecular_weight": 60.021129368000004,
  "inchikey": "QTBSBXVTEAMEQO-UHFFFAOYSA-N",
  "success": true
}
```

### Format Conversion Response:
```json
{
  "success": true,
  "converted_structure": "MOL file content...",
  "metadata": {
    "molecular_formula": "C2H6O",
    "molecular_weight": 46.041864812
  }
}
```

## 🎯 **Success Indicators**

✅ **Working correctly when you see:**
- Results displayed in the right panel
- No error messages
- Console logs showing API calls and responses
- Molecular weight, InChI keys, and other properties displayed

❌ **Still needs fixing when you see:**
- Empty result fields
- "No results to display" messages
- Error messages about invalid structure
- Console errors about API calls

## 🚨 **Important Notes**

1. **Always use valid SMILES syntax**
2. **Check browser console for debugging info**
3. **Both frontend (3001) and backend (8000) must be running**
4. **The 3D viewer is a placeholder - focus on the data generation**

Try these examples and let me know what you see in the results! 
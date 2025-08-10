from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
import json
from pathlib import Path
import os
import asyncio
import time
from datetime import datetime

from backend.models.polymer_generator import PolymerGenerator
from backend.models.gnn_model import DegradabilityPredictor
from backend.schemas.polymer import PolymerRequest, PolymerResponse, PredictionRequest, NomenclatureData
# from backend.utils.novelty_checker import PatentNoveltyChecker  # Disabled for now
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

# Import the new cheminformatics routes
from .cheminformatics_routes import router as cheminformatics_router
from .cache_routes import router as cache_router

# Initialize the predictor
model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'models', 'gnn_model.pt')
print(f"Loading model from: {model_path}")
print(f"Model file exists: {os.path.exists(model_path)}")
try:
    predictor = DegradabilityPredictor(model_path=model_path)
    print("✅ Model loaded successfully!")
except FileNotFoundError:
    print("❌ Model file not found, using default weights")
    predictor = DegradabilityPredictor()
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("Using default weights")
    predictor = DegradabilityPredictor()

router = APIRouter()
generator = PolymerGenerator()

# Include cheminformatics and cache routes
router.include_router(cheminformatics_router)
router.include_router(cache_router)

# Initialize novelty checker (disabled for now)
# novelty_checker = PatentNoveltyChecker()

# Initialize history file
history_file = Path("data/history.json")
history_file.parent.mkdir(exist_ok=True)
if not history_file.exists():
    with open(history_file, "w") as f:
        json.dump([], f)

# Store for batch generation status
batch_generation_status = {
    "is_running": False,
    "current_polymer": 0,
    "total_polymers": 0,
    "results": [],
    "start_time": None,
    "end_time": None
}

@router.post("/generate", response_model=PolymerResponse)
async def generate_polymer(request: PolymerRequest):
    try:
        print(f"Generating polymer for domain: {request.domain}, trigger: {request.trigger_condition}")
        
        # Generate polymer
        smiles = generator.generate_polymer(request.domain, request.trigger_condition)
        print(f"Generated SMILES: {smiles}")
        
        # Check for kill switch and predict scores
        has_kill_switch = generator.check_kill_switch(smiles)
        print(f"Kill switch present: {has_kill_switch}")
        
        print(f"Using model to predict properties for: {smiles}")
        predictions = predictor.predict(smiles)
        print(f"Model predictions: {predictions}")
        
        # Get molecule properties for visualization
        molecule_properties = generator.get_molecule_properties(smiles)
        print(f"Molecule properties: {molecule_properties}")
        
        # Generate nomenclature data
        nomenclature_data = generator.generate_nomenclature(smiles, request.domain)
        print(f"Nomenclature data: {nomenclature_data}")
        
        # Skip novelty check for now to avoid errors
        novelty_analysis = {
            "novelty_score": 0.5,
            "recommendation": "Novelty analysis disabled",
            "total_patents_found": 0,
            "exact_matches": 0,
            "similar_matches": 0,
            "text_matches": 0,
            "canonical_smiles": smiles,
            "inchikey": "",
            "iupac_name": "Unknown",
            "is_novel": False,
            "discovery_status": "ANALYSIS DISABLED"
        }
        
        # Create response
        response_data = {
            "smiles": smiles,
            "has_kill_switch": has_kill_switch,
            "degradability_score": predictions["degradability"],
            "synthesizability_score": predictions["synthesizability"],
            "visualization": molecule_properties,
            "nomenclature": {
                "name": nomenclature_data["name"],
                "formula": nomenclature_data["formula"],
                "functional_groups": nomenclature_data["functional_groups"],
                "structure_type": nomenclature_data["structure_type"]
            }
        }
        
        # Add novelty analysis if available
        if novelty_analysis:
            response_data["novelty_analysis"] = novelty_analysis
        
        # Save to history
        with open(history_file, "r+") as f:
            history = json.load(f)
            history.append(response_data)
            f.seek(0)
            json.dump(history, f)
        
        return response_data
        
    except Exception as e:
        print(f"Error in generate_polymer: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate polymer: {str(e)}")

@router.post("/predict")
async def predict_degradability(request: PredictionRequest):
    try:
        score = predictor.predict(request.smiles)
        return {"score": score}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# @router.post("/novelty-check")
# async def check_polymer_novelty(request: PredictionRequest):
#     """
#     Check if a polymer is novel by searching patent databases.
#     Returns novelty score and patent matches found.
#     """
#     # Disabled for now to avoid errors
#     pass

# @router.post("/generate-with-novelty-check")
# async def generate_polymer_with_novelty_check(request: PolymerRequest):
#     """
#     Generate a polymer and immediately check its novelty.
#     Returns both generation results and novelty analysis.
#     """
#     # Disabled for now to avoid errors
#     pass
        
        # Create comprehensive response
        response = {
            "polymer": {
                "smiles": smiles,
                "has_kill_switch": has_kill_switch,
                "degradability_score": predictions["degradability"],
                "synthesizability_score": predictions["synthesizability"],
                "visualization": molecule_properties,
                "nomenclature": {
                    "name": nomenclature_data["name"],
                    "formula": nomenclature_data["formula"],
                    "functional_groups": nomenclature_data["functional_groups"],
                    "structure_type": nomenclature_data["structure_type"]
                }
            },
            "novelty_analysis": {
                "novelty_score": novelty_result.novelty_score,
                "recommendation": novelty_result.recommendation,
                "total_patents_found": novelty_result.total_patents_found,
                "exact_matches": len(novelty_result.exact_matches),
                "similar_matches": len(novelty_result.similar_matches),
                "text_matches": len(novelty_result.text_matches),
                "canonical_smiles": novelty_result.canonical_smiles,
                "inchikey": novelty_result.inchikey,
                "iupac_name": novelty_result.iupac_name,
                "is_novel": novelty_result.novelty_score >= 0.6,
                "discovery_status": "NEW DISCOVERY" if novelty_result.novelty_score >= 0.6 else "EXISTING MOLECULE"
            }
        }
        
        # Save to history
        with open(history_file, "r+") as f:
            history = json.load(f)
            history.append(response)
            f.seek(0)
            json.dump(history, f)
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/start-batch-generation")
async def start_batch_generation(request: dict):
    """
    Start timed batch generation with automatic novelty checking.
    Request should include:
    - total_polymers: number of polymers to generate
    - interval_seconds: time between generations
    - domain: application domain
    - trigger_condition: trigger condition
    """
    try:
        if batch_generation_status["is_running"]:
            raise HTTPException(status_code=400, detail="Batch generation already running")
        
        # Initialize batch generation
        batch_generation_status.update({
            "is_running": True,
            "current_polymer": 0,
            "total_polymers": request.get("total_polymers", 10),
            "interval_seconds": request.get("interval_seconds", 30),
            "domain": request.get("domain", "agriculture"),
            "trigger_condition": request.get("trigger_condition", "pH < 5"),
            "results": [],
            "start_time": datetime.now(),
            "end_time": None
        })
        
        # Start background task
        asyncio.create_task(run_batch_generation())
        
        return {
            "message": "Batch generation started",
            "total_polymers": batch_generation_status["total_polymers"],
            "interval_seconds": batch_generation_status["interval_seconds"],
            "start_time": batch_generation_status["start_time"].isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/batch-status")
async def get_batch_status():
    """Get current status of batch generation"""
    try:
        return {
            "is_running": batch_generation_status["is_running"],
            "current_polymer": batch_generation_status["current_polymer"],
            "total_polymers": batch_generation_status["total_polymers"],
            "progress_percentage": (batch_generation_status["current_polymer"] / batch_generation_status["total_polymers"] * 100) if batch_generation_status["total_polymers"] > 0 else 0,
            "start_time": batch_generation_status["start_time"].isoformat() if batch_generation_status["start_time"] else None,
            "end_time": batch_generation_status["end_time"].isoformat() if batch_generation_status["end_time"] else None,
            "results_count": len(batch_generation_status["results"]),
            "latest_results": batch_generation_status["results"][-5:] if batch_generation_status["results"] else []
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stop-batch-generation")
async def stop_batch_generation():
    """Stop the current batch generation"""
    try:
        batch_generation_status["is_running"] = False
        batch_generation_status["end_time"] = datetime.now()
        
        return {
            "message": "Batch generation stopped",
            "total_generated": len(batch_generation_status["results"]),
            "end_time": batch_generation_status["end_time"].isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/batch-results")
async def get_batch_results():
    """Get all results from batch generation"""
    try:
        return {
            "total_results": len(batch_generation_status["results"]),
            "results": batch_generation_status["results"],
            "novel_discoveries": len([r for r in batch_generation_status["results"] if r.get("novelty_analysis", {}).get("is_novel", False)]),
            "existing_molecules": len([r for r in batch_generation_status["results"] if not r.get("novelty_analysis", {}).get("is_novel", True)])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/structure-naming")
async def structure_to_iupac(request: dict):
    """
    Convert chemical structure (SMILES or MOL) to IUPAC name
    """
    try:
        input_type = request.get("input_type", "smiles")
        input_data = request.get("input", "")
        
        if not input_data:
            raise HTTPException(status_code=400, detail="Input data is required")
        
        # Parse the input
        if input_type == "smiles":
            mol = Chem.MolFromSmiles(input_data)
        elif input_type == "mol":
            mol = Chem.MolFromMolBlock(input_data)
        else:
            raise HTTPException(status_code=400, detail="Invalid input type")
        
        if mol is None:
            raise HTTPException(status_code=400, detail="Invalid chemical structure")
        
        # Generate IUPAC name
        try:
            iupac_name = rdMolDescriptors.CalcIUPACName(mol)
        except:
            # Fallback to basic naming if IUPAC fails
            iupac_name = "Unable to generate IUPAC name"
        
        # Get canonical SMILES
        canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
        
        # Get InChI key
        inchikey = Chem.MolToInchiKey(mol)
        
        # Calculate molecular weight
        molecular_weight = rdMolDescriptors.CalcExactMolWt(mol)
        
        return {
            "iupac_name": iupac_name,
            "canonical_smiles": canonical_smiles,
            "inchikey": inchikey,
            "molecular_weight": molecular_weight,
            "input_type": input_type,
            "success": True
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in structure naming: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process structure: {str(e)}")

@router.post("/molecular-descriptors")
async def calculate_molecular_descriptors(request: dict):
    """
    Calculate molecular descriptors for a given SMILES string
    """
    try:
        smiles = request.get("smiles", "")
        selected_descriptors = request.get("descriptors", [])
        
        if not smiles:
            raise HTTPException(status_code=400, detail="SMILES string is required")
        
        # Parse the molecule
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            raise HTTPException(status_code=400, detail="Invalid SMILES string")
        
        # Calculate basic properties
        molecular_weight = rdMolDescriptors.CalcExactMolWt(mol)
        atom_count = mol.GetNumAtoms()
        bond_count = mol.GetNumBonds()
        
        # Calculate descriptors
        descriptors = {}
        
        # Topological descriptors
        if not selected_descriptors or "Wiener Index" in selected_descriptors:
            try:
                descriptors["Wiener Index"] = rdMolDescriptors.CalcWienerIndex(mol)
            except:
                descriptors["Wiener Index"] = None
        
        if not selected_descriptors or "Randic Index" in selected_descriptors:
            try:
                descriptors["Randic Index"] = rdMolDescriptors.CalcRandicIndex(mol)
            except:
                descriptors["Randic Index"] = None
        
        # Constitutional descriptors
        if not selected_descriptors or "Molecular Weight" in selected_descriptors:
            descriptors["Molecular Weight"] = molecular_weight
        
        if not selected_descriptors or "Atom Count" in selected_descriptors:
            descriptors["Atom Count"] = atom_count
        
        if not selected_descriptors or "Bond Count" in selected_descriptors:
            descriptors["Bond Count"] = bond_count
        
        # Ring count
        if not selected_descriptors or "Ring Count" in selected_descriptors:
            try:
                descriptors["Ring Count"] = rdMolDescriptors.CalcNumRings(mol)
            except:
                descriptors["Ring Count"] = None
        
        # LogP
        if not selected_descriptors or "LogP" in selected_descriptors:
            try:
                descriptors["LogP"] = rdMolDescriptors.CalcCrippenDescriptors(mol)[0]
            except:
                descriptors["LogP"] = None
        
        # TPSA (Topological Polar Surface Area)
        if not selected_descriptors or "TPSA" in selected_descriptors:
            try:
                descriptors["TPSA"] = rdMolDescriptors.CalcTPSA(mol)
            except:
                descriptors["TPSA"] = None
        
        # H-bond donors and acceptors
        if not selected_descriptors or "H-bond Donors" in selected_descriptors:
            try:
                descriptors["H-bond Donors"] = rdMolDescriptors.CalcNumHBD(mol)
            except:
                descriptors["H-bond Donors"] = None
        
        if not selected_descriptors or "H-bond Acceptors" in selected_descriptors:
            try:
                descriptors["H-bond Acceptors"] = rdMolDescriptors.CalcNumHBA(mol)
            except:
                descriptors["H-bond Acceptors"] = None
        
        return {
            "smiles": smiles,
            "molecular_weight": molecular_weight,
            "atom_count": atom_count,
            "bond_count": bond_count,
            "total_descriptors": len(descriptors),
            "descriptors": descriptors,
            "success": True
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in molecular descriptors: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to calculate descriptors: {str(e)}")

async def run_batch_generation():
    """Background task to run batch generation with novelty checking"""
    try:
        while (batch_generation_status["is_running"] and 
               batch_generation_status["current_polymer"] < batch_generation_status["total_polymers"]):
            
            # Generate polymer
            smiles = generator.generate_polymer(
                batch_generation_status["domain"], 
                batch_generation_status["trigger_condition"]
            )
            
            # Check for kill switch and predict scores
            has_kill_switch = generator.check_kill_switch(smiles)
            predictions = predictor.predict(smiles)
            
            # Get molecule properties
            molecule_properties = generator.get_molecule_properties(smiles)
            
            # Generate nomenclature data
            nomenclature_data = generator.generate_nomenclature(
                smiles, 
                batch_generation_status["domain"]
            )
            
            # Perform novelty check
            novelty_result = novelty_checker.check_novelty(smiles)
            
            # Create result
            result = {
                "polymer_number": batch_generation_status["current_polymer"] + 1,
                "generation_time": datetime.now().isoformat(),
                "polymer": {
                    "smiles": smiles,
                    "has_kill_switch": has_kill_switch,
                    "degradability_score": predictions["degradability"],
                    "synthesizability_score": predictions["synthesizability"],
                    "visualization": molecule_properties,
                    "nomenclature": {
                        "name": nomenclature_data["name"],
                        "formula": nomenclature_data["formula"],
                        "functional_groups": nomenclature_data["functional_groups"],
                        "structure_type": nomenclature_data["structure_type"]
                    }
                },
                "novelty_analysis": {
                    "novelty_score": novelty_result.novelty_score,
                    "recommendation": novelty_result.recommendation,
                    "total_patents_found": novelty_result.total_patents_found,
                    "exact_matches": len(novelty_result.exact_matches),
                    "similar_matches": len(novelty_result.similar_matches),
                    "text_matches": len(novelty_result.text_matches),
                    "canonical_smiles": novelty_result.canonical_smiles,
                    "inchikey": novelty_result.inchikey,
                    "iupac_name": novelty_result.iupac_name,
                    "is_novel": novelty_result.novelty_score >= 0.6,
                    "discovery_status": "NEW DISCOVERY" if novelty_result.novelty_score >= 0.6 else "EXISTING MOLECULE"
                }
            }
            
            # Add to results
            batch_generation_status["results"].append(result)
            batch_generation_status["current_polymer"] += 1
            
            # Save to history
            with open(history_file, "r+") as f:
                history = json.load(f)
                history.append(result)
                f.seek(0)
                json.dump(history, f)
            
            # Wait for next generation
            if batch_generation_status["is_running"] and batch_generation_status["current_polymer"] < batch_generation_status["total_polymers"]:
                await asyncio.sleep(batch_generation_status["interval_seconds"])
        
        # Mark as completed
        batch_generation_status["is_running"] = False
        batch_generation_status["end_time"] = datetime.now()
        
    except Exception as e:
        batch_generation_status["is_running"] = False
        batch_generation_status["end_time"] = datetime.now()
        print(f"Error in batch generation: {e}")

@router.get("/history")
async def get_history():
    try:
        with open(history_file, "r") as f:
            history = json.load(f)
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
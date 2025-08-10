from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class Domain(BaseModel):
    name: str
    description: str

class PolymerRequest(BaseModel):
    domain: str
    trigger_condition: str

class NomenclatureData(BaseModel):
    name: str
    formula: str
    functional_groups: List[str]
    structure_type: str

class NoveltyAnalysis(BaseModel):
    novelty_score: float
    recommendation: str
    total_patents_found: int
    exact_matches: int
    similar_matches: int
    text_matches: int
    canonical_smiles: str
    inchikey: str
    iupac_name: str
    is_novel: bool
    discovery_status: str  # "NEW DISCOVERY" or "EXISTING MOLECULE"

class PolymerResponse(BaseModel):
    smiles: str
    has_kill_switch: bool
    degradability_score: float
    synthesizability_score: float
    visualization: Dict[str, Any]
    nomenclature: NomenclatureData
    novelty_analysis: Optional[NoveltyAnalysis] = None  # Made optional again

class PredictionRequest(BaseModel):
    smiles: str 
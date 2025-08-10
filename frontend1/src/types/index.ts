export interface User {
  id: string;
  username: string;
  email: string;
  createdAt: string;
}

export interface PolymerRequest {
  domain: 'agriculture' | 'water' | 'urban';
  trigger_condition?: string;
}

export interface NomenclatureData {
  name: string;
  formula: string;
  functional_groups: string[];
  structure_type: string;
}

export interface NoveltyAnalysis {
  novelty_score: number;
  recommendation: string;
  total_patents_found: number;
  exact_matches: number;
  similar_matches: number;
  text_matches: number;
  canonical_smiles: string;
  inchikey: string;
  iupac_name: string;
  is_novel: boolean;
  discovery_status: string;
}

export interface MoleculeVisualization {
  atoms: Array<{
    symbol: string;
    atomic_num: number;
    formal_charge: number;
    is_aromatic: boolean;
    hybridization: string;
  }>;
  bonds: Array<{
    bond_type: string;
    is_conjugated: boolean;
    is_aromatic: boolean;
    begin_atom_idx: number;
    end_atom_idx: number;
  }>;
  num_rings: number;
  molecular_weight: number;
  num_rotatable_bonds: number;
  num_h_donors: number;
  num_h_acceptors: number;
}

export interface PolymerResponse {
  smiles: string;
  has_kill_switch: boolean;
  degradability_score: number;
  synthesizability_score: number;
  nomenclature?: NomenclatureData;
  visualization?: MoleculeVisualization;
  novelty_analysis?: NoveltyAnalysis;
}

export interface PredictionRequest {
  smiles: string;
}

export interface AuthFormData {
  username: string;
  email: string;
  password: string;
  confirmPassword: string;
}

export interface TriggerOption {
  value: string;
  label: string;
}

export interface DomainConfig {
  name: string;
  description: string;
  icon: string;
  triggers: TriggerOption[];
  color: string;
}

export interface GenerationHistory {
  id: string;
  timestamp: string;
  polymer: PolymerResponse;
  request: PolymerRequest;
} 
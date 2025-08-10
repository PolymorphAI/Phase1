import { PolymerRequest, PolymerResponse } from '@/types';

// Mock polymer generation function
export const generateMockPolymer = (request: PolymerRequest): PolymerResponse => {
  const { domain, trigger_condition } = request;
  
  // Sample SMILES strings for different domains
  const sampleSmiles = {
    agriculture: [
      'CC(C)(C)OC(=O)N[C@@H](CC1=CC=CC=C1)C(=O)O',
      'CC(C)(C)OC(=O)N[C@@H](CC(C)C)C(=O)O',
      'CC(C)(C)OC(=O)N[C@@H](CC1=CC=C(C=C1)Cl)C(=O)O'
    ],
    water: [
      'CC(C)(C)OC(=O)N[C@@H](CC1=CC=CC=C1)C(=O)O',
      'CC(C)(C)OC(=O)N[C@@H](CC(C)C)C(=O)O',
      'CC(C)(C)OC(=O)N[C@@H](CC1=CC=C(C=C1)Cl)C(=O)O'
    ],
    urban: [
      'CC(C)(C)OC(=O)N[C@@H](CC1=CC=CC=C1)C(=O)O',
      'CC(C)(C)OC(=O)N[C@@H](CC(C)C)C(=O)O',
      'CC(C)(C)OC(=O)N[C@@H](CC1=CC=C(C=C1)Cl)C(=O)O'
    ]
  };

  const smiles = sampleSmiles[domain][Math.floor(Math.random() * sampleSmiles[domain].length)];
  
  return {
    smiles,
    has_kill_switch: Math.random() > 0.3, // 70% chance of having kill switch
    degradability_score: 0.7 + Math.random() * 0.3, // 0.7-1.0
    synthesizability_score: 0.6 + Math.random() * 0.4, // 0.6-1.0
    nomenclature: {
      name: `${domain.charAt(0).toUpperCase() + domain.slice(1)} Polymer ${Math.floor(Math.random() * 1000)}`,
      formula: 'C15H21NO4',
      functional_groups: ['Ester', 'Amide', 'Carboxylic Acid'],
      structure_type: 'Linear Polymer'
    },
    visualization: {
      atoms: [
        { symbol: 'C', atomic_num: 6, formal_charge: 0, is_aromatic: false, hybridization: 'sp3' },
        { symbol: 'O', atomic_num: 8, formal_charge: 0, is_aromatic: false, hybridization: 'sp2' },
        { symbol: 'N', atomic_num: 7, formal_charge: 0, is_aromatic: false, hybridization: 'sp2' }
      ],
      bonds: [
        { bond_type: 'single', is_conjugated: false, is_aromatic: false, begin_atom_idx: 0, end_atom_idx: 1 },
        { bond_type: 'double', is_conjugated: false, is_aromatic: false, begin_atom_idx: 1, end_atom_idx: 2 }
      ],
      num_rings: 1,
      molecular_weight: 279.33,
      num_rotatable_bonds: 8,
      num_h_donors: 2,
      num_h_acceptors: 4
    }
  };
};

// Mock API delay to simulate real API call
const delay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

export const mockPolymerAPI = {
  generate: async (request: PolymerRequest): Promise<PolymerResponse> => {
    await delay(1500); // Simulate API delay
    return generateMockPolymer(request);
  },

  predict: async (request: { smiles: string }): Promise<{ score: number }> => {
    await delay(500);
    return { score: 0.7 + Math.random() * 0.3 };
  },

  getHistory: async (): Promise<PolymerResponse[]> => {
    await delay(300);
    return [];
  }
}; 
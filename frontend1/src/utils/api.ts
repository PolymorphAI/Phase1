import axios from 'axios';
import { PolymerRequest, PolymerResponse, PredictionRequest } from '@/types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // Increased timeout to 60 seconds for novelty checks
});

// Add request interceptor for authentication
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  console.log('API Request:', config.method?.toUpperCase(), config.url, config.data);
  return config;
});

// Add response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.data);
    return response;
  },
  (error) => {
    console.error('API Error:', error.response?.status, error.response?.data, error.message);
    if (error.response?.status === 401) {
      localStorage.removeItem('authToken');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Test API connection
export const testAPIConnection = async () => {
  try {
    console.log('Testing API connection to:', API_BASE_URL);
    const response = await api.get('/');
    console.log('API connection successful:', response.data);
    return true;
  } catch (error) {
    console.error('API connection failed:', error);
    return false;
  }
};

export const polymerAPI = {
  generate: async (request: PolymerRequest): Promise<PolymerResponse> => {
    try {
      console.log('Generating polymer with request:', request);
      const response = await api.post('/api/generate', request);
      console.log('Polymer generation successful:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('Polymer generation failed:', error);
      // Provide a more user-friendly error message
      if (error.response?.status === 500) {
        throw new Error('Backend server error. Please try again.');
      } else if (error.code === 'ECONNABORTED') {
        throw new Error('Request timeout. The server is taking too long to respond.');
      } else {
        throw new Error('Failed to generate polymer. Please check your connection and try again.');
      }
    }
  },

  predict: async (request: PredictionRequest): Promise<{ score: number }> => {
    const response = await api.post('/api/predict', request);
    return response.data;
  },

  getHistory: async (): Promise<PolymerResponse[]> => {
    const response = await api.get('/api/history');
    return response.data;
  },
};

export const authAPI = {
  login: async (credentials: { username: string; password: string }) => {
    const response = await api.post('/api/auth/login', credentials);
    return response.data;
  },

  register: async (userData: { username: string; email: string; password: string }) => {
    const response = await api.post('/api/auth/register', userData);
    return response.data;
  },

  logout: async () => {
    const response = await api.post('/api/auth/logout');
    return response.data;
  },

  getProfile: async () => {
    const response = await api.get('/api/auth/profile');
    return response.data;
  },
};

// Cheminformatics API endpoints
export const cheminformaticsAPI = {
  // Naming service
  structureToIUPAC: async (structure: string, inputFormat: string = 'smiles') => {
    const response = await api.post('/api/cheminformatics/naming/structure-to-iupac', {
      structure,
      input_format: inputFormat,
      use_cache: true
    });
    return response.data;
  },

  batchStructureToIUPAC: async (structures: Array<{structure: string, input_format: string}>) => {
    const response = await api.post('/api/cheminformatics/naming/batch-structure-to-iupac', {
      structures
    });
    return response.data;
  },

  validateStructure: async (structure: string, inputFormat: string = 'smiles') => {
    const response = await api.post('/api/cheminformatics/naming/validate-structure', {
      structure,
      input_format: inputFormat
    });
    return response.data;
  },

  // Descriptor service
  calculateDescriptors: async (structure: string, inputFormat: string = 'smiles', descriptorTypes?: string[], include3D: boolean = false) => {
    const response = await api.post('/api/cheminformatics/descriptors/calculate', {
      structure,
      input_format: inputFormat,
      descriptor_types: descriptorTypes,
      include_3d: include3D
    });
    return response.data;
  },

  batchCalculateDescriptors: async (structures: Array<{structure: string, input_format: string}>, descriptorTypes?: string[], include3D: boolean = false, returnFormat: string = 'json') => {
    const response = await api.post('/api/cheminformatics/descriptors/batch-calculate', {
      structures,
      descriptor_types: descriptorTypes,
      include_3d: include3D,
      return_format: returnFormat
    });
    return response.data;
  },

  getAvailableDescriptors: async () => {
    const response = await api.get('/api/cheminformatics/descriptors/available');
    return response.data;
  },

  // Conformer service
  generateConformer: async (structure: string, inputFormat: string = 'smiles', numConformers: number = 1, optimize: boolean = true, forceField: string = 'UFF') => {
    const response = await api.post('/api/cheminformatics/conformers/generate', {
      structure,
      input_format: inputFormat,
      num_conformers: numConformers,
      optimize,
      force_field: forceField
    });
    return response.data;
  },

  batchGenerateConformers: async (structures: Array<{structure: string, input_format: string}>) => {
    const response = await api.post('/api/cheminformatics/conformers/batch-generate', {
      structures
    });
    return response.data;
  },

  // Format conversion service
  convertStructure: async (structure: string, inputFormat: string, outputFormat: string, includeMetadata: boolean = true, validate: boolean = true) => {
    const response = await api.post('/api/cheminformatics/convert/structure', {
      structure,
      input_format: inputFormat,
      output_format: outputFormat,
      include_metadata: includeMetadata,
      validate
    });
    return response.data;
  },

  batchConvertStructures: async (structures: Array<{structure: string, input_format: string}>, outputFormat: string, includeMetadata: boolean = true, returnAsFile: boolean = false) => {
    const response = await api.post('/api/cheminformatics/convert/batch', {
      structures,
      output_format: outputFormat,
      include_metadata: includeMetadata,
      return_as_file: returnAsFile
    });
    return response.data;
  },

  getSupportedFormats: async () => {
    const response = await api.get('/api/cheminformatics/convert/supported-formats');
    return response.data;
  },

  // Search service
  initializeSearchDatabase: async (molecules: Array<any>, rebuildIndex: boolean = false) => {
    const response = await api.post('/api/cheminformatics/search/initialize-database', {
      molecules,
      rebuild_index: rebuildIndex
    });
    return response.data;
  },

  substructureSearch: async (queryStructure: string, inputFormat: string = 'smiles', maxResults: number = 100, includeMetadata: boolean = true) => {
    const response = await api.post('/api/cheminformatics/search/substructure', {
      query_structure: queryStructure,
      input_format: inputFormat,
      max_results: maxResults,
      include_metadata: includeMetadata
    });
    return response.data;
  },

  similaritySearch: async (queryStructure: string, inputFormat: string = 'smiles', similarityThreshold: number = 0.7, maxResults: number = 100, includeMetadata: boolean = true, similarityMetric: string = 'tanimoto') => {
    const response = await api.post('/api/cheminformatics/search/similarity', {
      query_structure: queryStructure,
      input_format: inputFormat,
      similarity_threshold: similarityThreshold,
      max_results: maxResults,
      include_metadata: includeMetadata,
      similarity_metric: similarityMetric
    });
    return response.data;
  },

  combinedSearch: async (queryStructure: string, inputFormat: string = 'smiles', similarityThreshold: number = 0.7, maxResults: number = 100) => {
    const response = await api.post('/api/cheminformatics/search/combined', {
      query_structure: queryStructure,
      input_format: inputFormat,
      similarity_threshold: similarityThreshold,
      max_results: maxResults
    });
    return response.data;
  },

  // Analytics service
  analyzePolymer: async (smiles: string, includePredictions: boolean = true, includeDescriptors: boolean = true, includeSafety: boolean = true) => {
    const response = await api.post('/api/cheminformatics/analytics/analyze-polymer', {
      smiles,
      include_predictions: includePredictions,
      include_descriptors: includeDescriptors,
      include_safety: includeSafety
    });
    return response.data;
  },

  comparePolymers: async (polymers: Array<any>, criteria?: any, method: string = 'weighted_score', includeClustering: boolean = false, includePCA: boolean = false) => {
    const response = await api.post('/api/cheminformatics/comparison/compare', {
      polymers,
      criteria,
      method,
      include_clustering: includeClustering,
      include_pca: includePCA
    });
    return response.data;
  },

  // Export service
  exportPolymerData: async (polymers: Array<any>, formatType: string = 'csv', includeStructures: boolean = true, includeAnalysis: boolean = true, customFields?: string[]) => {
    const response = await api.post('/api/cheminformatics/export/data', {
      polymers,
      format_type: formatType,
      include_structures: includeStructures,
      include_analysis: includeAnalysis,
      custom_fields: customFields
    });
    return response.data;
  },

  generateReport: async (polymers: Array<any>, reportType: string = 'summary', title?: string, includeCharts: boolean = true) => {
    const response = await api.post('/api/cheminformatics/export/report', {
      polymers,
      report_type: reportType,
      title,
      include_charts: includeCharts
    });
    return response.data;
  },

  // Cache service
  getCacheStats: async () => {
    const response = await api.get('/api/cache/stats');
    return response.data;
  },

  clearCache: async (service?: string) => {
    const response = await api.post('/api/cache/clear', { service });
    return response.data;
  },

  // Health checks
  healthCheck: async () => {
    const response = await api.get('/api/cheminformatics/health');
    return response.data;
  },

  getCapabilities: async () => {
    const response = await api.get('/api/cheminformatics/capabilities');
    return response.data;
  }
};

export default api; 
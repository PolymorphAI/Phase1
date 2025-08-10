import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Search, 
  Upload, 
  Download, 
  Copy, 
  CheckCircle, 
  AlertCircle,
  RotateCcw,
  Settings,
  List,
  Percent
} from 'lucide-react';
import { cheminformaticsAPI } from '@/utils/api';

export const StructureSearchPage = () => {
  const [searchType, setSearchType] = useState<'substructure' | 'similarity'>('similarity');
  const [input, setInput] = useState('');
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [similarityThreshold, setSimilarityThreshold] = useState(0.7);
  const [maxResults, setMaxResults] = useState(20);
  const [similarityMetric, setSimilarityMetric] = useState('tanimoto');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) {
      setError('Please enter a SMILES string or upload a MOL file');
      return;
    }

    // Basic SMILES validation
    const trimmedInput = input.trim();
    if (trimmedInput.toLowerCase() === 'cho' || trimmedInput.toLowerCase() === 'cooh') {
      setError('Invalid SMILES. Try: CCO (ethanol), CC(=O)O (acetic acid), or c1ccccc1 (benzene)');
      return;
    }

    setLoading(true);
    setError('');
    setResults([]);

    try {
      console.log('Calling search API with input:', input, 'type:', searchType);
      let data;
      if (searchType === 'substructure') {
        data = await cheminformaticsAPI.substructureSearch(
          input, 
          'smiles', 
          maxResults,
          true
        );
      } else {
        data = await cheminformaticsAPI.similaritySearch(
          input, 
          'smiles', 
          similarityThreshold,
          maxResults,
          true,
          similarityMetric
        );
      }
      console.log('Search API response:', data);
      setResults(data.results || []);
    } catch (err) {
      console.error('Search API error:', err);
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (event) => {
        setInput(event.target?.result as string);
      };
      reader.readAsText(file);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
  };

  const resetForm = () => {
    setInput('');
    setResults([]);
    setError('');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-950 via-teal-900 to-slate-900">
      <div className="max-w-6xl mx-auto px-6 py-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <div className="flex items-center justify-center mb-4">
            <div className="w-16 h-16 bg-gradient-to-r from-teal-500 to-sky-500 rounded-lg flex items-center justify-center mr-4">
              <Search className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-white">Structure Search & Similarity</h1>
          </div>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto">
            Find similar compounds or search for substructures using advanced algorithms.
            Perfect for lead optimization and scaffold hopping.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Section */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6"
          >
            <h2 className="text-2xl font-semibold text-white mb-6">Search Query</h2>
            
            {/* Search Type Toggle */}
            <div className="flex space-x-2 mb-6">
              <button
                onClick={() => setSearchType('similarity')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  searchType === 'similarity'
                    ? 'bg-teal-600 text-white'
                    : 'bg-white/10 text-gray-300 hover:bg-white/20'
                }`}
              >
                Similarity
              </button>
              <button
                onClick={() => setSearchType('substructure')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  searchType === 'substructure'
                    ? 'bg-teal-600 text-white'
                    : 'bg-white/10 text-gray-300 hover:bg-white/20'
                }`}
              >
                Substructure
              </button>
            </div>

            {/* Search Form */}
            <form onSubmit={handleSubmit}>
              <div className="mb-6">
                <label className="block text-gray-300 mb-2">Enter SMILES or MOL</label>
                <div className="relative">
                  <textarea
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Enter SMILES string (e.g., CCO for ethanol, CC(=O)O for acetic acid, c1ccccc1 for benzene)"
                    className="w-full h-32 bg-white/10 border border-white/20 rounded-lg p-3 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-teal-500"
                  />
                </div>
              </div>

              {/* File Upload */}
              <div className="mb-6">
                <label className="block text-gray-300 mb-2">Or upload a file</label>
                <div className="flex items-center space-x-2">
                  <label className="flex-1 cursor-pointer bg-white/10 hover:bg-white/20 border border-white/20 rounded-lg p-3 text-center transition-all">
                    <Upload className="w-5 h-5 text-teal-500 inline-block mr-2" />
                    <span className="text-gray-300">Choose file</span>
                    <input
                      type="file"
                      accept=".mol,.sdf,.txt"
                      onChange={handleFileUpload}
                      className="hidden"
                    />
                  </label>
                  <button
                    type="button"
                    onClick={resetForm}
                    className="p-3 bg-white/10 hover:bg-white/20 border border-white/20 rounded-lg text-gray-300 transition-all"
                  >
                    <RotateCcw className="w-5 h-5" />
                  </button>
                </div>
              </div>

              {/* Search Parameters */}
              {searchType === 'similarity' && (
                <div className="mb-6 space-y-4">
                  <div>
                    <label className="block text-gray-300 mb-2">Similarity Threshold ({similarityThreshold})</label>
                    <input
                      type="range"
                      min="0.1"
                      max="1"
                      step="0.05"
                      value={similarityThreshold}
                      onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
                      className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer"
                    />
                  </div>
                  <div>
                    <label className="block text-gray-300 mb-2">Similarity Metric</label>
                    <select
                      value={similarityMetric}
                      onChange={(e) => setSimilarityMetric(e.target.value)}
                      className="w-full bg-white/10 border border-white/20 rounded-lg p-3 text-white focus:outline-none focus:ring-2 focus:ring-teal-500"
                    >
                      <option value="tanimoto">Tanimoto</option>
                      <option value="dice">Dice</option>
                      <option value="cosine">Cosine</option>
                    </select>
                  </div>
                </div>
              )}

              <div className="mb-6">
                <label className="block text-gray-300 mb-2">Max Results</label>
                <input
                  type="number"
                  min="1"
                  max="100"
                  value={maxResults}
                  onChange={(e) => setMaxResults(parseInt(e.target.value))}
                  className="w-full bg-white/10 border border-white/20 rounded-lg p-3 text-white focus:outline-none focus:ring-2 focus:ring-teal-500"
                />
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 px-6 bg-gradient-to-r from-teal-500 to-sky-500 text-white font-medium rounded-lg shadow-lg hover:from-teal-600 hover:to-sky-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <span className="flex items-center justify-center">
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Searching...
                  </span>
                ) : (
                  <span className="flex items-center justify-center">
                    <Search className="w-5 h-5 mr-2" />
                    {searchType === 'similarity' ? 'Find Similar Structures' : 'Search Substructures'}
                  </span>
                )}
              </button>
            </form>

            {/* Error Message */}
            {error && (
              <div className="mt-4 p-3 bg-red-500/20 border border-red-500/50 rounded-lg flex items-start">
                <AlertCircle className="w-5 h-5 text-red-500 mr-2 flex-shrink-0 mt-0.5" />
                <span className="text-red-200">{error}</span>
              </div>
            )}
          </motion.div>

          {/* Results Section */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6"
          >
            <h2 className="text-2xl font-semibold text-white mb-6">Search Results</h2>
            
            {results.length > 0 ? (
              <div className="space-y-4">
                <div className="text-gray-300 mb-2">
                  Found {results.length} {searchType === 'similarity' ? 'similar structures' : 'matching substructures'}
                </div>
                
                <div className="max-h-[600px] overflow-y-auto pr-2 space-y-4">
                  {results.map((result, index) => (
                    <div 
                      key={index}
                      className="bg-white/10 border border-white/20 rounded-lg p-4"
                    >
                      <div className="flex justify-between items-start mb-2">
                        <div className="font-medium text-white">
                          {result.name || `Result ${index + 1}`}
                        </div>
                        {searchType === 'similarity' && result.similarity && (
                          <div className="bg-teal-500/20 text-teal-300 px-2 py-1 rounded text-sm flex items-center">
                            <Percent className="w-3 h-3 mr-1" />
                            {(result.similarity * 100).toFixed(1)}%
                          </div>
                        )}
                      </div>
                      
                      <div className="mb-3 text-sm text-gray-400 font-mono break-all">
                        {result.smiles || result.structure}
                      </div>
                      
                      <div className="flex flex-wrap gap-2">
                        <button
                          onClick={() => copyToClipboard(result.smiles || result.structure)}
                          className="text-xs bg-white/10 hover:bg-white/20 text-gray-300 px-2 py-1 rounded flex items-center"
                        >
                          <Copy className="w-3 h-3 mr-1" />
                          Copy SMILES
                        </button>
                        
                        {result.mol && (
                          <button
                            onClick={() => copyToClipboard(result.mol)}
                            className="text-xs bg-white/10 hover:bg-white/20 text-gray-300 px-2 py-1 rounded flex items-center"
                          >
                            <Copy className="w-3 h-3 mr-1" />
                            Copy MOL
                          </button>
                        )}
                        
                        {result.properties && (
                          <div className="w-full mt-2">
                            <details className="text-sm">
                              <summary className="cursor-pointer text-teal-400 hover:text-teal-300">
                                <span className="flex items-center">
                                  <List className="w-3 h-3 mr-1" />
                                  Properties
                                </span>
                              </summary>
                              <div className="mt-2 pl-2 border-l border-white/20 text-gray-400 space-y-1">
                                {Object.entries(result.properties).map(([key, value]) => (
                                  <div key={key} className="flex justify-between">
                                    <span>{key}:</span>
                                    <span>{String(value)}</span>
                                  </div>
                                ))}
                              </div>
                            </details>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center text-center py-10">
                <Search className="w-16 h-16 text-gray-600 mb-4" />
                <p className="text-gray-400 mb-2">
                  {loading ? 'Searching...' : 'No results to display'}
                </p>
                <p className="text-gray-500 text-sm max-w-md">
                  {!loading && 'Enter a chemical structure and click search to find similar compounds or substructures'}
                </p>
              </div>
            )}
          </motion.div>
        </div>
      </div>
    </div>
  );
};
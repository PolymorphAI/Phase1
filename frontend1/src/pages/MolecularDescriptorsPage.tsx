import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Atom, 
  Upload, 
  Copy, 
  CheckCircle, 
  AlertCircle,
  RotateCcw,
  BarChart3,
  Calculator,
  FileSpreadsheet
} from 'lucide-react';
import { cheminformaticsAPI } from '@/utils/api';

export const MolecularDescriptorsPage = () => {
  const [input, setInput] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [selectedDescriptors, setSelectedDescriptors] = useState<string[]>([]);

  const descriptorCategories = [
    {
      name: 'Topological',
      descriptors: ['Wiener Index', 'Randic Index', 'Balaban Index', 'Zagreb Index']
    },
    {
      name: 'Constitutional',
      descriptors: ['Molecular Weight', 'Atom Count', 'Bond Count', 'Ring Count']
    },
    {
      name: 'Geometrical',
      descriptors: ['Surface Area', 'Volume', 'Radius of Gyration', 'Asphericity']
    },
    {
      name: 'Electronic',
      descriptors: ['Dipole Moment', 'Polarizability', 'Electronegativity', 'Ionization Potential']
    }
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) {
      setError('Please enter a SMILES string');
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
    setResult(null);

    try {
      console.log('Calling descriptors API with input:', input);
      const data = await cheminformaticsAPI.calculateDescriptors(
        input, 
        'smiles', 
        selectedDescriptors.length > 0 ? selectedDescriptors : undefined,
        false
      );
      console.log('Descriptors API response:', data);
      setResult(data);
    } catch (err) {
      console.error('Descriptors API error:', err);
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
    setResult(null);
    setError('');
    setSelectedDescriptors([]);
  };

  const toggleDescriptor = (descriptor: string) => {
    setSelectedDescriptors(prev => 
      prev.includes(descriptor) 
        ? prev.filter(d => d !== descriptor)
        : [...prev, descriptor]
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-emerald-950 via-teal-900 to-slate-900">
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <div className="flex items-center justify-center mb-4">
            <div className="w-16 h-16 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-lg flex items-center justify-center mr-4">
              <Atom className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-white">Molecular Descriptors</h1>
          </div>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto">
            Calculate 1800+ molecular properties and descriptors for drug discovery and materials science.
            QSAR ready with export capabilities.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Input Section */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="lg:col-span-1 bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6"
          >
            <h2 className="text-2xl font-semibold text-white mb-6">Input Structure</h2>
            
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label className="block text-white font-medium mb-2">
                  SMILES String
                </label>
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                                      placeholder="Enter SMILES string (e.g., CCO for ethanol, CC(=O)O for acetic acid, c1ccccc1 for benzene)"
                  className="w-full h-32 px-4 py-3 bg-white/10 border border-white/20 rounded-lg text-white placeholder-gray-400 focus:border-emerald-500 focus:outline-none resize-none"
                />
              </div>

              <div>
                <label className="block text-white font-medium mb-2">
                  Or Upload File
                </label>
                <div className="border-2 border-dashed border-white/20 rounded-lg p-6 text-center">
                  <Upload className="w-8 h-8 text-gray-400 mx-auto mb-2" />
                  <input
                    type="file"
                    accept=".smi,.txt,.csv"
                    onChange={handleFileUpload}
                    className="hidden"
                    id="smiles-file"
                  />
                  <label htmlFor="smiles-file" className="cursor-pointer">
                    <span className="text-emerald-400 hover:text-emerald-300">Click to upload</span>
                    <span className="text-gray-400"> or drag and drop</span>
                  </label>
                  <p className="text-sm text-gray-400 mt-2">SMILES files only</p>
                </div>
              </div>

              {/* Descriptor Selection */}
              <div>
                <label className="block text-white font-medium mb-3">
                  Descriptor Categories (Optional)
                </label>
                <div className="space-y-3 max-h-48 overflow-y-auto">
                  {descriptorCategories.map((category) => (
                    <div key={category.name} className="space-y-2">
                      <h4 className="text-sm font-medium text-emerald-300">{category.name}</h4>
                      <div className="grid grid-cols-2 gap-2">
                        {category.descriptors.map((descriptor) => (
                          <label key={descriptor} className="flex items-center space-x-2 cursor-pointer">
                            <input
                              type="checkbox"
                              checked={selectedDescriptors.includes(descriptor)}
                              onChange={() => toggleDescriptor(descriptor)}
                              className="w-4 h-4 text-emerald-500 bg-white/10 border-white/20 rounded focus:ring-emerald-500"
                            />
                            <span className="text-sm text-gray-300">{descriptor}</span>
                          </label>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="flex space-x-4">
                <button
                  type="submit"
                  disabled={loading || !input.trim()}
                  className="flex-1 bg-gradient-to-r from-emerald-600 to-teal-600 text-white px-6 py-3 rounded-lg font-semibold hover:from-emerald-700 hover:to-teal-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                >
                  {loading ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Calculating...</span>
                    </>
                  ) : (
                    <>
                      <Calculator className="w-4 h-4" />
                      <span>Calculate Descriptors</span>
                    </>
                  )}
                </button>
                <button
                  type="button"
                  onClick={resetForm}
                  className="px-6 py-3 border border-white/20 text-white rounded-lg hover:bg-white/10 transition-all flex items-center space-x-2"
                >
                  <RotateCcw className="w-4 h-4" />
                  <span>Reset</span>
                </button>
              </div>
            </form>

            {error && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="mt-4 p-4 bg-red-500/20 border border-red-500/30 rounded-lg flex items-center space-x-2"
              >
                <AlertCircle className="w-5 h-5 text-red-400" />
                <span className="text-red-300">{error}</span>
              </motion.div>
            )}
          </motion.div>

          {/* Results Section */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="lg:col-span-2 bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6"
          >
            <h2 className="text-2xl font-semibold text-white mb-6">Results</h2>
            
            {result ? (
              <div className="space-y-6">
                {/* Summary Stats */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-white">{result.total_descriptors}</div>
                    <div className="text-sm text-gray-400">Total Descriptors</div>
                  </div>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-white">{result.molecular_weight?.toFixed(2)}</div>
                    <div className="text-sm text-gray-400">Mol. Weight</div>
                  </div>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-white">{result.atom_count}</div>
                    <div className="text-sm text-gray-400">Atoms</div>
                  </div>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-white">{result.bond_count}</div>
                    <div className="text-sm text-gray-400">Bonds</div>
                  </div>
                </div>

                {/* Descriptors Table */}
                <div>
                  <h3 className="text-lg font-semibold text-white mb-4">Descriptor Values</h3>
                  <div className="bg-white/10 border border-white/20 rounded-lg overflow-hidden">
                    <div className="max-h-96 overflow-y-auto">
                      <table className="w-full">
                        <thead className="bg-white/10">
                          <tr>
                            <th className="px-4 py-3 text-left text-white font-medium">Descriptor</th>
                            <th className="px-4 py-3 text-left text-white font-medium">Value</th>
                            <th className="px-4 py-3 text-left text-white font-medium">Category</th>
                          </tr>
                        </thead>
                        <tbody>
                          {Object.entries(result.descriptors || {}).map(([key, value]) => (
                            <tr key={key} className="border-t border-white/10">
                              <td className="px-4 py-3 text-white font-mono text-sm">{key}</td>
                              <td className="px-4 py-3 text-white">{typeof value === 'number' ? value.toFixed(4) : String(value)}</td>
                              <td className="px-4 py-3 text-gray-400 text-sm">{getDescriptorCategory(key)}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>

                {/* Export Options */}
                <div className="pt-4 border-t border-white/10">
                  <h3 className="text-lg font-semibold text-white mb-3">Export Results</h3>
                  <div className="flex flex-wrap gap-3">
                    <button className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-all flex items-center space-x-2">
                      <FileSpreadsheet className="w-4 h-4" />
                      <span>Download CSV</span>
                    </button>
                    <button className="px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700 transition-all flex items-center space-x-2">
                      <BarChart3 className="w-4 h-4" />
                      <span>Generate Report</span>
                    </button>
                    <button 
                      onClick={() => copyToClipboard(JSON.stringify(result, null, 2))}
                      className="px-4 py-2 bg-lime-600 text-white rounded-lg hover:bg-lime-700 transition-all flex items-center space-x-2"
                    >
                      <Copy className="w-4 h-4" />
                      <span>Copy JSON</span>
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-12">
                <Atom className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-400">
                  Enter a SMILES string to calculate molecular descriptors
                </p>
              </div>
            )}
          </motion.div>
        </div>

        {/* Features Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mt-16"
        >
          <h2 className="text-2xl font-semibold text-white mb-8 text-center">Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">1800+ Descriptors</h3>
              <p className="text-gray-400">Comprehensive molecular property calculations</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">QSAR Ready</h3>
              <p className="text-gray-400">Perfect for quantitative structure-activity relationships</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Batch Analysis</h3>
              <p className="text-gray-400">Process multiple molecules simultaneously</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Export to CSV</h3>
              <p className="text-gray-400">Download results for further analysis</p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

// Helper function to categorize descriptors
const getDescriptorCategory = (descriptor: string): string => {
  const categories: { [key: string]: string } = {
    'Wiener': 'Topological',
    'Randic': 'Topological',
    'Balaban': 'Topological',
    'Zagreb': 'Topological',
    'MolecularWeight': 'Constitutional',
    'AtomCount': 'Constitutional',
    'BondCount': 'Constitutional',
    'RingCount': 'Constitutional',
    'SurfaceArea': 'Geometrical',
    'Volume': 'Geometrical',
    'Dipole': 'Electronic',
    'Polarizability': 'Electronic'
  };
  
  for (const [key, category] of Object.entries(categories)) {
    if (descriptor.includes(key)) {
      return category;
    }
  }
  return 'Other';
};

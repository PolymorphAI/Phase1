import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Box, 
  Upload, 
  Download, 
  Copy, 
  CheckCircle, 
  AlertCircle,
  RotateCcw,
  Settings,
  Layers
} from 'lucide-react';
import { cheminformaticsAPI } from '@/utils/api';

export const StructureViewerPage = () => {
  const [inputType, setInputType] = useState<'smiles' | 'mol'>('smiles');
  const [input, setInput] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [numConformers, setNumConformers] = useState(1);
  const [optimize, setOptimize] = useState(true);
  const [forceField, setForceField] = useState('UFF');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) {
      setError('Please enter a SMILES string or upload a MOL file');
      return;
    }

    // Basic SMILES validation
    if (inputType === 'smiles') {
      const trimmedInput = input.trim();
      // Check for common invalid patterns
      if (trimmedInput.toLowerCase() === 'cho' || trimmedInput.toLowerCase() === 'cooh') {
        setError('Invalid SMILES. Try: CCO (ethanol), CC(=O)O (acetic acid), or c1ccccc1 (benzene)');
        return;
      }
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      console.log('Calling conformer API with input:', input, 'type:', inputType);
      const data = await cheminformaticsAPI.generateConformer(
        input, 
        inputType, 
        numConformers, 
        optimize, 
        forceField
      );
      console.log('Conformer API response:', data);
      setResult(data);
    } catch (err) {
      console.error('Conformer API error:', err);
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
            <div className="w-16 h-16 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-lg flex items-center justify-center mr-4">
              <Box className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-white">3D Structure Viewer</h1>
          </div>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto">
            Generate and visualize 3D molecular conformers. 
            Explore molecular geometry and export structures for further analysis.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Section */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6"
          >
            <h2 className="text-2xl font-semibold text-white mb-6">Input Structure</h2>
            
            {/* Input Type Toggle */}
            <div className="flex space-x-2 mb-6">
              <button
                onClick={() => setInputType('smiles')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  inputType === 'smiles'
                    ? 'bg-emerald-600 text-white'
                    : 'bg-white/10 text-gray-300 hover:bg-white/20'
                }`}
              >
                SMILES
              </button>
              <button
                onClick={() => setInputType('mol')}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  inputType === 'mol'
                    ? 'bg-emerald-600 text-white'
                    : 'bg-white/10 text-gray-300 hover:bg-white/20'
                }`}
              >
                MOL File
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
              {inputType === 'smiles' ? (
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
              ) : (
                <div>
                  <label className="block text-white font-medium mb-2">
                    MOL File Upload
                  </label>
                  <div className="border-2 border-dashed border-white/20 rounded-lg p-6 text-center">
                    <Upload className="w-8 h-8 text-gray-400 mx-auto mb-2" />
                    <input
                      type="file"
                      accept=".mol"
                      onChange={handleFileUpload}
                      className="hidden"
                      id="mol-file"
                    />
                    <label htmlFor="mol-file" className="cursor-pointer">
                      <span className="text-emerald-400 hover:text-emerald-300">Click to upload</span>
                      <span className="text-gray-400"> or drag and drop</span>
                    </label>
                    <p className="text-sm text-gray-400 mt-2">MOL files only</p>
                  </div>
                  {input && (
                    <div className="mt-4 p-3 bg-white/5 rounded-lg">
                      <p className="text-sm text-gray-300">File loaded successfully</p>
                    </div>
                  )}
                </div>
              )}

              {/* Conformer Options */}
              <div className="space-y-4 border-t border-white/10 pt-4">
                <h3 className="text-lg font-medium text-white">Conformer Options</h3>
                
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-white text-sm font-medium mb-2">
                      Number of Conformers
                    </label>
                    <select
                      value={numConformers}
                      onChange={(e) => setNumConformers(Number(e.target.value))}
                      className="w-full px-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white focus:border-emerald-500 focus:outline-none"
                    >
                      {[1, 3, 5, 10].map(num => (
                        <option key={num} value={num}>{num}</option>
                      ))}
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-white text-sm font-medium mb-2">
                      Force Field
                    </label>
                    <select
                      value={forceField}
                      onChange={(e) => setForceField(e.target.value)}
                      className="w-full px-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white focus:border-emerald-500 focus:outline-none"
                    >
                      <option value="UFF">UFF</option>
                      <option value="MMFF94">MMFF94</option>
                      <option value="MMFF94s">MMFF94s</option>
                    </select>
                  </div>
                </div>
                
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="optimize"
                    checked={optimize}
                    onChange={(e) => setOptimize(e.target.checked)}
                    className="w-4 h-4 text-emerald-500 bg-white/10 border-white/20 rounded focus:ring-emerald-500"
                  />
                  <label htmlFor="optimize" className="ml-2 text-white">
                    Optimize geometry
                  </label>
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
                      <span>Processing...</span>
                    </>
                  ) : (
                    <>
                      <Box className="w-4 h-4" />
                      <span>Generate 3D Structure</span>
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
            className="bg-white/5 backdrop-blur-sm border border-white/10 rounded-xl p-6"
          >
            <h2 className="text-2xl font-semibold text-white mb-6">3D Visualization</h2>
            
            {result ? (
              <div className="space-y-6">
                {/* 3D Viewer */}
                <div className="bg-white/10 border border-white/20 rounded-lg p-4 h-80 flex items-center justify-center">
                  {/* This would be replaced with an actual 3D viewer component */}
                  <div className="text-center">
                    <Box className="w-16 h-16 text-emerald-400 mx-auto mb-4" />
                    <p className="text-white">
                      3D Viewer would be implemented here using a library like 3DMol.js or NGLViewer
                    </p>
                  </div>
                </div>

                {/* Conformer Controls */}
                <div>
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-semibold text-white">Conformer Controls</h3>
                    <div className="flex space-x-2">
                      <button className="p-2 bg-white/10 rounded-lg text-white hover:bg-white/20 transition-all">
                        <Settings className="w-4 h-4" />
                      </button>
                      <button className="p-2 bg-white/10 rounded-lg text-white hover:bg-white/20 transition-all">
                        <Layers className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                  
                  {/* Conformer Selector */}
                  {result.conformers && result.conformers.length > 1 && (
                    <div className="flex space-x-2 mb-4 overflow-x-auto pb-2">
                      {result.conformers.map((conf: any, idx: number) => (
                        <button 
                          key={idx}
                          className="px-3 py-1 bg-white/10 hover:bg-white/20 text-white rounded-lg text-sm flex-shrink-0"
                        >
                          Conformer {idx + 1}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                {/* Structure Info */}
                <div>
                  <h3 className="text-lg font-semibold text-white mb-3">Structure Information</h3>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="bg-white/10 border border-white/20 rounded-lg p-4">
                      <p className="text-sm text-gray-400 mb-1">Canonical SMILES</p>
                      <div className="flex items-center justify-between">
                        <span className="text-white font-mono text-sm truncate">{result.canonical_smiles}</span>
                        <button
                          onClick={() => copyToClipboard(result.canonical_smiles)}
                          className="text-emerald-400 hover:text-emerald-300 transition-colors"
                        >
                          <Copy className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                    <div className="bg-white/10 border border-white/20 rounded-lg p-4">
                      <p className="text-sm text-gray-400 mb-1">Energy (kcal/mol)</p>
                      <span className="text-white">
                        {result.properties?.energy ? result.properties.energy.toFixed(2) : 'N/A'}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Export Options */}
                <div className="pt-4 border-t border-white/10">
                  <h3 className="text-lg font-semibold text-white mb-3">Export Options</h3>
                  <div className="flex space-x-3">
                    <button className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-all flex items-center space-x-2">
                      <Download className="w-4 h-4" />
                      <span>Download SDF</span>
                    </button>
                    <button className="px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700 transition-all flex items-center space-x-2">
                      <Download className="w-4 h-4" />
                      <span>Download PDB</span>
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-12">
                <Box className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-400">
                  Enter a SMILES string or upload a MOL file to generate a 3D structure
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
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Multiple Conformers</h3>
              <p className="text-gray-400">Generate and compare multiple molecular conformations</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Force Field Optimization</h3>
              <p className="text-gray-400">Optimize geometry using UFF, MMFF94, or MMFF94s force fields</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Export Options</h3>
              <p className="text-gray-400">Download structures in SDF, PDB, and other formats</p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default StructureViewerPage;
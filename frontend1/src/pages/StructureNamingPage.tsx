import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  FileText, 
  Upload, 
  Download, 
  Copy, 
  CheckCircle, 
  AlertCircle,
  RotateCcw
} from 'lucide-react';
import { cheminformaticsAPI } from '@/utils/api';

export const StructureNamingPage = () => {
  const [inputType, setInputType] = useState<'smiles' | 'mol'>('smiles');
  const [input, setInput] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Debug useEffect to monitor result state changes
  useEffect(() => {
    console.log('Result state changed:', result);
  }, [result]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) {
      setError('Please enter a SMILES string or upload a MOL file');
      return;
    }

    // Enhanced SMILES validation with better error messages
    if (inputType === 'smiles') {
      const trimmedInput = input.trim();
      
      // Check for common molecular formula mistakes
      const commonMistakes: { [key: string]: string } = {
        'cooh': 'COOH is a molecular formula, not SMILES. Try: C(=O)O (formic acid) or CC(=O)O (acetic acid)',
        'cho': 'CHO is a molecular formula, not SMILES. Try: C=O (formaldehyde) or CC=O (acetaldehyde)',
        'ch3': 'CH3 is a molecular formula, not SMILES. Try: C (methane) or CC (ethane)',
        'ch4': 'CH4 is a molecular formula, not SMILES. Try: C (methane)',
        'c2h5oh': 'C2H5OH is a molecular formula, not SMILES. Try: CCO (ethanol)',
        'c6h6': 'C6H6 is a molecular formula, not SMILES. Try: c1ccccc1 (benzene)',
        'h2o': 'H2O is a molecular formula, not SMILES. Try: O (water)',
        'nh3': 'NH3 is a molecular formula, not SMILES. Try: N (ammonia)',
        'co2': 'CO2 is a molecular formula, not SMILES. Try: O=C=O (carbon dioxide)',
        'h2so4': 'H2SO4 is a molecular formula, not SMILES. Try: OS(=O)(=O)O (sulfuric acid)'
      };
      
      const lowerInput = trimmedInput.toLowerCase();
      for (const [formula, message] of Object.entries(commonMistakes)) {
        if (lowerInput === formula) {
          setError(message);
          return;
        }
      }
      
      // Check for basic SMILES syntax
      if (trimmedInput.length > 0 && !/^[A-Za-z0-9()[\]{}@+\-=\#%:;.,~]+$/.test(trimmedInput)) {
        setError('Invalid SMILES characters detected. SMILES should only contain letters, numbers, and special symbols like ()[]{}@+-=#%:;.,~');
        return;
      }
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      console.log('Calling API with input:', input, 'type:', inputType);
      const data = await cheminformaticsAPI.structureToIUPAC(input, inputType);
      console.log('API response:', data);
      console.log('Setting result to:', data);
      setResult(data);
      console.log('Result set successfully');
    } catch (err) {
      console.error('API error:', err);
      console.error('Error details:', err);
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

  // Helper function to convert common molecular formulas to SMILES
  const convertFormulaToSmiles = (formula: string): string => {
    const conversions: { [key: string]: string } = {
      'cooh': 'C(=O)O',
      'cho': 'C=O',
      'ch3': 'C',
      'ch4': 'C',
      'c2h5oh': 'CCO',
      'c6h6': 'c1ccccc1',
      'h2o': 'O',
      'nh3': 'N',
      'co2': 'O=C=O',
      'h2so4': 'OS(=O)(=O)O'
    };
    return conversions[formula.toLowerCase()] || formula;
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
              <FileText className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-white">Structure → IUPAC Naming</h1>
          </div>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto mb-6">
            Convert chemical structures to systematic IUPAC names instantly. 
            Perfect for polymer validation and documentation.
          </p>
          
          {/* Help Section */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-emerald-900/30 border border-emerald-500/30 rounded-lg p-4 max-w-4xl mx-auto"
          >
            <div className="flex items-start space-x-3">
              <div className="w-6 h-6 bg-emerald-500 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5">
                <span className="text-white text-sm font-bold">i</span>
              </div>
              <div className="text-sm text-gray-300">
                <p className="font-medium text-emerald-300 mb-1">SMILES vs Molecular Formulas</p>
                <p className="mb-2">
                  <strong>Molecular Formula:</strong> Shows the number of atoms (e.g., COOH, C2H5OH, C6H6)
                </p>
                <p>
                  <strong>SMILES:</strong> Shows the structure and connectivity (e.g., C(=O)O, CCO, c1ccccc1)
                </p>
                <p className="text-emerald-300 mt-2">
                  💡 <strong>Tip:</strong> Use SMILES notation for accurate structure representation and naming.
                </p>
              </div>
            </div>
          </motion.div>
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
                  <div className="text-sm text-gray-400 mt-2 space-y-1">
                    <p><strong>Examples:</strong></p>
                    <p>• CCO (ethanol) • CC(=O)O (acetic acid) • c1ccccc1 (benzene)</p>
                    <p>• CC(=O)C (acetone) • C=O (formaldehyde) • C#N (hydrogen cyanide)</p>
                    <p><strong>Note:</strong> Don't use molecular formulas like COOH or CHO. Use SMILES notation instead.</p>
                    
                    {/* Quick conversion helper */}
                    {error && error.includes('molecular formula') && (
                      <div className="mt-3 p-3 bg-amber-900/30 border border-amber-500/30 rounded-lg">
                        <p className="text-amber-300 font-medium mb-2">Quick Fix:</p>
                        <button
                          onClick={() => {
                            const converted = convertFormulaToSmiles(input.trim());
                            if (converted !== input.trim()) {
                              setInput(converted);
                              setError('');
                            }
                          }}
                          className="bg-amber-600 hover:bg-amber-700 text-white px-3 py-1 rounded text-xs font-medium transition-colors"
                        >
                          Convert "{input.trim()}" to SMILES
                        </button>
                      </div>
                    )}
                  </div>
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
                      <FileText className="w-4 h-4" />
                      <span>Generate IUPAC Name</span>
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
                <button
                  type="button"
                  onClick={() => {
                    console.log('Setting test result...');
                    setResult({
                      iupac_name: 'Test Formic Acid',
                      canonical_smiles: 'O=CO',
                      inchikey: 'TEST-KEY',
                      molecular_weight: 46.01
                    });
                  }}
                  className="px-6 py-3 border border-yellow-500/50 text-yellow-300 rounded-lg hover:bg-yellow-500/20 transition-all flex items-center space-x-2"
                >
                  <span>Test Result</span>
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
            <h2 className="text-2xl font-semibold text-white mb-6">Results</h2>
            
            {/* State debug */}
            <div className="bg-blue-900/30 border border-blue-500/30 rounded-lg p-3 mb-4">
              <p className="text-blue-300 text-sm">State Debug:</p>
              <p className="text-blue-300 text-xs">Loading: {loading.toString()}</p>
              <p className="text-blue-300 text-xs">Error: {error || 'none'}</p>
              <p className="text-blue-300 text-xs">Result: {result ? 'exists' : 'null'}</p>
            </div>
            
            {result ? (
              <div className="space-y-6">
                {/* Debug info */}
                <div className="bg-yellow-900/30 border border-yellow-500/30 rounded-lg p-3 mb-4">
                  <p className="text-yellow-300 text-sm">Debug: Result received</p>
                  <p className="text-yellow-300 text-xs">Result keys: {Object.keys(result).join(', ')}</p>
                  <p className="text-yellow-300 text-xs">IUPAC name: {result.iupac_name}</p>
                  <p className="text-yellow-300 text-xs">Success: {result.success}</p>
                  <p className="text-yellow-300 text-xs">Result type: {typeof result}</p>
                  <p className="text-yellow-300 text-xs">Result truthy: {result ? 'true' : 'false'}</p>
                </div>
                
                {/* IUPAC Name */}
                <div>
                  <label className="block text-white font-medium mb-2">IUPAC Name</label>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <span className="text-white font-mono">{result.iupac_name || 'No name found'}</span>
                      <button
                        onClick={() => copyToClipboard(result.iupac_name)}
                        className="text-emerald-400 hover:text-emerald-300 transition-colors"
                      >
                        <Copy className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>

                {/* Canonical SMILES */}
                <div>
                  <label className="block text-white font-medium mb-2">Canonical SMILES</label>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <span className="text-white font-mono text-sm">{result.canonical_smiles}</span>
                      <button
                        onClick={() => copyToClipboard(result.canonical_smiles)}
                        className="text-emerald-400 hover:text-emerald-300 transition-colors"
                      >
                        <Copy className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>

                {/* InChI Key */}
                <div>
                  <label className="block text-white font-medium mb-2">InChI Key</label>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <span className="text-white font-mono text-sm">{result.inchikey}</span>
                      <button
                        onClick={() => copyToClipboard(result.inchikey)}
                        className="text-emerald-400 hover:text-emerald-300 transition-colors"
                      >
                        <Copy className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                </div>

                {/* Molecular Weight */}
                <div>
                  <label className="block text-white font-medium mb-2">Molecular Weight</label>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4">
                    <span className="text-white">{result.molecular_weight?.toFixed(2)} g/mol</span>
                  </div>
                </div>

                {/* Export Options */}
                <div className="pt-4 border-t border-white/10">
                  <h3 className="text-lg font-semibold text-white mb-3">Export Results</h3>
                  <div className="flex space-x-3">
                    <button className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-all flex items-center space-x-2">
                      <Download className="w-4 h-4" />
                      <span>Download SDF</span>
                    </button>
                    <button className="px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700 transition-all flex items-center space-x-2">
                      <Download className="w-4 h-4" />
                      <span>Download MOL</span>
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-12">
                <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-400">
                  Enter a SMILES string or upload a MOL file to generate the IUPAC name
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
              <h3 className="text-lg font-semibold text-white mb-2">SMILES to IUPAC</h3>
              <p className="text-gray-400">Convert any valid SMILES string to systematic IUPAC nomenclature</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">MOL File Support</h3>
              <p className="text-gray-400">Upload MOL files directly for batch processing and validation</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Validation Tools</h3>
              <p className="text-gray-400">Built-in validation ensures accurate structure interpretation</p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

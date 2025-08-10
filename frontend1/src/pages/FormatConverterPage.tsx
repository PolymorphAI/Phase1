import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Code, 
  Upload, 
  Download, 
  Copy, 
  CheckCircle, 
  AlertCircle,
  RotateCcw,
  FileText,
  ArrowRight
} from 'lucide-react';
import { cheminformaticsAPI } from '@/utils/api';

export const FormatConverterPage = () => {
  const [inputType, setInputType] = useState<string>('smiles');
  const [outputType, setOutputType] = useState<string>('mol');
  const [input, setInput] = useState('');
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [includeMetadata, setIncludeMetadata] = useState(true);
  const [formats, setFormats] = useState<any>(null);

  // Fetch supported formats on component mount
  useState(() => {
    const fetchFormats = async () => {
      try {
        const data = await cheminformaticsAPI.getSupportedFormats();
        setFormats(data);
      } catch (err) {
        console.error('Failed to fetch supported formats:', err);
      }
    };
    fetchFormats();
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) {
      setError('Please enter a chemical structure');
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
      console.log('Calling format conversion API with input:', input, 'from:', inputType, 'to:', outputType);
      const data = await cheminformaticsAPI.convertStructure(
        input, 
        inputType, 
        outputType, 
        includeMetadata,
        true // validate
      );
      console.log('Format conversion API response:', data);
      setResult(data);
    } catch (err) {
      console.error('Format conversion API error:', err);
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

  // Format options
  const inputFormatOptions = [
    { value: 'smiles', label: 'SMILES' },
    { value: 'mol', label: 'MOL' },
    { value: 'sdf', label: 'SDF' },
    { value: 'inchi', label: 'InChI' },
    { value: 'inchikey', label: 'InChI Key' }
  ];

  const outputFormatOptions = [
    { value: 'smiles', label: 'SMILES' },
    { value: 'mol', label: 'MOL' },
    { value: 'sdf', label: 'SDF' },
    { value: 'inchi', label: 'InChI' },
    { value: 'inchikey', label: 'InChI Key' },
    { value: 'json', label: 'JSON' }
  ];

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
              <Code className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-white">Chemical Format Converter</h1>
          </div>
          <p className="text-xl text-gray-300 max-w-2xl mx-auto">
            Convert between SMILES, MOL, SDF, InChI, and more. 
            Seamlessly transform chemical structures between different formats.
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
            
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Format Selection */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-white font-medium mb-2">
                    Input Format
                  </label>
                  <select
                    value={inputType}
                    onChange={(e) => setInputType(e.target.value)}
                    className="w-full px-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white focus:border-emerald-500 focus:outline-none"
                  >
                    {inputFormatOptions.map(option => (
                      <option key={option.value} value={option.value}>{option.label}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-white font-medium mb-2">
                    Output Format
                  </label>
                  <select
                    value={outputType}
                    onChange={(e) => setOutputType(e.target.value)}
                    className="w-full px-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white focus:border-emerald-500 focus:outline-none"
                  >
                    {outputFormatOptions.map(option => (
                      <option key={option.value} value={option.value}>{option.label}</option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Input Field */}
              <div>
                <label className="block text-white font-medium mb-2">
                  Structure Input
                </label>
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder={`Enter ${inputType.toUpperCase()} structure...`}
                  className="w-full h-32 px-4 py-3 bg-white/10 border border-white/20 rounded-lg text-white placeholder-gray-400 focus:border-emerald-500 focus:outline-none resize-none"
                />
              </div>

              {/* File Upload */}
              <div>
                <label className="block text-white font-medium mb-2">
                  Or Upload File
                </label>
                <div className="border-2 border-dashed border-white/20 rounded-lg p-6 text-center">
                  <Upload className="w-8 h-8 text-gray-400 mx-auto mb-2" />
                  <input
                    type="file"
                    accept=".smi,.mol,.sdf,.txt,.inchi"
                    onChange={handleFileUpload}
                    className="hidden"
                    id="structure-file"
                  />
                  <label htmlFor="structure-file" className="cursor-pointer">
                    <span className="text-emerald-400 hover:text-emerald-300">Click to upload</span>
                    <span className="text-gray-400"> or drag and drop</span>
                  </label>
                  <p className="text-sm text-gray-400 mt-2">Chemical structure files</p>
                </div>
                {input && (
                  <div className="mt-4 p-3 bg-white/5 rounded-lg">
                    <p className="text-sm text-gray-300">File loaded successfully</p>
                  </div>
                )}
              </div>

              {/* Options */}
              <div className="space-y-2">
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="include-metadata"
                    checked={includeMetadata}
                    onChange={(e) => setIncludeMetadata(e.target.checked)}
                    className="w-4 h-4 text-emerald-500 bg-white/10 border-white/20 rounded focus:ring-emerald-500"
                  />
                  <label htmlFor="include-metadata" className="ml-2 text-white">
                    Include molecular metadata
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
                      <span>Converting...</span>
                    </>
                  ) : (
                    <>
                      <ArrowRight className="w-4 h-4" />
                      <span>Convert Format</span>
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
            <h2 className="text-2xl font-semibold text-white mb-6">Conversion Result</h2>
            
            {result ? (
              <div className="space-y-6">
                {/* Converted Structure */}
                <div>
                  <label className="block text-white font-medium mb-2">
                    {outputType.toUpperCase()} Output
                  </label>
                  <div className="bg-white/10 border border-white/20 rounded-lg p-4 max-h-64 overflow-y-auto">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm text-emerald-400">Result</span>
                      <button
                        onClick={() => copyToClipboard(result.converted_structure)}
                        className="text-emerald-400 hover:text-emerald-300 transition-colors"
                      >
                        <Copy className="w-4 h-4" />
                      </button>
                    </div>
                    <pre className="text-white font-mono text-sm whitespace-pre-wrap break-all">
                      {result.converted_structure}
                    </pre>
                  </div>
                </div>

                {/* Metadata */}
                {includeMetadata && result.metadata && (
                  <div>
                    <label className="block text-white font-medium mb-2">Metadata</label>
                    <div className="bg-white/10 border border-white/20 rounded-lg p-4 max-h-64 overflow-y-auto">
                      <div className="grid grid-cols-2 gap-4">
                        {Object.entries(result.metadata).map(([key, value]: [string, any]) => (
                          <div key={key} className="border-b border-white/10 pb-2">
                            <p className="text-sm text-gray-400">{key}</p>
                            <p className="text-white">
                              {typeof value === 'number' ? value.toFixed(4) : String(value)}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}

                {/* Export Options */}
                <div className="pt-4 border-t border-white/10">
                  <h3 className="text-lg font-semibold text-white mb-3">Export Options</h3>
                  <div className="flex space-x-3">
                    <button className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-all flex items-center space-x-2">
                      <Download className="w-4 h-4" />
                      <span>Download Result</span>
                    </button>
                    <button 
                      onClick={() => copyToClipboard(result.converted_structure)}
                      className="px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700 transition-all flex items-center space-x-2"
                    >
                      <Copy className="w-4 h-4" />
                      <span>Copy to Clipboard</span>
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center py-12">
                <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-400">
                  Enter a chemical structure to convert between formats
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
              <h3 className="text-lg font-semibold text-white mb-2">Multiple Formats</h3>
              <p className="text-gray-400">Convert between SMILES, MOL, SDF, InChI, and more</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Batch Processing</h3>
              <p className="text-gray-400">Convert multiple structures simultaneously</p>
            </div>
            <div className="bg-white/5 border border-white/10 rounded-lg p-6 text-center">
              <CheckCircle className="w-8 h-8 text-emerald-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-white mb-2">Metadata Inclusion</h3>
              <p className="text-gray-400">Include molecular properties and metadata in conversions</p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default FormatConverterPage;
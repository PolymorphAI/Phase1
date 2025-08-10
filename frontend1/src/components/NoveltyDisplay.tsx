import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { CheckCircle, XCircle, AlertTriangle, Search, Clock, Zap } from 'lucide-react';

interface NoveltyAnalysis {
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

interface NoveltyDisplayProps {
  noveltyAnalysis: NoveltyAnalysis | null;
  isLoading?: boolean;
  polymerSmiles?: string;
}

const NoveltyDisplay: React.FC<NoveltyDisplayProps> = ({ 
  noveltyAnalysis, 
  isLoading = false, 
  polymerSmiles 
}) => {
  const [showDetails, setShowDetails] = useState(false);

  const getNoveltyColor = (score: number) => {
    if (score >= 0.8) return 'text-emerald-600';
    if (score >= 0.6) return 'text-teal-600';
    if (score >= 0.4) return 'text-lime-600';
    if (score >= 0.2) return 'text-amber-600';
    return 'text-red-600';
  };

  const getNoveltyIcon = (score: number) => {
    if (score >= 0.6) return <CheckCircle className="w-6 h-6 text-emerald-600" />;
    if (score >= 0.4) return <AlertTriangle className="w-6 h-6 text-amber-600" />;
    return <XCircle className="w-6 h-6 text-red-600" />;
  };

  const getDiscoveryBadge = (status: string) => {
    if (status === "NEW DISCOVERY") {
      return (
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-emerald-100 text-emerald-800 border border-emerald-200"
        >
          <Zap className="w-4 h-4 mr-1" />
          NEW DISCOVERY
        </motion.div>
      );
    } else {
      return (
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-gray-100 text-gray-800 border border-gray-200"
        >
          <Search className="w-4 h-4 mr-1" />
          EXISTING MOLECULE
        </motion.div>
      );
    }
  };

  if (isLoading) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="bg-white rounded-lg shadow-lg p-6 border border-gray-200"
      >
        <div className="flex items-center justify-center space-x-2">
          <Clock className="w-5 h-5 text-blue-500 animate-spin" />
          <span className="text-gray-600">Checking novelty across patent databases...</span>
        </div>
        <div className="mt-4 space-y-2">
          <div className="flex items-center space-x-2">
            <Search className="w-4 h-4 text-gray-400" />
            <span className="text-sm text-gray-500">Searching PubChem...</span>
          </div>
          <div className="flex items-center space-x-2">
            <Search className="w-4 h-4 text-gray-400" />
            <span className="text-sm text-gray-500">Searching ChEMBL...</span>
          </div>
          <div className="flex items-center space-x-2">
            <Search className="w-4 h-4 text-gray-400" />
            <span className="text-sm text-gray-500">Searching patent databases...</span>
          </div>
        </div>
      </motion.div>
    );
  }

  if (!noveltyAnalysis) {
    return null;
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-lg shadow-lg p-6 border border-gray-200"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-3">
          {getNoveltyIcon(noveltyAnalysis.novelty_score)}
          <div>
            <h3 className="text-lg font-semibold text-gray-900">Novelty Analysis</h3>
            <p className="text-sm text-gray-500">Patent database search results</p>
          </div>
        </div>
        {getDiscoveryBadge(noveltyAnalysis.discovery_status)}
      </div>

      {/* Novelty Score */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">Novelty Score</span>
          <span className={`text-lg font-bold ${getNoveltyColor(noveltyAnalysis.novelty_score)}`}>
            {(noveltyAnalysis.novelty_score * 100).toFixed(1)}%
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${noveltyAnalysis.novelty_score * 100}%` }}
            transition={{ duration: 1 }}
            className={`h-2 rounded-full ${
              noveltyAnalysis.novelty_score >= 0.8 ? 'bg-emerald-500' :
              noveltyAnalysis.novelty_score >= 0.6 ? 'bg-teal-500' :
              noveltyAnalysis.novelty_score >= 0.4 ? 'bg-lime-500' :
              noveltyAnalysis.novelty_score >= 0.2 ? 'bg-amber-500' : 'bg-red-500'
            }`}
          />
        </div>
      </div>

      {/* Recommendation */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-2">Recommendation</h4>
        <p className="text-sm text-gray-600 bg-gray-50 p-3 rounded-md">
          {noveltyAnalysis.recommendation}
        </p>
      </div>

      {/* Patent Matches Summary */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="text-center">
          <div className="text-2xl font-bold text-red-600">{noveltyAnalysis.exact_matches}</div>
          <div className="text-xs text-gray-500">Exact Matches</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-amber-600">{noveltyAnalysis.similar_matches}</div>
          <div className="text-xs text-gray-500">Similar Matches</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-teal-600">{noveltyAnalysis.text_matches}</div>
          <div className="text-xs text-gray-500">Text Matches</div>
        </div>
      </div>

      {/* Details Toggle */}
      <button
        onClick={() => setShowDetails(!showDetails)}
        className="w-full text-left text-sm text-emerald-700 hover:text-emerald-900 font-medium"
      >
        {showDetails ? 'Hide' : 'Show'} detailed information
      </button>

      {/* Detailed Information */}
      <AnimatePresence>
        {showDetails && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-4 space-y-3"
          >
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <h5 className="text-sm font-medium text-gray-700 mb-1">Canonical SMILES</h5>
                <p className="text-xs font-mono bg-gray-100 p-2 rounded break-all">
                  {noveltyAnalysis.canonical_smiles}
                </p>
              </div>
              <div>
                <h5 className="text-sm font-medium text-gray-700 mb-1">InChI Key</h5>
                <p className="text-xs font-mono bg-gray-100 p-2 rounded break-all">
                  {noveltyAnalysis.inchikey}
                </p>
              </div>
            </div>
            
            <div>
              <h5 className="text-sm font-medium text-gray-700 mb-1">IUPAC Name</h5>
              <p className="text-sm text-gray-600 bg-gray-50 p-2 rounded">
                {noveltyAnalysis.iupac_name}
              </p>
            </div>

            <div>
              <h5 className="text-sm font-medium text-gray-700 mb-1">Total Patents Found</h5>
              <p className="text-sm text-gray-600">
                {noveltyAnalysis.total_patents_found} patents across all databases
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Action Buttons */}
      <div className="mt-6 flex space-x-3">
        <button className="flex-1 bg-emerald-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-emerald-700 transition-colors">
          Save Results
        </button>
        <button className="flex-1 bg-gray-100 text-gray-700 px-4 py-2 rounded-md text-sm font-medium hover:bg-gray-200 transition-colors">
          Export Report
        </button>
      </div>
    </motion.div>
  );
};

export default NoveltyDisplay;

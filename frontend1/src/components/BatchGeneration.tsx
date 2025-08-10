import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Play, Pause, Square, Clock, Zap, Search, CheckCircle, XCircle } from 'lucide-react';
import NoveltyDisplay from './NoveltyDisplay';

interface BatchGenerationProps {
  onStart: (config: BatchConfig) => void;
  onStop: () => void;
  isRunning: boolean;
  status: BatchStatus | null;
}

interface BatchConfig {
  total_polymers: number;
  interval_seconds: number;
  domain: string;
  trigger_condition: string;
}

interface BatchStatus {
  is_running: boolean;
  current_polymer: number;
  total_polymers: number;
  progress_percentage: number;
  start_time: string;
  end_time: string | null;
  results_count: number;
  latest_results: any[];
}

const BatchGeneration: React.FC<BatchGenerationProps> = ({
  onStart,
  onStop,
  isRunning,
  status
}) => {
  const [config, setConfig] = useState<BatchConfig>({
    total_polymers: 10,
    interval_seconds: 30,
    domain: 'agriculture',
    trigger_condition: 'pH < 5'
  });

  const [showResults, setShowResults] = useState(false);

  const handleStart = () => {
    onStart(config);
  };

  const handleStop = () => {
    onStop();
  };

  const getProgressColor = (percentage: number) => {
    if (percentage >= 80) return 'bg-emerald-500';
    if (percentage >= 60) return 'bg-teal-500';
    if (percentage >= 40) return 'bg-lime-500';
    if (percentage >= 20) return 'bg-amber-500';
    return 'bg-red-500';
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6 border border-gray-200">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-gray-900">Timed Polymer Generation</h3>
          <p className="text-sm text-gray-500">Generate polymers automatically with novelty checking</p>
        </div>
        <div className="flex items-center space-x-2">
          {isRunning && (
            <motion.div
              animate={{ scale: [1, 1.1, 1] }}
              transition={{ duration: 1, repeat: Infinity }}
              className="w-3 h-3 bg-green-500 rounded-full"
            />
          )}
        </div>
      </div>

      {/* Configuration Form */}
      {!isRunning && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-4 mb-6"
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Number of Polymers
              </label>
              <input
                type="number"
                min="1"
                max="100"
                value={config.total_polymers}
                onChange={(e) => setConfig({ ...config, total_polymers: parseInt(e.target.value) })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Interval (seconds)
              </label>
              <input
                type="number"
                min="5"
                max="300"
                value={config.interval_seconds}
                onChange={(e) => setConfig({ ...config, interval_seconds: parseInt(e.target.value) })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Application Domain
              </label>
              <select
                value={config.domain}
                onChange={(e) => setConfig({ ...config, domain: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="agriculture">Agriculture</option>
                <option value="water">Water Management</option>
                <option value="urban">Urban Planning</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Trigger Condition
              </label>
              <input
                type="text"
                value={config.trigger_condition}
                onChange={(e) => setConfig({ ...config, trigger_condition: e.target.value })}
                placeholder="e.g., pH < 5, temperature > 30"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        </motion.div>
      )}

      {/* Control Buttons */}
      <div className="flex space-x-3 mb-6">
        {!isRunning ? (
          <button
            onClick={handleStart}
            className="flex items-center space-x-2 bg-emerald-600 text-white px-4 py-2 rounded-md hover:bg-emerald-700 transition-colors"
          >
            <Play className="w-4 h-4" />
            <span>Start Generation</span>
          </button>
        ) : (
          <button
            onClick={handleStop}
            className="flex items-center space-x-2 bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700 transition-colors"
          >
            <Pause className="w-4 h-4" />
            <span>Stop Generation</span>
          </button>
        )}
      </div>

      {/* Progress Display */}
      {isRunning && status && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="mb-6"
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-700">
              Progress: {status.current_polymer} / {status.total_polymers}
            </span>
            <span className="text-sm text-gray-500">
              {status.progress_percentage.toFixed(1)}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-3">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${status.progress_percentage}%` }}
              transition={{ duration: 0.5 }}
              className={`h-3 rounded-full ${getProgressColor(status.progress_percentage)}`}
            />
          </div>
          
          <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-emerald-600">{status.results_count}</div>
              <div className="text-xs text-gray-500">Generated</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-green-600">
                {status.latest_results.filter(r => r.novelty_analysis?.is_novel).length}
              </div>
              <div className="text-xs text-gray-500">Novel</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-amber-600">
                {status.latest_results.filter(r => !r.novelty_analysis?.is_novel).length}
              </div>
              <div className="text-xs text-gray-500">Existing</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-teal-600">
                {status.latest_results.length > 0 ? 
                  (status.latest_results.filter(r => r.novelty_analysis?.is_novel).length / status.latest_results.length * 100).toFixed(1) : 0}%
              </div>
              <div className="text-xs text-gray-500">Success Rate</div>
            </div>
          </div>
        </motion.div>
      )}

      {/* Latest Results */}
      {status && status.latest_results.length > 0 && (
        <div className="mb-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-md font-semibold text-gray-900">Latest Results</h4>
            <button
              onClick={() => setShowResults(!showResults)}
              className="text-sm text-blue-600 hover:text-blue-800"
            >
              {showResults ? 'Hide' : 'Show'} Details
            </button>
          </div>

          <AnimatePresence>
            {showResults && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                className="space-y-4"
              >
                {status.latest_results.slice(-3).reverse().map((result, index) => (
                  <motion.div
                    key={result.polymer_number}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className="bg-gray-50 rounded-lg p-4 border border-gray-200"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center space-x-2">
                        <span className="text-sm font-medium text-gray-700">
                          Polymer #{result.polymer_number}
                        </span>
                        {result.novelty_analysis?.is_novel ? (
                          <div className="flex items-center space-x-1 text-green-600">
                            <Zap className="w-4 h-4" />
                            <span className="text-xs font-medium">NEW DISCOVERY</span>
                          </div>
                        ) : (
                          <div className="flex items-center space-x-1 text-gray-600">
                            <Search className="w-4 h-4" />
                            <span className="text-xs font-medium">EXISTING</span>
                          </div>
                        )}
                      </div>
                      <span className="text-xs text-gray-500">
                        {new Date(result.generation_time).toLocaleTimeString()}
                      </span>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <span className="text-gray-500">SMILES:</span>
                        <p className="font-mono text-xs break-all">{result.polymer.smiles}</p>
                      </div>
                      <div>
                        <span className="text-gray-500">Novelty Score:</span>
                        <p className="font-medium">
                          {(result.novelty_analysis.novelty_score * 100).toFixed(1)}%
                        </p>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      )}

      {/* Discovery Alert */}
      {status && status.latest_results.length > 0 && 
       status.latest_results[status.latest_results.length - 1]?.novelty_analysis?.is_novel && (
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          className="bg-emerald-50 border border-emerald-200 rounded-lg p-4"
        >
          <div className="flex items-center space-x-2">
            <Zap className="w-5 h-5 text-emerald-600" />
            <div>
              <h4 className="text-sm font-semibold text-emerald-800">New Discovery!</h4>
              <p className="text-sm text-emerald-700">
                The latest generated polymer appears to be a novel discovery with a novelty score of{' '}
                {(status.latest_results[status.latest_results.length - 1].novelty_analysis.novelty_score * 100).toFixed(1)}%
              </p>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  );
};

export default BatchGeneration;

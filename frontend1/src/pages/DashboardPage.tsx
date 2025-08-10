import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '@/hooks/useAuth';
import { useMutation } from 'react-query';
import { polymerAPI, testAPIConnection } from '@/utils/api';
import { DOMAIN_CONFIGS, getScoreColor, getScoreLabel } from '@/utils/constants';
import { PolymerRequest, PolymerResponse } from '@/types';
import { MoleculeViewer } from '@/components/MoleculeViewer';
import { ResultsPage } from './ResultsPage';
import { LogOut, Settings, History, Zap, TrendingUp, Shield, Clock, Play } from 'lucide-react';
import toast from 'react-hot-toast';

export const DashboardPage = () => {
  const { user, logout } = useAuth();
  const [selectedDomain, setSelectedDomain] = useState<'agriculture' | 'water' | 'urban'>('agriculture');
  const [selectedTrigger, setSelectedTrigger] = useState('');
  const [generatedPolymer, setGeneratedPolymer] = useState<PolymerResponse | null>(null);
  const [activeTab, setActiveTab] = useState<'atoms' | 'bonds'>('atoms');
  const [showResults, setShowResults] = useState(false);
  const [generatedPolymers, setGeneratedPolymers] = useState<PolymerResponse[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);
  const [generationTime, setGenerationTime] = useState<number>(0);
  const [selectedTime, setSelectedTime] = useState<number>(1);

  // Test API connection on component mount
  useEffect(() => {
    const testConnection = async () => {
      console.log('DashboardPage mounted, testing API connection...');
      const isConnected = await testAPIConnection();
      if (isConnected) {
        console.log('✅ API connection successful');
      } else {
        console.error('❌ API connection failed');
        toast.error('Cannot connect to backend server. Please check if the server is running.');
      }
    };
    
    testConnection();
  }, []);

  const generateMutation = useMutation(
    (request: PolymerRequest) => polymerAPI.generate(request),
    {
      onSuccess: (data) => {
        console.log('Polymer generation successful:', data);
        // Ensure novelty_analysis exists or provide default
        if (!data.novelty_analysis) {
          data.novelty_analysis = {
            novelty_score: 0.5,
            recommendation: "Novelty analysis unavailable",
            total_patents_found: 0,
            exact_matches: 0,
            similar_matches: 0,
            text_matches: 0,
            canonical_smiles: data.smiles,
            inchikey: "",
            iupac_name: "Unknown",
            is_novel: false,
            discovery_status: "ANALYSIS UNAVAILABLE"
          };
        }
        setGeneratedPolymer(data);
        toast.success('Polymer generated successfully!');
      },
      onError: (error: any) => {
        console.error('Polymer generation error:', error);
        const errorMessage = error.response?.data?.detail || error.message || 'Failed to generate polymer. Please try again.';
        toast.error(errorMessage);
      },
    }
  );

  const generateMultiplePolymers = async (duration: number) => {
    setIsGenerating(true);
    setGenerationTime(0);
    const polymers: PolymerResponse[] = [];
    const startTime = Date.now();
    
    const interval = setInterval(() => {
      setGenerationTime(Math.floor((Date.now() - startTime) / 1000));
    }, 1000);

    try {
      while (Date.now() - startTime < duration * 60 * 1000) {
        const request: PolymerRequest = {
          domain: selectedDomain,
          trigger_condition: selectedTrigger || undefined,
        };
        
        const polymer = await polymerAPI.generate(request);
        polymers.push(polymer);
        
        // Small delay between generations
        await new Promise(resolve => setTimeout(resolve, 2000));
      }
      
      setGeneratedPolymers(polymers);
      setShowResults(true);
      toast.success(`${polymers.length} polymers generated successfully!`);
    } catch (error: any) {
      toast.error('Error during batch generation. Please try again.');
    } finally {
      clearInterval(interval);
      setIsGenerating(false);
      setGenerationTime(0);
    }
  };

  const handleGenerate = () => {
    const request: PolymerRequest = {
      domain: selectedDomain,
      trigger_condition: selectedTrigger || undefined,
    };
    generateMutation.mutate(request);
  };

  const handleLogout = async () => {
    await logout();
  };

  const currentDomain = DOMAIN_CONFIGS[selectedDomain];

  // Show results page if polymers have been generated
  if (showResults && generatedPolymers.length > 0) {
    return (
      <ResultsPage 
        generatedPolymers={generatedPolymers}
        onBack={() => setShowResults(false)}
      />
    );
  }

  return (
    <div className="min-h-screen polymer-bg">
      {/* Header */}
      <header className="border-b border-white/20 glass sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center space-x-4"
            >
              <div className="text-2xl font-bold gradient-text">PolyMorph-AI</div>
              <div className="text-sm text-muted-foreground">
                Welcome back, {user?.username}
              </div>
            </motion.div>
            
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center space-x-4"
            >
              <button className="p-2 text-muted-foreground hover:text-foreground transition-colors">
                <History className="w-5 h-5" />
              </button>
              <button className="p-2 text-muted-foreground hover:text-foreground transition-colors">
                <Settings className="w-5 h-5" />
              </button>
              <button
                onClick={handleLogout}
                className="p-2 text-muted-foreground hover:text-destructive transition-colors"
              >
                <LogOut className="w-5 h-5" />
              </button>
            </motion.div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Generation Panel */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            <div className="card p-8">
              <h2 className="text-2xl font-bold mb-6">Generate Polymer</h2>
              
              {/* Domain Selection */}
              <div className="mb-6">
                <label className="block text-sm font-medium mb-3">Application Domain</label>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {Object.entries(DOMAIN_CONFIGS).map(([key, config]) => (
                    <motion.button
                      key={key}
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      onClick={() => {
                        setSelectedDomain(key as 'agriculture' | 'water' | 'urban');
                        setSelectedTrigger('');
                      }}
                      className={`domain-card ${
                        selectedDomain === key ? 'selected' : ''
                      }`}
                    >
                      <div className="text-2xl mb-2">{config.icon}</div>
                      <div className="font-medium">{config.name}</div>
                      <div className="text-xs text-muted-foreground mt-1">
                        {config.description}
                      </div>
                    </motion.button>
                  ))}
                </div>
              </div>

              {/* Trigger Selection */}
              <div className="mb-6">
                <label className="block text-sm font-medium mb-3">Trigger Condition</label>
                <div className="space-y-2">
                  <div className="flex flex-wrap gap-2">
                    {currentDomain.triggers.map((trigger) => (
                      <motion.button
                        key={trigger.value}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={() => setSelectedTrigger(trigger.value)}
                        className={`trigger-button ${
                          selectedTrigger === trigger.value ? 'selected' : ''
                        }`}
                      >
                        {trigger.label}
                      </motion.button>
                    ))}
                  </div>
                  
                  <div className="text-xs text-muted-foreground italic">
                    Or specify a custom condition:
                  </div>
                  <input
                    type="text"
                    value={selectedTrigger}
                    onChange={(e) => setSelectedTrigger(e.target.value)}
                    className="input-field"
                    placeholder="e.g., pH < 5, temperature > 30"
                  />
                </div>
              </div>

              {/* Single Generation */}
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                disabled={generateMutation.isLoading || isGenerating}
                onClick={handleGenerate}
                className="button-primary w-full mb-6"
              >
                {generateMutation.isLoading ? (
                  <div className="flex items-center justify-center">
                    <div className="w-5 h-5 border-2 border-emerald-700 border-t-transparent rounded-full animate-spin mr-2" />
                    Generating...
                  </div>
                ) : (
                  <div className="flex items-center justify-center">
                    <Zap className="w-5 h-5 mr-2" />
                    Generate Single Polymer
                  </div>
                )}
              </motion.button>

              {/* Timed Generation */}
              <div className="space-y-4">
                <div className="text-sm font-medium text-gray-700 bg-gradient-to-r from-emerald-50 to-teal-50 p-4 rounded-lg border border-emerald-200 shadow-sm">
                🚀 Batch Generation - Generate multiple polymers over time
              </div>
                
                {/* Time Selection */}
                <div className="grid grid-cols-2 gap-3">
                  {[1, 2, 10, 30].map((time) => (
                    <button
                      key={time}
                      onClick={() => setSelectedTime(time)}
                      className={`p-4 rounded-lg border-2 transition-all ${
                        selectedTime === time
                          ? 'border-emerald-500 bg-gradient-to-r from-emerald-50 to-teal-50 shadow-lg'
                          : 'border-gray-200 hover:border-emerald-300 hover:shadow-md bg-white'
                      }`}
                    >
                      <div className="flex items-center justify-center space-x-2">
                        <Clock className="w-5 h-5 text-emerald-600" />
                        <span className="font-semibold text-gray-700">{time} min</span>
                      </div>
                    </button>
                  ))}
                </div>

                {/* Generate Button */}
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                disabled={isGenerating}
                onClick={() => generateMultiplePolymers(selectedTime)}
                className="button-primary w-full"
              >
                {isGenerating ? (
                  <div className="flex items-center justify-center">
                    <div className="w-5 h-5 border-2 border-emerald-700 border-t-transparent rounded-full animate-spin mr-2" />
                    Generating... ({generationTime}s)
                  </div>
                ) : (
                  <div className="flex items-center justify-center">
                    <Play className="w-5 h-5 mr-2" />
                    Generate for {selectedTime} minutes
                  </div>
                )}
              </motion.button>

              {/* Generation Status */}
              {isGenerating && (
                <div className="mt-6 p-4 bg-gradient-to-r from-emerald-50 to-teal-50 rounded-xl border border-emerald-200 pulse-glow">
                  <div className="text-sm text-emerald-700 text-center">
                    <div className="font-semibold mb-2 text-lg">🧬 Your biodegradable polymers are being generated...</div>
                    <div className="text-sm opacity-80">This will take approximately {selectedTime} minutes</div>
                    <div className="mt-2 text-xs text-emerald-600">Processing time: {generationTime}s</div>
                  </div>
                </div>
              )}
              </div>
            </div>
          </motion.div>

          {/* Results Panel */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="space-y-6"
          >
            <AnimatePresence mode="wait">
              {generatedPolymer ? (
                <motion.div
                  key="results"
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  className="card p-8 molecular-bg flex flex-col items-center gap-8"
                >
                  {/* 1. Molecular Structure Image */}
                  <div className="w-full flex flex-col items-center">
                    <h2 className="text-2xl font-bold mb-4 text-center">Molecular Structure</h2>
                    <MoleculeViewer 
                      smiles={generatedPolymer.smiles}
                      width={420}
                      height={320}
                      className="w-full max-w-lg mx-auto shadow-lg rounded-2xl border border-gray-200 bg-white"
                    />
                  </div>
                  {/* 2. Degradability, Synthesizability, Kill Switch (one line) */}
                  <div className="w-full flex flex-row items-center justify-center gap-8 mb-2">
                    <div className="flex flex-col items-center">
                      <span className="text-xs text-gray-500 mb-1">Degradability</span>
                      <span className={`text-lg font-bold ${getScoreColor(generatedPolymer.degradability_score)}`}>{(generatedPolymer.degradability_score * 100).toFixed(1)}%</span>
                    </div>
                    <div className="flex flex-col items-center">
                      <span className="text-xs text-gray-500 mb-1">Synthesizability</span>
                      <span className={`text-lg font-bold ${getScoreColor(generatedPolymer.synthesizability_score)}`}>{(generatedPolymer.synthesizability_score * 100).toFixed(1)}%</span>
                    </div>
                    <div className="flex flex-col items-center">
                      <span className="text-xs text-gray-500 mb-1">Kill Switch</span>
                      <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${generatedPolymer.has_kill_switch ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800'}`}>{generatedPolymer.has_kill_switch ? 'Present' : 'Not Detected'}</span>
                    </div>
                  </div>
                  {/* 3. Formula */}
                  {generatedPolymer.nomenclature && (
                    <div className="w-full flex flex-col items-center mb-2">
                      <span className="text-xs text-gray-500 mb-1">Formula</span>
                      <span className="text-lg font-mono font-semibold text-emerald-700">{generatedPolymer.nomenclature.formula}</span>
                    </div>
                  )}
                  {/* 4. Remaining Details */}
                  <div className="w-full grid grid-cols-1 md:grid-cols-2 gap-6 mt-4">
                    {/* Nomenclature */}
                    {generatedPolymer.nomenclature && (
                      <div className="bg-emerald-50 rounded-xl p-4 border border-emerald-100">
                        <h4 className="font-medium mb-2 text-emerald-700">Nomenclature</h4>
                        <div className="space-y-1 text-sm">
                          <p><span className="font-medium">Name:</span> {generatedPolymer.nomenclature.name}</p>
                          <p><span className="font-medium">Structure:</span> {generatedPolymer.nomenclature.structure_type}</p>
                          <p><span className="font-medium">Functional Groups:</span> {generatedPolymer.nomenclature.functional_groups.length > 0 ? generatedPolymer.nomenclature.functional_groups.join(', ') : 'None identified'}</p>
                        </div>
                      </div>
                    )}
                    {/* Molecular Properties */}
                    {generatedPolymer.visualization && (
                      <div className="bg-teal-50 rounded-xl p-4 border border-teal-100">
                        <h4 className="font-medium mb-2 text-teal-700">Molecular Properties</h4>
                        <div className="grid grid-cols-2 gap-2 text-sm">
                          <div>
                            <p><span className="font-medium">Molecular Weight:</span> {generatedPolymer.visualization.molecular_weight.toFixed(2)} g/mol</p>
                            <p><span className="font-medium">Rings:</span> {generatedPolymer.visualization.num_rings}</p>
                            <p><span className="font-medium">Rotatable Bonds:</span> {generatedPolymer.visualization.num_rotatable_bonds}</p>
                          </div>
                          <div>
                            <p><span className="font-medium">H-bond Donors:</span> {generatedPolymer.visualization.num_h_donors}</p>
                            <p><span className="font-medium">H-bond Acceptors:</span> {generatedPolymer.visualization.num_h_acceptors}</p>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </motion.div>
              ) : (
                <motion.div
                  key="empty"
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  className="card p-8 molecular-bg flex flex-col items-center justify-center min-h-[400px] text-center"
                >
                  <div className="w-20 h-20 bg-gradient-to-r from-blue-100 to-indigo-100 rounded-full flex items-center justify-center mb-6">
                    <svg className="w-10 h-10 text-blue-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
                    </svg>
                  </div>
                  <h3 className="text-xl font-bold mb-3 gradient-text">No Polymer Generated</h3>
                  <p className="text-gray-600 max-w-md">
                    Configure your settings and click Generate Polymer to create your first AI-designed biodegradable polymer.
                  </p>
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        </div>
      </div>
    </div>
  );
}; 
import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowLeft, SortAsc, SortDesc, Filter, Search, Download } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { MoleculeViewer } from '@/components/MoleculeViewer';
import { PolymerResponse } from '@/types';
import { downloadPolymersPDF } from '@/utils/pdfGenerator';

type SortOption = 'degradability' | 'synthesizability' | 'name' | 'formula';
type SortOrder = 'asc' | 'desc';

interface ResultsPageProps {
  generatedPolymers: PolymerResponse[];
  onBack: () => void;
}

export const ResultsPage = ({ generatedPolymers, onBack }: ResultsPageProps) => {
  const navigate = useNavigate();
  const [sortedPolymers, setSortedPolymers] = useState<PolymerResponse[]>(generatedPolymers);
  const [sortBy, setSortBy] = useState<SortOption>('degradability');
  const [sortOrder, setSortOrder] = useState<SortOrder>('desc');
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedPolymer, setSelectedPolymer] = useState<PolymerResponse | null>(null);
  const [isGeneratingPDF, setIsGeneratingPDF] = useState(false);

  useEffect(() => {
    let filtered = generatedPolymers.filter(polymer => 
      polymer.nomenclature?.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      polymer.nomenclature?.formula.toLowerCase().includes(searchTerm.toLowerCase())
    );

    filtered.sort((a, b) => {
      let aValue: number | string;
      let bValue: number | string;

      switch (sortBy) {
        case 'degradability':
          aValue = a.degradability_score;
          bValue = b.degradability_score;
          break;
        case 'synthesizability':
          aValue = a.synthesizability_score;
          bValue = b.synthesizability_score;
          break;
        case 'name':
          aValue = a.nomenclature?.name || '';
          bValue = b.nomenclature?.name || '';
          break;
        case 'formula':
          aValue = a.nomenclature?.formula || '';
          bValue = b.nomenclature?.formula || '';
          break;
        default:
          aValue = a.degradability_score;
          bValue = b.degradability_score;
      }

      if (typeof aValue === 'number' && typeof bValue === 'number') {
        return sortOrder === 'asc' ? aValue - bValue : bValue - aValue;
      } else {
        return sortOrder === 'asc' 
          ? aValue.toString().localeCompare(bValue.toString())
          : bValue.toString().localeCompare(aValue.toString());
      }
    });

    setSortedPolymers(filtered);
  }, [generatedPolymers, sortBy, sortOrder, searchTerm]);

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-emerald-600';
    if (score >= 0.6) return 'text-teal-600';
    if (score >= 0.4) return 'text-lime-600';
    return 'text-red-600';
  };

  const getScoreLabel = (score: number) => {
    if (score >= 0.8) return 'Excellent';
    if (score >= 0.6) return 'Good';
    if (score >= 0.4) return 'Moderate';
    return 'Poor';
  };

  const handleDownloadPDF = async () => {
    setIsGeneratingPDF(true);
    try {
      const filename = `polymorph-polymers-${new Date().toISOString().split('T')[0]}.pdf`;
      await downloadPolymersPDF(generatedPolymers, filename);
    } catch (error) {
      console.error('Error generating PDF:', error);
    } finally {
      setIsGeneratingPDF(false);
    }
  };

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
              <button
                onClick={onBack}
                className="p-2 text-muted-foreground hover:text-foreground transition-colors"
              >
                <ArrowLeft className="w-5 h-5" />
              </button>
              <div className="text-2xl font-bold gradient-text">Generated Polymers</div>
              <div className="text-sm text-muted-foreground">
                {generatedPolymers.length} polymers generated
              </div>
            </motion.div>
            
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center space-x-4"
            >
              <button 
                onClick={handleDownloadPDF}
                disabled={isGeneratingPDF}
                className="p-2 text-muted-foreground hover:text-foreground transition-colors disabled:opacity-50"
                title="Download PDF Report"
              >
                {isGeneratingPDF ? (
                  <div className="w-5 h-5 border-2 border-muted-foreground border-t-transparent rounded-full animate-spin" />
                ) : (
                  <Download className="w-5 h-5" />
                )}
              </button>
            </motion.div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 lg:px-8 py-8">
        {/* Controls */}
        <div className="mb-8 space-y-4">
          {/* Search and Sort */}
          <div className="flex flex-col lg:flex-row gap-4">
            {/* Search */}
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <input
                type="text"
                placeholder="Search by name or formula..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-border rounded-lg bg-card focus:outline-none focus:ring-2 focus:ring-primary"
              />
            </div>

            {/* Sort Controls */}
            <div className="flex gap-2">
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as SortOption)}
                className="px-3 py-2 border border-border rounded-lg bg-card focus:outline-none focus:ring-2 focus:ring-primary"
              >
                <option value="degradability">Sort by Degradability</option>
                <option value="synthesizability">Sort by Synthesizability</option>
                <option value="name">Sort by Name</option>
                <option value="formula">Sort by Formula</option>
              </select>
              
              <button
                onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
                className="p-2 border border-border rounded-lg bg-card hover:bg-accent transition-colors"
              >
                {sortOrder === 'asc' ? <SortAsc className="w-4 h-4" /> : <SortDesc className="w-4 h-4" />}
              </button>

              {/* Download PDF Button */}
              <button
                onClick={handleDownloadPDF}
                disabled={isGeneratingPDF}
                className="px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors flex items-center gap-2 disabled:opacity-50"
              >
                {isGeneratingPDF ? (
                  <>
                    <div className="w-4 h-4 border-2 border-primary-foreground border-t-transparent rounded-full animate-spin" />
                    Generating PDF...
                  </>
                ) : (
                  <>
                    <Download className="w-4 h-4" />
                    Download PDF
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="stats-card">
              <div className="text-3xl font-bold gradient-text">{generatedPolymers.length}</div>
              <div className="text-sm text-gray-600 font-medium">Total Polymers</div>
            </div>
            <div className="stats-card">
              <div className="text-3xl font-bold text-emerald-600">
                {generatedPolymers.filter(p => p.degradability_score >= 0.8).length}
              </div>
              <div className="text-sm text-gray-600 font-medium">High Degradability</div>
            </div>
            <div className="stats-card">
              <div className="text-3xl font-bold text-teal-600">
                {generatedPolymers.filter(p => p.synthesizability_score >= 0.8).length}
              </div>
              <div className="text-sm text-gray-600 font-medium">High Synthesizability</div>
            </div>
            <div className="stats-card">
              <div className="text-3xl font-bold text-lime-600">
                {generatedPolymers.filter(p => p.has_kill_switch).length}
              </div>
              <div className="text-sm text-gray-600 font-medium">With Kill Switch</div>
            </div>
          </div>
        </div>

        {/* Polymer Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
          <AnimatePresence>
            {sortedPolymers.map((polymer, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ delay: index * 0.1 }}
                className="card p-6 hover:shadow-lg transition-shadow cursor-pointer"
                onClick={() => setSelectedPolymer(polymer)}
              >
                {/* Molecular Structure */}
                <div className="mb-4">
                  <MoleculeViewer 
                    smiles={polymer.smiles}
                    width={200}
                    height={150}
                    className="mx-auto"
                  />
                </div>

                {/* Formula */}
                <div className="text-center mb-4">
                  <div className="text-sm font-medium text-muted-foreground mb-1">Molecular Formula</div>
                  <div className="text-lg font-mono font-bold text-primary">
                    {polymer.nomenclature?.formula || 'Unknown'}
                  </div>
                </div>

                {/* Properties */}
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div className="text-center">
                    <div className="text-xs text-muted-foreground mb-1">Degradability</div>
                    <div className={`text-lg font-bold ${getScoreColor(polymer.degradability_score)}`}>
                      {(polymer.degradability_score * 100).toFixed(1)}%
                    </div>
                    <div className="text-xs text-muted-foreground">
                      {getScoreLabel(polymer.degradability_score)}
                    </div>
                  </div>
                  <div className="text-center">
                    <div className="text-xs text-muted-foreground mb-1">Synthesizability</div>
                    <div className={`text-lg font-bold ${getScoreColor(polymer.synthesizability_score)}`}>
                      {(polymer.synthesizability_score * 100).toFixed(1)}%
                    </div>
                    <div className="text-xs text-muted-foreground">
                      {getScoreLabel(polymer.synthesizability_score)}
                    </div>
                  </div>
                </div>

                {/* Kill Switch */}
                <div className="text-center mb-4">
                  <span className={`property-badge ${
                    polymer.has_kill_switch ? 'excellent' : 'poor'
                  }`}>
                    {polymer.has_kill_switch ? 'Kill Switch Present' : 'No Kill Switch'}
                  </span>
                </div>

                {/* Name */}
                <div className="text-center">
                  <div className="text-sm font-medium text-foreground">
                    {polymer.nomenclature?.name || 'Unnamed Polymer'}
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>

        {/* No Results */}
        {sortedPolymers.length === 0 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-12"
          >
            <div className="text-muted-foreground">
              {searchTerm ? 'No polymers match your search.' : 'No polymers generated yet.'}
            </div>
          </motion.div>
        )}
      </div>

      {/* Detailed Polymer Modal */}
      <AnimatePresence>
        {selectedPolymer && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
            onClick={() => setSelectedPolymer(null)}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-card rounded-xl p-6 max-w-4xl w-full max-h-[90vh] overflow-y-auto"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Left Column - Structure */}
                <div>
                  <h3 className="text-xl font-bold mb-4">Molecular Structure</h3>
                  <MoleculeViewer 
                    smiles={selectedPolymer.smiles}
                    width={300}
                    height={250}
                    className="mx-auto"
                  />
                </div>

                {/* Right Column - Properties */}
                <div className="space-y-6">
                  <div>
                    <h3 className="text-xl font-bold mb-4">Properties</h3>
                    
                    {/* Formula */}
                    <div className="mb-4">
                      <div className="text-sm font-medium text-muted-foreground mb-1">Molecular Formula</div>
                      <div className="text-2xl font-mono font-bold text-primary">
                        {selectedPolymer.nomenclature?.formula}
                      </div>
                    </div>

                    {/* Scores */}
                    <div className="grid grid-cols-2 gap-4 mb-4">
                      <div>
                        <div className="text-sm font-medium text-muted-foreground mb-1">Degradability</div>
                        <div className={`text-xl font-bold ${getScoreColor(selectedPolymer.degradability_score)}`}>
                          {(selectedPolymer.degradability_score * 100).toFixed(1)}%
                        </div>
                      </div>
                      <div>
                        <div className="text-sm font-medium text-muted-foreground mb-1">Synthesizability</div>
                        <div className={`text-xl font-bold ${getScoreColor(selectedPolymer.synthesizability_score)}`}>
                          {(selectedPolymer.synthesizability_score * 100).toFixed(1)}%
                        </div>
                      </div>
                    </div>

                    {/* Kill Switch */}
                    <div className="mb-4">
                      <div className="text-sm font-medium text-muted-foreground mb-1">Kill Switch</div>
                      <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
                        selectedPolymer.has_kill_switch 
                          ? 'bg-emerald-100 text-emerald-800' 
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {selectedPolymer.has_kill_switch ? 'Present' : 'Not Detected'}
                      </span>
                    </div>
                  </div>

                  {/* Nomenclature */}
                  {selectedPolymer.nomenclature && (
                    <div>
                      <h4 className="font-medium mb-2">Nomenclature</h4>
                      <div className="space-y-1 text-sm">
                        <p><span className="font-medium">Name:</span> {selectedPolymer.nomenclature.name}</p>
                        <p><span className="font-medium">Structure:</span> {selectedPolymer.nomenclature.structure_type}</p>
                        <p><span className="font-medium">Functional Groups:</span> {selectedPolymer.nomenclature.functional_groups.join(', ')}</p>
                      </div>
                    </div>
                  )}

                  {/* Molecular Properties */}
                  {selectedPolymer.visualization && (
                    <div>
                      <h4 className="font-medium mb-2">Molecular Properties</h4>
                      <div className="grid grid-cols-2 gap-2 text-sm">
                        <p><span className="font-medium">Molecular Weight:</span> {selectedPolymer.visualization.molecular_weight.toFixed(2)} g/mol</p>
                        <p><span className="font-medium">Rings:</span> {selectedPolymer.visualization.num_rings}</p>
                        <p><span className="font-medium">Rotatable Bonds:</span> {selectedPolymer.visualization.num_rotatable_bonds}</p>
                        <p><span className="font-medium">H-bond Donors:</span> {selectedPolymer.visualization.num_h_donors}</p>
                        <p><span className="font-medium">H-bond Acceptors:</span> {selectedPolymer.visualization.num_h_acceptors}</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}; 
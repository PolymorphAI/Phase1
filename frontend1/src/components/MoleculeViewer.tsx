import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import { Eye, EyeOff, Settings } from 'lucide-react';

declare global {
  interface Window {
    SmilesDrawer: any;
  }
}

interface MoleculeViewerProps {
  smiles: string;
  width?: number;
  height?: number;
  className?: string;
}

type VisualizationMode = 'detailed' | 'compact' | 'skeletal' | 'traditional';

export const MoleculeViewer = ({ 
  smiles, 
  width = 280, 
  height = 200, 
  className = "" 
}: MoleculeViewerProps) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [error, setError] = useState<string | null>(null);
  const [visualizationMode, setVisualizationMode] = useState<VisualizationMode>('detailed');
  const [showControls, setShowControls] = useState(false);
  const [debugInfo, setDebugInfo] = useState<string>('');
  const [isSmilesDrawerLoaded, setIsSmilesDrawerLoaded] = useState(false);

  // Check if SmilesDrawer is loaded
  useEffect(() => {
    const checkSmilesDrawer = () => {
      const isLoaded = typeof window.SmilesDrawer !== 'undefined';
      setIsSmilesDrawerLoaded(isLoaded);
      console.log('SmilesDrawer loaded:', isLoaded);
      if (!isLoaded) {
        setError('Molecular renderer not available. Please refresh the page.');
      }
    };

    // Check immediately
    checkSmilesDrawer();

    // Also check after a delay in case it loads asynchronously
    const timer = setTimeout(checkSmilesDrawer, 1000);
    return () => clearTimeout(timer);
  }, []);

  const calculateMolecularFormula = (smiles: string): string => {
    try {
      // Simple formula calculation from SMILES
      const atomCounts: { [key: string]: number } = {};
      
      // Count atoms in SMILES string
      const matches = smiles.match(/[A-Z][a-z]?/g) || [];
      matches.forEach(atom => {
        atomCounts[atom] = (atomCounts[atom] || 0) + 1;
      });
      
      // Convert numbers to subscript
      const toSubscript = (num: number): string => {
        const subscriptMap: { [key: string]: string } = {
          '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄', '5': '₅',
          '6': '₆', '7': '₇', '8': '₈', '9': '₉'
        };
        return num.toString().split('').map(digit => subscriptMap[digit]).join('');
      };
      
      // Build formula string with subscripts
      let formula = '';
      if (atomCounts['C']) formula += `C${atomCounts['C'] > 1 ? toSubscript(atomCounts['C']) : ''}`;
      if (atomCounts['H']) formula += `H${atomCounts['H'] > 1 ? toSubscript(atomCounts['H']) : ''}`;
      if (atomCounts['O']) formula += `O${atomCounts['O'] > 1 ? toSubscript(atomCounts['O']) : ''}`;
      if (atomCounts['N']) formula += `N${atomCounts['N'] > 1 ? toSubscript(atomCounts['N']) : ''}`;
      if (atomCounts['S']) formula += `S${atomCounts['S'] > 1 ? toSubscript(atomCounts['S']) : ''}`;
      if (atomCounts['P']) formula += `P${atomCounts['P'] > 1 ? toSubscript(atomCounts['P']) : ''}`;
      
      return formula || 'Unknown';
    } catch (error) {
      return 'Unknown';
    }
  };

  const getDrawerConfig = (mode: VisualizationMode) => {
    const baseConfig = {
      width,
      height,
      theme: {
        C: '#000000',    // Carbon - Black
        N: '#0000FF',    // Nitrogen - Blue
        O: '#FF0000',    // Oxygen - Red
        S: '#FFFF00',    // Sulfur - Yellow
        P: '#FFA500',    // Phosphorus - Orange
        F: '#00FF00',    // Fluorine - Green
        Cl: '#00FF00',   // Chlorine - Green
        Br: '#A52A2A',   // Bromine - Brown
        I: '#800080',    // Iodine - Purple
        H: '#CCCCCC'     // Hydrogen - Light Gray
      }
    };

    switch (mode) {
      case 'traditional':
        return {
          ...baseConfig,
          bondThickness: 5,
          bondLength: 35,
          atomVisualization: 'default',
          terminalCarbons: true,
          explicitHydrogens: true,
          compactDrawing: false,
          showAtomNumbers: false,
          showBondNumbers: false,
          bondSpacing: 3,
          atomRadius: 10,
          fontSize: 14,
          showBondTypes: true,
          fontFamily: 'Arial, Helvetica, sans-serif'
        };
      case 'detailed':
        return {
          ...baseConfig,
          bondThickness: 4,
          bondLength: 30,
          atomVisualization: 'default',
          terminalCarbons: true,
          explicitHydrogens: true,
          compactDrawing: false,
          showAtomNumbers: false,
          showBondNumbers: false,
          bondSpacing: 2,
          atomRadius: 8,
          fontSize: 12,
          fontFamily: 'Arial, Helvetica, sans-serif'
        };
      case 'compact':
        return {
          ...baseConfig,
          bondThickness: 3,
          bondLength: 22,
          atomVisualization: 'default',
          terminalCarbons: true,
          explicitHydrogens: false,
          compactDrawing: false,
          showAtomNumbers: false,
          showBondNumbers: false,
          bondSpacing: 1.5,
          atomRadius: 6,
          fontFamily: 'Arial, Helvetica, sans-serif'
        };
      case 'skeletal':
        return {
          ...baseConfig,
          bondThickness: 2,
          bondLength: 15,
          atomVisualization: 'none',
          terminalCarbons: false,
          explicitHydrogens: false,
          compactDrawing: true,
          showAtomNumbers: false,
          showBondNumbers: false
        };
      default:
        return baseConfig;
    }
  };

  useEffect(() => {
    setError(null);
    setDebugInfo('');
    
    if (!smiles || !canvasRef.current) {
      setError('No structure to display.');
      return;
    }

    if (!isSmilesDrawerLoaded) {
      setError('Molecular renderer is loading...');
      return;
    }
    
    try {
      const SmilesDrawer = window.SmilesDrawer;
      if (!SmilesDrawer) {
        setError('Molecule renderer not loaded.');
        setDebugInfo('SmilesDrawer not found in window object');
        return;
      }
      
      setDebugInfo(`SmilesDrawer loaded, parsing: ${smiles}`);
      
      // Clear previous drawing
      const ctx = canvasRef.current.getContext('2d');
      if (ctx) {
        ctx.clearRect(0, 0, width, height);
      }
      
      // Parse and draw the SMILES
      SmilesDrawer.parse(smiles, (tree: any) => {
        try {
          setDebugInfo(`Parsed successfully, drawing with mode: ${visualizationMode}`);
          const config = getDrawerConfig(visualizationMode);
          console.log('Drawing config:', config);
          
          // Force text rendering by ensuring proper font settings
          const drawer = new SmilesDrawer.Drawer({
            ...config,
            fontFamily: 'Arial, Helvetica, sans-serif',
            fontSizeLarge: 12,
            fontSizeSmall: 8
          });
          drawer.draw(tree, canvasRef.current, 'light', false);
          
          setDebugInfo(``);
        } catch (drawErr: any) {
          console.error('Drawing error:', drawErr);
          setError('Could not render structure.');
          setDebugInfo(`Drawing error: ${drawErr?.message || 'Unknown error'}`);
        }
      }, (err: any) => {
        console.error('Parsing error:', err);
        setError('Invalid SMILES string.');
        setDebugInfo(`Parsing error: ${err.message}`);
      });
    } catch (error) {
      console.error('General error:', error);
      setError('Could not render structure.');
      setDebugInfo(`General error: ${error}`);
    }
  }, [smiles, width, height, visualizationMode, isSmilesDrawerLoaded]);

  // Show loading state while SmilesDrawer is loading
  if (!isSmilesDrawerLoaded) {
    return (
      <div className={`molecule-canvas ${className} flex flex-col items-center justify-center`} style={{ minHeight: height, minWidth: width }}>
        <div className="text-center p-4">
          <div className="w-8 h-8 border-2 border-emerald-600 border-t-transparent rounded-full animate-spin mx-auto mb-2"></div>
          <p className="text-sm text-gray-600">Loading molecular renderer...</p>
        </div>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
      className={`molecule-canvas ${className} flex flex-col items-center justify-center relative`}
      style={{ minHeight: height, minWidth: width }}
    >
      {/* Controls */}
      <div className="absolute top-2 right-2 z-10">
        <button
          onClick={() => setShowControls(!showControls)}
          className="p-2 bg-white/80 backdrop-blur-sm rounded-lg border border-gray-200 hover:bg-white transition-colors"
          title="Visualization options"
        >
          <Settings className="w-4 h-4" />
        </button>
      </div>

      {/* Visualization Mode Selector */}
      {showControls && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="absolute top-12 right-2 z-10 bg-white rounded-lg border border-gray-200 shadow-lg p-3 min-w-[200px]"
        >
          <div className="text-sm font-medium mb-2">Visualization Mode</div>
          <div className="space-y-2">
            {[
              { key: 'traditional', label: 'Traditional', description: 'Classic chemical drawing style' },
              { key: 'detailed', label: 'Detailed', description: 'Show all atoms and bonds' },
              { key: 'compact', label: 'Compact', description: 'Show atoms, hide hydrogens' },
              { key: 'skeletal', label: 'Skeletal', description: 'Bond-line structure only' }
            ].map((mode) => (
              <button
                key={mode.key}
                onClick={() => {
                  setVisualizationMode(mode.key as VisualizationMode);
                  setShowControls(false);
                }}
                className={`w-full text-left p-2 rounded text-sm transition-colors ${
                  visualizationMode === mode.key
                    ? 'bg-blue-50 text-blue-700 border border-blue-200'
                    : 'hover:bg-gray-50'
                }`}
              >
                <div className="font-medium">{mode.label}</div>
                <div className="text-xs text-gray-500">{mode.description}</div>
              </button>
            ))}
          </div>
        </motion.div>
      )}

      {/* Canvas */}
      <canvas
        ref={canvasRef}
        width={width}
        height={height}
        className="w-full h-auto bg-white rounded-xl border border-gray-200 shadow"
        style={{ display: error ? 'none' : 'block' }}
      />
      
      {/* Molecular Formula Display */}
      {!error && smiles && (
        <div className="mt-2 p-2 bg-emerald-50 rounded-lg border border-emerald-200">
          <div className="text-center">
            <div className="text-xs font-medium text-emerald-700 mb-1">Molecular Formula</div>
            <div className="text-base font-mono font-bold text-emerald-800 bg-white px-3 py-1 rounded border">
              {calculateMolecularFormula(smiles)}
            </div>
          </div>
        </div>
      )}
      
      {/* Error Message */}
      {error && (
        <div className="text-center text-sm text-red-500 mt-4">{error}</div>
      )}

      {/* Debug Info */}
      {debugInfo && (
        <div className="text-center text-xs text-gray-400 mt-2">{debugInfo}</div>
      )}

      {/* Legend for Detailed and Traditional Modes */}
      {(visualizationMode === 'detailed' || visualizationMode === 'traditional') && !error && (
        <div className="mt-2 p-2 bg-gray-50 rounded-lg">
          <div className="text-xs font-medium text-gray-700 mb-1">Atom Colors:</div>
          <div className="flex flex-wrap gap-2 text-xs">
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-black"></div>
              <span>C</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-sky-500"></div>
              <span>N</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-red-500"></div>
              <span>O</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-yellow-400"></div>
              <span>S</span>
            </div>
            <div className="flex items-center gap-1">
              <div className="w-2 h-2 rounded-full bg-gray-400"></div>
              <span>H</span>
            </div>
          </div>
        </div>
      )}
    </motion.div>
  );
}; 
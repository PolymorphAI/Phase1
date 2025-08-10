import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { FileText, Atom, Box, Code, Search, Zap } from 'lucide-react';

export const ServicesPage = () => {
  const featured = [
    {
      id: 'self-decomposing',
      title: 'AI Self-Decomposing Polymer',
      description: 'Generate biodegradable polymers with domain triggers and novelty checks.',
      icon: <Zap className="w-8 h-8" />,
      color: 'from-emerald-500 to-teal-500',
      loginUrl: '/login-polymer',
      comingSoonNote: '',
    },
    {
      id: 'drug-discovery',
      title: 'Drug Discovery',
      description: 'Lead generation, property prediction, and synthesis planning.',
      icon: <Atom className="w-8 h-8" />,
      color: 'from-sky-500 to-teal-500',
      loginUrl: '/login-drug',
      comingSoonNote: 'Coming soon',
    },
  ];

  const tools = [
    {
      id: 'structure-naming',
      title: 'Structure → IUPAC Naming',
      description: 'Convert chemical structures to systematic IUPAC names instantly.',
      icon: <FileText className="w-8 h-8" />,
      color: 'from-emerald-500 to-teal-500',
      url: '/structure-naming',
      comingSoon: false,
    },
    {
      id: 'molecular-descriptors',
      title: 'Molecular Descriptors',
      description: 'Calculate 1800+ molecular properties and descriptors.',
      icon: <Atom className="w-8 h-8" />,
      color: 'from-sky-500 to-teal-500',
      url: '/molecular-descriptors',
      comingSoon: false,
    },
    {
      id: '3d-visualization',
      title: '3D Structure Viewer',
      description: 'Generate and visualize 3D molecular conformers.',
      icon: <Box className="w-8 h-8" />,
      color: 'from-green-500 to-emerald-500',
      url: '/structure-viewer',
      comingSoon: false,
    },
    {
      id: 'format-converter',
      title: 'Chemical Format Converter',
      description: 'Convert between SMILES, MOL, SDF, InChI, and more.',
      icon: <Code className="w-8 h-8" />,
      color: 'from-lime-500 to-emerald-500',
      url: '/format-converter',
      comingSoon: false,
    },
    {
      id: 'structure-search',
      title: 'Structure Search & Similarity',
      description: 'Find similar compounds with advanced similarity algorithms.',
      icon: <Search className="w-8 h-8" />,
      color: 'from-teal-500 to-sky-500',
      url: '/structure-search',
      comingSoon: false,
    },
  ];

  return (
    <div className="min-h-screen polymer-bg">
      <header className="border-b border-white/20 glass sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="text-2xl font-bold gradient-text">Our Services</div>
            <Link to="/" className="text-emerald-700 hover:text-emerald-900 font-medium">
              ← Back to Home
            </Link>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 lg:px-8 py-10">
        {/* Featured first */}
        <div className="mb-10">
          <h2 className="text-2xl font-bold mb-4">Featured</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {featured.map((svc, idx) => (
              <motion.div
                key={svc.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.05 }}
                className="bg-white/90 rounded-2xl border border-emerald-200 shadow-lg p-6 flex flex-col"
              >
                <div className={`w-16 h-16 rounded-xl bg-gradient-to-r ${svc.color} flex items-center justify-center text-white mb-5`}>
                  {svc.icon}
                </div>
                <h3 className="text-xl font-semibold mb-2">{svc.title}</h3>
                <p className="text-muted-foreground mb-6">{svc.description}</p>
                <div className="mt-auto flex items-center justify-between">
                  <Link
                    to={svc.loginUrl}
                    className="px-5 py-2 rounded-lg text-sm font-medium bg-emerald-600 text-white hover:bg-emerald-700"
                  >
                    Sign In
                  </Link>
                  {svc.comingSoonNote && (
                    <span className="text-xs px-2 py-1 rounded-full bg-gray-100 border border-gray-200 text-gray-700">
                      {svc.comingSoonNote}
                    </span>
                  )}
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Remaining tools */}
        <h2 className="text-2xl font-bold mb-4">All Tools</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {tools.map((svc, index) => (
            <motion.div
              key={svc.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.03 }}
              className={`bg-white/90 rounded-xl border ${svc.comingSoon ? 'border-gray-200' : 'border-emerald-200'} shadow-lg p-6`}
            >
              <div className={`w-14 h-14 rounded-lg bg-gradient-to-r ${svc.color} flex items-center justify-center text-white mb-5`}>
                {svc.icon}
              </div>
              <h3 className="text-xl font-semibold mb-2">{svc.title}</h3>
              <p className="text-muted-foreground mb-6">{svc.description}</p>
              {svc.comingSoon ? (
                <div className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700 border border-gray-200">
                  Coming soon
                </div>
              ) : (
                <Link
                  to={svc.url}
                  className="inline-flex items-center px-4 py-2 rounded-lg text-sm font-medium bg-emerald-600 text-white hover:bg-emerald-700"
                >
                  Open
                </Link>
              )}
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ServicesPage;
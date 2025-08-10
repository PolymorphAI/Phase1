import { motion } from 'framer-motion';
import { Link, useNavigate } from 'react-router-dom';
import { 
  Atom, 
  Search, 
  FileText, 
  Box, 
  Zap, 
  Shield, 
  ArrowRight,
  Play,
  Users,
  Code
} from 'lucide-react';

export const LandingPage = () => {
  const navigate = useNavigate();
  const products = [
    {
      id: 'self-decomposing',
      title: 'AI Self-Decomposing Polymer',
      description: 'Generate biodegradable polymers with domain triggers and novelty checks.',
      icon: <Zap className="w-8 h-8" />,
      color: 'from-emerald-500 to-teal-500',
      features: ['Domain triggers', 'Novelty analysis', 'Visualization'],
      url: '/login-polymer'
    },
    {
      id: 'drug-discovery',
      title: 'Drug Discovery',
      description: 'Lead generation, property prediction, and synthesis planning.',
      icon: <Atom className="w-8 h-8" />,
      color: 'from-sky-500 to-teal-500',
      features: ['QSAR', 'Docking (planned)', 'ADMET (planned)'],
      url: '/login-drug'
    },
    {
      id: 'structure-naming',
      title: 'Structure → IUPAC Naming',
      description: 'Convert chemical structures to systematic IUPAC names instantly. Perfect for polymer validation and documentation.',
      icon: <FileText className="w-8 h-8" />,
      color: 'from-emerald-500 to-teal-500',
      features: ['SMILES to IUPAC', 'MOL file support', 'Batch processing', 'Validation tools'],
      url: '/structure-naming'
    },
    {
      id: 'molecular-descriptors',
      title: 'Molecular Descriptors',
      description: 'Calculate 1800+ molecular properties and descriptors for drug discovery and materials science.',
      icon: <Atom className="w-8 h-8" />,
      color: 'from-sky-500 to-teal-500',
      features: ['1800+ descriptors', 'QSAR ready', 'Batch analysis', 'Export to CSV'],
      url: '/molecular-descriptors'
    },
    {
      id: '3d-visualization',
      title: '3D Structure Viewer',
      description: 'Generate and visualize 3D molecular conformers.',
      icon: <Box className="w-7 h-7" />,
      color: 'from-green-500 to-emerald-500',
      features: ['Conformer generation', 'Interactive viewer', 'Export options'],
      url: '/structure-viewer'
    },
    {
      id: 'format-converter',
      title: 'Chemical Format Converter',
      description: 'Convert between SMILES, MOL, SDF, InChI, and more.',
      icon: <Code className="w-7 h-7" />,
      color: 'from-lime-500 to-emerald-500',
      features: ['Batch convert', 'Validation', 'Multiple formats'],
      url: '/format-converter'
    },
    {
      id: 'structure-search',
      title: 'Structure Search & Similarity',
      description: 'Find similar compounds with advanced similarity algorithms.',
      icon: <Search className="w-7 h-7" />,
      color: 'from-teal-500 to-sky-500',
      features: ['Substructure', 'Similarity scoring', 'Fast indexing'],
      url: '#'
    },
  ];

  const openProduct = (url: string) => {
    if (url && url !== '#') {
      navigate(url);
    }
  };

  return (
    <div className="relative min-h-screen landing-soft-bg overflow-hidden">
      {/* Animated background layers */}
      <div className="absolute inset-0 animated-gradient" />
      <div className="absolute inset-0 grid-overlay opacity-40" />
      <div className="orb orb-emerald w-[420px] h-[420px] -top-24 -left-24" />
      <div className="orb orb-teal w-[360px] h-[360px] top-40 -right-20" />
      <div className="orb orb-sky w-[300px] h-[300px] bottom-0 left-1/3" />

      {/* Header */}
      <header className="glass-nav sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center space-x-4"
            >
              <div className="text-2xl font-bold bg-gradient-to-r from-emerald-400 to-teal-400 bg-clip-text text-transparent">
                PolyMorph AI
              </div>
            </motion.div>
            
            <motion.nav
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="hidden md:flex items-center space-x-8"
            >
              <a href="#features" className="text-gray-200/80 hover:text-white transition-colors">Features</a>
              <a href="#products" className="text-gray-200/80 hover:text-white transition-colors">Services</a>
              <a href="#about" className="text-gray-200/80 hover:text-white transition-colors">About</a>
              <Link 
                to="/services" 
                className="bg-gradient-to-r from-emerald-500 to-teal-500 text-white px-6 py-2 rounded-lg button-glow"
              >
                Sign In
              </Link>
            </motion.nav>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-24">
          <div className="text-center">
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-5xl md:text-7xl font-extrabold text-white mb-6 leading-tight"
            >
              <span className="shimmer-text">AI-Powered</span>
              <br />
              Cheminformatics Platform
            </motion.h1>
            
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="text-xl text-gray-200/80 mb-10 max-w-3xl mx-auto"
            >
              Revolutionizing chemical research with cutting-edge AI tools for structure analysis, 
              property prediction, and molecular design. Built for researchers, chemists, and innovators.
            </motion.p>
            
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="flex flex-col sm:flex-row gap-4 justify-center"
            >
              <a
                href="#products"
                className="bg-gradient-to-r from-emerald-500 to-teal-500 text-white px-8 py-4 rounded-xl text-lg font-semibold button-glow flex items-center justify-center space-x-2"
              >
                <Play className="w-5 h-5" />
                <span>Get Started</span>
              </a>
              <button className="px-8 py-4 rounded-xl text-lg font-semibold border border-white/20 text-white/90 hover:bg-white/10 transition-all">
                Watch Demo
              </button>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-10">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {[{v:'5+',l:'AI Tools'},{v:'1800+',l:'Molecular Descriptors'},{v:'99.9%',l:'Accuracy'},{v:'24/7',l:'Availability'}].map((s,i)=> (
              <motion.div key={i} initial={{ opacity: 0, y: 15 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} className="text-center bg-white/5 border border-white/10 rounded-xl p-6">
                <div className="text-3xl font-bold text-white mb-1">{s.v}</div>
                <div className="text-gray-300">{s.l}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Products Section */}
      <section id="products" className="py-20">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl font-bold text-white mb-4">Our Services</h2>
            <p className="text-xl text-gray-200/80 max-w-2xl mx-auto">
              Explore free tools and premium AI services for chemical research
            </p>
          </motion.div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {products.map((product, index) => (
              <motion.div
                key={product.id}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.08 }}
                className="bg-white/8 backdrop-blur-sm border border-white/10 rounded-2xl p-5 hover:bg-white/10 transition-all duration-300 cursor-pointer group card-hover"
                onClick={() => openProduct(product.url)}
              >
                <div className={`w-14 h-14 rounded-xl bg-gradient-to-r ${product.color} flex items-center justify-center text-white mb-5 group-hover:scale-110 transition-transform duration-300`}>
                  {product.icon}
                </div>
                
                <h3 className="text-lg font-semibold text-white mb-2">{product.title}</h3>
                <p className="text-gray-300 mb-4 text-sm">{product.description}</p>
                
                <div className="grid grid-cols-1 gap-1.5 mb-5">
                  {product.features.map((feature, idx) => (
                    <div key={idx} className="flex items-center space-x-2">
                      <div className="w-1.5 h-1.5 bg-emerald-400 rounded-full"></div>
                      <span className="text-xs text-gray-200/90">{feature}</span>
                    </div>
                  ))}
                </div>
                
                <div className="flex items-center text-emerald-300 group-hover:text-emerald-200 transition-colors">
                  <span className="text-xs font-medium">{product.url === '#' ? 'Coming Soon' : 'Launch Tool'}</span>
                  <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl font-bold text-white mb-4">Why Choose PolyMorph AI?</h2>
            <p className="text-xl text-gray-200/80 max-w-2xl mx-auto">
              Built by researchers, for researchers. Enterprise-grade tools with startup simplicity.
            </p>
          </motion.div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} className="text-center bg-white/5 border border-white/10 rounded-xl p-8">
              <div className="w-16 h-16 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-xl flex items-center justify-center mx-auto mb-6">
                <Zap className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-white mb-3">Lightning Fast</h3>
              <p className="text-gray-300">Process thousands of molecules in seconds with our optimized AI algorithms</p>
            </motion.div>
            <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="text-center bg-white/5 border border-white/10 rounded-xl p-8">
              <div className="w-16 h-16 bg-gradient-to-r from-sky-500 to-teal-500 rounded-xl flex items-center justify-center mx-auto mb-6">
                <Shield className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-white mb-3">Enterprise Security</h3>
              <p className="text-gray-300">Bank-level encryption and compliance with industry standards</p>
            </motion.div>
            <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="text-center bg-white/5 border border-white/10 rounded-xl p-8">
              <div className="w-16 h-16 bg-gradient-to-r from-green-500 to-emerald-500 rounded-xl flex items-center justify-center mx-auto mb-6">
                <Users className="w-8 h-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-white mb-3">Team Collaboration</h3>
              <p className="text-gray-300">Share results, collaborate on projects, and manage team access</p>
            </motion.div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20">
        <div className="max-w-4xl mx-auto px-6 lg:px-8 text-center">
          <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }}>
            <h2 className="text-4xl font-bold text-white mb-6">
              Ready to Transform Your Research?
            </h2>
            <p className="text-xl text-gray-200/80 mb-8">
              Join thousands of researchers already using PolyMorph AI to accelerate their discoveries
            </p>
            <Link
              to="/login"
              className="bg-gradient-to-r from-emerald-500 to-teal-500 text-white px-8 py-4 rounded-xl text-lg font-semibold button-glow inline-flex items-center space-x-2"
            >
              <span>Start Free Trial</span>
              <ArrowRight className="w-5 h-5" />
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/10 py-12 relative z-10">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div>
              <div className="text-2xl font-bold bg-gradient-to-r from-emerald-400 to-teal-400 bg-clip-text text-transparent mb-4">
                PolyMorph AI
              </div>
              <p className="text-gray-300">
                Revolutionizing chemical research with AI-powered cheminformatics tools.
              </p>
            </div>
            
            <div>
              <h3 className="text-white font-semibold mb-4">Products</h3>
              <ul className="space-y-2 text-gray-300">
                <li><a href="#" className="hover:text-white transition-colors">Structure Naming</a></li>
                <li><a href="#" className="hover:text-white transition-colors">Molecular Descriptors</a></li>
                <li><a href="#" className="hover:text-white transition-colors">3D Visualization</a></li>
                <li><a href="#" className="hover:text-white transition-colors">Format Converter</a></li>
              </ul>
            </div>
            
            <div>
              <h3 className="text-white font-semibold mb-4">Company</h3>
              <ul className="space-y-2 text-gray-300">
                <li><a href="#" className="hover:text-white transition-colors">About</a></li>
                <li><a href="#" className="hover:text-white transition-colors">Careers</a></li>
                <li><a href="#" className="hover:text-white transition-colors">Contact</a></li>
                <li><a href="#" className="hover:text-white transition-colors">Blog</a></li>
              </ul>
            </div>
            
            <div>
              <h3 className="text-white font-semibold mb-4">Support</h3>
              <ul className="space-y-2 text-gray-300">
                <li><a href="#" className="hover:text-white transition-colors">Documentation</a></li>
                <li><a href="#" className="hover:text-white transition-colors">API Reference</a></li>
                <li><a href="#" className="hover:text-white transition-colors">Help Center</a></li>
                <li><a href="#" className="hover:text-white transition-colors">Status</a></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-white/10 mt-8 pt-8 text-center text-gray-300">
            <p>&copy; 2024 PolyMorph AI. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
};
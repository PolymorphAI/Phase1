import { motion } from 'framer-motion';
import { FlaskRound as Flask, Lock } from 'lucide-react';

export const DrugDiscoveryPage = () => {
  return (
    <div className="min-h-screen polymer-bg flex items-center justify-center px-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-xl w-full text-center card p-10"
      >
        <div className="mx-auto w-16 h-16 bg-gradient-to-r from-emerald-500 to-teal-500 rounded-2xl flex items-center justify-center mb-6">
          <Flask className="w-8 h-8 text-white" />
        </div>
        <h1 className="text-3xl font-bold mb-2">Drug Discovery</h1>
        <p className="text-muted-foreground mb-6">Advanced AI workflows for lead generation, property prediction, and synthesis planning.</p>
        <div className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-gray-100 text-gray-800 border border-gray-200 mb-6">
          <Lock className="w-4 h-4 mr-2" />
          Coming Soon
        </div>
        <p className="text-sm text-gray-600">We’re building this module. Stay tuned for updates!</p>
      </motion.div>
    </div>
  );
};

export default DrugDiscoveryPage; 
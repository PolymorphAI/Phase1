import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from '@/hooks/useAuth';
import { LandingPage } from '@/pages/LandingPage';
import { LoginPage } from '@/pages/LoginPage';
import { DashboardPage } from '@/pages/DashboardPage';
import { StructureNamingPage } from '@/pages/StructureNamingPage';
import { MolecularDescriptorsPage } from '@/pages/MolecularDescriptorsPage';
import { StructureViewerPage } from '@/pages/StructureViewerPage';
import { FormatConverterPage } from '@/pages/FormatConverterPage';
import { StructureSearchPage } from '@/pages/StructureSearchPage';
import { LoadingSpinner } from '@/components/LoadingSpinner';
import { Component, ReactNode } from 'react';
import { ServicesPage } from '@/pages/ServicesPage';
import { DrugDiscoveryPage } from '@/pages/DrugDiscoveryPage';
import { LoginPolymerPage } from '@/pages/LoginPolymerPage';
import { LoginDrugDiscoveryPage } from '@/pages/LoginDrugDiscoveryPage';

// Error Boundary Component
class ErrorBoundary extends Component<
  { children: ReactNode },
  { hasError: boolean; error?: Error }
> {
  constructor(props: { children: ReactNode }) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: any) {
    console.error('Error caught by boundary:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50">
          <div className="text-center p-8">
            <h1 className="text-2xl font-bold text-red-600 mb-4">Something went wrong</h1>
            <p className="text-gray-600 mb-4">The application encountered an error. Please refresh the page.</p>
            <button
              onClick={() => window.location.reload()}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Refresh Page
            </button>
            {this.state.error && (
              <details className="mt-4 text-left">
                <summary className="cursor-pointer text-sm text-gray-500">Error Details</summary>
                <pre className="mt-2 p-2 bg-gray-100 rounded text-xs overflow-auto">
                  {this.state.error.toString()}
                </pre>
              </details>
            )}
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    return <LoadingSpinner />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
};

const AppRoutes = () => {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/login-polymer" element={<LoginPolymerPage />} />
      <Route path="/login-drug" element={<LoginDrugDiscoveryPage />} />
      <Route 
        path="/dashboard" 
        element={
          <ProtectedRoute>
            <DashboardPage />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/services" 
        element={<ServicesPage />} 
      />
      <Route 
        path="/drug-discovery" 
        element={
          <ProtectedRoute>
            <DrugDiscoveryPage />
          </ProtectedRoute>
        } 
      />
      <Route path="/structure-naming" element={<StructureNamingPage />} />
      <Route path="/molecular-descriptors" element={<MolecularDescriptorsPage />} />
      <Route path="/structure-viewer" element={<StructureViewerPage />} />
      <Route path="/format-converter" element={<FormatConverterPage />} />
      <Route path="/structure-search" element={<StructureSearchPage />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
};

const App = () => {
  return (
    <ErrorBoundary>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </ErrorBoundary>
  );
};

export default App;
import { useState, useEffect, createContext, useContext } from 'react';
import { User } from '@/types';
import { authAPI } from '@/utils/api';
import toast from 'react-hot-toast';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  // Hardcoded credentials for demo
  const VALID_CREDENTIALS = {
    email: 'ayushjssahu@gmail.com',
    password: 'BENZENE'
  };

  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('authToken');
      const userData = localStorage.getItem('user');
      
      if (token && userData) {
        try {
          // For demo purposes, we'll use the stored user data
          const user = JSON.parse(userData);
          setUser(user);
        } catch (error) {
          localStorage.removeItem('authToken');
          localStorage.removeItem('user');
        }
      }
      setLoading(false);
    };

    initAuth();
  }, []);

  const login = async (username: string, password: string) => {
    try {
      // Check against hardcoded credentials
      if (username === VALID_CREDENTIALS.email && password === VALID_CREDENTIALS.password) {
        const userData: User = {
          id: '1',
          username: 'ayushjssahu',
          email: VALID_CREDENTIALS.email,
          createdAt: new Date().toISOString()
        };
        
        const token = 'demo-token-' + Date.now();
        
        localStorage.setItem('authToken', token);
        localStorage.setItem('user', JSON.stringify(userData));
        setUser(userData);
        
        toast.success('Successfully logged in!');
      } else {
        throw new Error('Invalid credentials');
      }
    } catch (error: any) {
      toast.error('Invalid email or password. Please use: ayushjssahu@gmail.com / BENZENE');
      throw error;
    }
  };

  const register = async (username: string, email: string, password: string) => {
    try {
      // For demo purposes, we'll allow registration with the specified credentials
      if (email === VALID_CREDENTIALS.email && password === VALID_CREDENTIALS.password) {
        const userData: User = {
          id: '1',
          username: username || 'ayushjssahu',
          email: email,
          createdAt: new Date().toISOString()
        };
        
        const token = 'demo-token-' + Date.now();
        
        localStorage.setItem('authToken', token);
        localStorage.setItem('user', JSON.stringify(userData));
        setUser(userData);
        
        toast.success('Account created successfully!');
      } else {
        throw new Error('Invalid credentials for registration');
      }
    } catch (error: any) {
      toast.error('Registration failed. Please use: ayushjssahu@gmail.com / BENZENE');
      throw error;
    }
  };

  const logout = async () => {
    try {
      // For demo purposes, we'll just clear local storage
      localStorage.removeItem('authToken');
      localStorage.removeItem('user');
      setUser(null);
      toast.success('Logged out successfully');
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const value: AuthContextType = {
    user,
    loading,
    login,
    register,
    logout,
    isAuthenticated: !!user,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}; 
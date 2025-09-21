/**
 * Register form component with reusable UI components
 */

import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { Mail, Lock, User, UserPlus } from 'lucide-react';

// Import reusable UI components
import Input from '../ui/Input';
import Button from '../ui/Button';
import Card, { CardSection } from '../ui/Card';

interface RegisterCredentials {
  name: string;
  email: string;
  password: string;
  confirmPassword: string;
}

export const RegisterForm: React.FC = () => {
  const navigate = useNavigate();
  const { register, isLoading, error, clearError } = useAuthStore();
  
  const [credentials, setCredentials] = useState<RegisterCredentials>({
    name: '',
    email: '',
    password: '',
    confirmPassword: ''
  });
  
  const [validationErrors, setValidationErrors] = useState<Record<string, string>>({});
  const [agreedToTerms, setAgreedToTerms] = useState(false);

  const validateForm = (): boolean => {
    const errors: Record<string, string> = {};
    
    if (!credentials.name) {
      errors.name = 'Name is required';
    } else if (credentials.name.length < 2) {
      errors.name = 'Name must be at least 2 characters';
    }
    
    if (!credentials.email) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(credentials.email)) {
      errors.email = 'Email is invalid';
    }
    
    if (!credentials.password) {
      errors.password = 'Password is required';
    } else if (credentials.password.length < 6) {
      errors.password = 'Password must be at least 6 characters';
    }
    
    if (!credentials.confirmPassword) {
      errors.confirmPassword = 'Please confirm your password';
    } else if (credentials.password !== credentials.confirmPassword) {
      errors.confirmPassword = 'Passwords do not match';
    }

    if (!agreedToTerms) {
      errors.terms = 'You must agree to the terms and conditions';
    }
    
    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }
    
    try {
      await register({
        name: credentials.name,
        email: credentials.email,
        password: credentials.password
      });
      navigate('/chat');
    } catch (error) {
      // Error is handled by the store
    }
  };

  const handleInputChange = (field: keyof RegisterCredentials) => (
    e: React.ChangeEvent<HTMLInputElement>
  ) => {
    const value = e.target.value;
    setCredentials(prev => ({ ...prev, [field]: value }));
    
    // Clear validation error for this field
    if (validationErrors[field]) {
      setValidationErrors(prev => ({ ...prev, [field]: '' }));
    }
    
    // Clear auth error when user starts typing
    if (error) {
      clearError();
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-900 px-4 py-12">
      <div className="max-w-md w-full">
        <div className="text-center mb-8">
          <h2 className="text-3xl font-extrabold text-white">
            Create your account
          </h2>
          <p className="mt-2 text-sm text-gray-400">
            Or{' '}
            <Link
              to="/login"
              className="font-medium text-blue-500 hover:text-blue-400 transition-colors"
            >
              sign in to your existing account
            </Link>
          </p>
        </div>
        
        <Card variant="elevated">
          <CardSection className="p-8">
            <form className="space-y-6" onSubmit={handleSubmit}>
              <Input
                label="Full Name"
                type="text"
                name="name"
                id="name"
                autoComplete="name"
                placeholder="Enter your full name"
                value={credentials.name}
                onChange={handleInputChange('name')}
                error={validationErrors.name}
                leftIcon={<User size={20} />}
                required
                fullWidth
              />

              <Input
                label="Email Address"
                type="email"
                name="email"
                id="email"
                autoComplete="email"
                placeholder="Enter your email"
                value={credentials.email}
                onChange={handleInputChange('email')}
                error={validationErrors.email}
                leftIcon={<Mail size={20} />}
                required
                fullWidth
              />
              
              <Input
                label="Password"
                type="password"
                name="password"
                id="password"
                autoComplete="new-password"
                placeholder="Create a password"
                value={credentials.password}
                onChange={handleInputChange('password')}
                error={validationErrors.password}
                leftIcon={<Lock size={20} />}
                hint="Must be at least 6 characters"
                required
                fullWidth
              />

              <Input
                label="Confirm Password"
                type="password"
                name="confirmPassword"
                id="confirmPassword"
                autoComplete="new-password"
                placeholder="Confirm your password"
                value={credentials.confirmPassword}
                onChange={handleInputChange('confirmPassword')}
                error={validationErrors.confirmPassword}
                leftIcon={<Lock size={20} />}
                required
                fullWidth
              />

              {error && (
                <Card variant="default" className="bg-red-900/20 border-red-800">
                  <CardSection className="p-4">
                    <h3 className="text-sm font-medium text-red-300 mb-1">
                      Registration failed
                    </h3>
                    <p className="text-sm text-red-200">{error}</p>
                  </CardSection>
                </Card>
              )}

              <div className="space-y-4">
                <div className="flex items-start">
                  <input
                    id="agree-terms"
                    name="agree-terms"
                    type="checkbox"
                    checked={agreedToTerms}
                    onChange={(e) => {
                      setAgreedToTerms(e.target.checked);
                      if (validationErrors.terms) {
                        setValidationErrors(prev => ({ ...prev, terms: '' }));
                      }
                    }}
                    className="h-4 w-4 mt-1 text-blue-600 focus:ring-blue-500 border-gray-700 bg-gray-800 rounded"
                  />
                  <label htmlFor="agree-terms" className="ml-2 block text-sm text-gray-300">
                    I agree to the{' '}
                    <Link 
                      to="/terms" 
                      className="text-blue-500 hover:text-blue-400 transition-colors"
                    >
                      Terms of Service
                    </Link>{' '}
                    and{' '}
                    <Link 
                      to="/privacy" 
                      className="text-blue-500 hover:text-blue-400 transition-colors"
                    >
                      Privacy Policy
                    </Link>
                  </label>
                </div>
                {validationErrors.terms && (
                  <p className="text-sm text-red-500">{validationErrors.terms}</p>
                )}
              </div>

              <Button
                type="submit"
                variant="primary"
                size="lg"
                fullWidth
                isLoading={isLoading}
                disabled={isLoading || !agreedToTerms}
                leftIcon={!isLoading ? <UserPlus size={20} /> : undefined}
              >
                {isLoading ? 'Creating account...' : 'Create Account'}
              </Button>

              <div className="relative">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-gray-700" />
                </div>
                <div className="relative flex justify-center text-sm">
                  <span className="px-2 bg-gray-800 text-gray-400">Or sign up with</span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <Button
                  type="button"
                  variant="outline"
                  size="md"
                  fullWidth
                  onClick={() => console.log('Google signup')}
                >
                  <svg className="w-5 h-5" viewBox="0 0 24 24">
                    <path
                      fill="currentColor"
                      d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                    />
                    <path
                      fill="currentColor"
                      d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                    />
                    <path
                      fill="currentColor"
                      d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
                    />
                    <path
                      fill="currentColor"
                      d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
                    />
                  </svg>
                  <span className="ml-2">Google</span>
                </Button>
                
                <Button
                  type="button"
                  variant="outline"
                  size="md"
                  fullWidth
                  onClick={() => console.log('GitHub signup')}
                >
                  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path
                      fillRule="evenodd"
                      d="M10 0C4.477 0 0 4.484 0 10.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0110 4.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.203 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.942.359.31.678.921.678 1.856 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0020 10.017C20 4.484 15.522 0 10 0z"
                      clipRule="evenodd"
                    />
                  </svg>
                  <span className="ml-2">GitHub</span>
                </Button>
              </div>
            </form>
          </CardSection>
        </Card>
      </div>
    </div>
  );
};

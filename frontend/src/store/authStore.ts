/**
 * Authentication store using Zustand
 */

import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import axios from 'axios';
import { User, AuthResponse, LoginCredentials } from '../types';
import { toast } from 'react-hot-toast';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;

  // Actions
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (credentials: LoginCredentials & { name: string }) => Promise<void>;
  logout: () => void;
  refreshToken: () => Promise<void>;
  checkAuth: () => Promise<void>;
  clearError: () => void;
}

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      login: async (credentials: LoginCredentials) => {
        set({ isLoading: true, error: null });
        try {
          const response = await axios.post<AuthResponse>(
            `${API_BASE_URL}/api/v1/auth/login`,
            {
              email: credentials.email,
              password: credentials.password
            }
          );

          const { access_token, user } = response.data;
          
          // Store token in localStorage for axios interceptor
          localStorage.setItem('access_token', access_token);
          
          set({
            user,
            token: access_token,
            isAuthenticated: true,
            isLoading: false,
            error: null
          });

          // Configure axios default header
          axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

          toast.success('Login successful!');
        } catch (error: any) {
          const errorMessage = error.response?.data?.detail || 'Login failed';
          set({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
            error: errorMessage
          });
          toast.error(errorMessage);
          throw error;
        }
      },

      register: async (credentials) => {
        set({ isLoading: true, error: null });
        try {
          await axios.post(
            `${API_BASE_URL}/api/v1/auth/register`,
            {
              email: credentials.email,
              password: credentials.password,
              name: credentials.name
            }
          );

          toast.success('Registration successful! Please login.');
          
          // Auto-login after registration
          await get().login({
            email: credentials.email,
            password: credentials.password
          });
        } catch (error: any) {
          const errorMessage = error.response?.data?.detail || 'Registration failed';
          set({
            isLoading: false,
            error: errorMessage
          });
          toast.error(errorMessage);
          throw error;
        }
      },

      logout: () => {
        // Clear token from localStorage
        localStorage.removeItem('access_token');
        
        // Clear axios default header
        delete axios.defaults.headers.common['Authorization'];
        
        set({
          user: null,
          token: null,
          isAuthenticated: false,
          error: null
        });

        toast.success('Logged out successfully');
      },

      refreshToken: async () => {
        const currentToken = get().token;
        if (!currentToken) {
          throw new Error('No token to refresh');
        }

        try {
          const response = await axios.post<AuthResponse>(
            `${API_BASE_URL}/api/v1/auth/refresh`,
            {},
            {
              headers: {
                Authorization: `Bearer ${currentToken}`
              }
            }
          );

          const { access_token, user } = response.data;
          
          localStorage.setItem('access_token', access_token);
          axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
          
          set({
            user,
            token: access_token,
            isAuthenticated: true,
            error: null
          });
        } catch (error) {
          // If refresh fails, logout user
          get().logout();
          throw error;
        }
      },

      checkAuth: async () => {
        const token = localStorage.getItem('access_token');
        
        if (!token) {
          set({ isAuthenticated: false, user: null, token: null });
          return;
        }

        set({ isLoading: true });
        
        try {
          // Verify token with backend
          const response = await axios.get<{ user: User }>(
            `${API_BASE_URL}/api/v1/auth/me`,
            {
              headers: {
                Authorization: `Bearer ${token}`
              }
            }
          );

          // Set axios default header
          axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;

          set({
            user: response.data.user,
            token,
            isAuthenticated: true,
            isLoading: false,
            error: null
          });
        } catch (error) {
          // Token is invalid or expired
          localStorage.removeItem('access_token');
          delete axios.defaults.headers.common['Authorization'];
          
          set({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
            error: null
          });
        }
      },

      clearError: () => {
        set({ error: null });
      }
    }),
    {
      name: 'auth-storage',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated
      })
    }
  )
);

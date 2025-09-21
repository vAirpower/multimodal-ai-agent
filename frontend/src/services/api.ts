import axios, { AxiosInstance, AxiosError } from 'axios';
import { useAuthStore } from '@/store/authStore';
import toast from 'react-hot-toast';
import type {
  User,
  LoginCredentials,
  RegisterData,
  AuthResponse,
  ChatMessage,
  Conversation,
  Document,
  Memory,
  Tool,
  DashboardStats,
  APIResponse
} from '@/types';

class APIService {
  private api: AxiosInstance;
  
  constructor() {
    this.api = axios.create({
      baseURL: '/api',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.api.interceptors.request.use(
      (config) => {
        const token = useAuthStore.getState().token;
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor to handle errors
    this.api.interceptors.response.use(
      (response) => response,
      async (error: AxiosError<any>) => {
        if (error.response?.status === 401) {
          // Token expired or invalid
          useAuthStore.getState().logout();
          toast.error('Session expired. Please login again.');
        } else if (error.response?.status === 403) {
          toast.error('You do not have permission to perform this action.');
        } else if (error.response?.status === 404) {
          toast.error('Resource not found.');
        } else if (error.response?.status === 500) {
          toast.error('Server error. Please try again later.');
        } else if (error.code === 'ECONNABORTED') {
          toast.error('Request timeout. Please check your connection.');
        } else {
          toast.error(error.response?.data?.detail || 'An error occurred.');
        }
        return Promise.reject(error);
      }
    );
  }

  // Authentication endpoints
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await this.api.post<AuthResponse>('/auth/login', credentials);
    return response.data;
  }

  async register(data: RegisterData): Promise<AuthResponse> {
    const response = await this.api.post<AuthResponse>('/auth/register', data);
    return response.data;
  }

  async logout(): Promise<void> {
    await this.api.post('/auth/logout');
  }

  async refreshToken(refreshToken: string): Promise<AuthResponse> {
    const response = await this.api.post<AuthResponse>('/auth/refresh', { refresh_token: refreshToken });
    return response.data;
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.api.get<User>('/auth/me');
    return response.data;
  }

  // Chat endpoints
  async getConversations(): Promise<Conversation[]> {
    const response = await this.api.get<Conversation[]>('/chat/conversations');
    return response.data;
  }

  async getConversation(id: string): Promise<Conversation> {
    const response = await this.api.get<Conversation>(`/chat/conversations/${id}`);
    return response.data;
  }

  async createConversation(title?: string): Promise<Conversation> {
    const response = await this.api.post<Conversation>('/chat/conversations', { title });
    return response.data;
  }

  async deleteConversation(id: string): Promise<void> {
    await this.api.delete(`/chat/conversations/${id}`);
  }

  async getMessages(conversationId: string): Promise<ChatMessage[]> {
    const response = await this.api.get<ChatMessage[]>(`/chat/conversations/${conversationId}/messages`);
    return response.data;
  }

  async sendMessage(conversationId: string, content: string, attachments?: string[]): Promise<ChatMessage> {
    const response = await this.api.post<ChatMessage>(`/chat/conversations/${conversationId}/messages`, {
      content,
      attachments
    });
    return response.data;
  }

  // Document endpoints
  async getDocuments(): Promise<Document[]> {
    const response = await this.api.get<{documents: Document[], total: number}>('/v1/documents/list');
    return response.data.documents;
  }

  async uploadDocument(file: File, metadata?: any): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    if (metadata) {
      formData.append('metadata', JSON.stringify(metadata));
    }

    const response = await this.api.post('/v1/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  async getDocumentStatus(id: string): Promise<any> {
    const response = await this.api.get(`/v1/documents/status/${id}`);
    return response.data;
  }

  async deleteDocument(id: string): Promise<void> {
    await this.api.delete(`/v1/documents/${id}`);
  }

  async downloadDocument(id: string): Promise<Blob> {
    const response = await this.api.get(`/v1/documents/${id}/download`, {
      responseType: 'blob',
    });
    return response.data;
  }

  // Memory endpoints
  async getMemories(type?: string): Promise<Memory[]> {
    const params = type ? { type } : {};
    const response = await this.api.get<Memory[]>('/memory', { params });
    return response.data;
  }

  async createMemory(data: Partial<Memory>): Promise<Memory> {
    const response = await this.api.post<Memory>('/memory', data);
    return response.data;
  }

  async updateMemory(id: string, data: Partial<Memory>): Promise<Memory> {
    const response = await this.api.put<Memory>(`/memory/${id}`, data);
    return response.data;
  }

  async deleteMemory(id: string): Promise<void> {
    await this.api.delete(`/memory/${id}`);
  }

  async searchMemories(query: string): Promise<Memory[]> {
    const response = await this.api.get<Memory[]>('/memory/search', {
      params: { q: query }
    });
    return response.data;
  }

  // Tool endpoints
  async getTools(): Promise<Tool[]> {
    const response = await this.api.get<Tool[]>('/tools');
    return response.data;
  }

  async getTool(id: string): Promise<Tool> {
    const response = await this.api.get<Tool>(`/tools/${id}`);
    return response.data;
  }

  async executeTool(toolId: string, params: any): Promise<any> {
    const response = await this.api.post(`/tools/${toolId}/execute`, params);
    return response.data;
  }

  async updateToolConfig(id: string, config: any): Promise<Tool> {
    const response = await this.api.put<Tool>(`/tools/${id}/config`, config);
    return response.data;
  }

  // Dashboard/Analytics endpoints
  async getDashboardStats(): Promise<DashboardStats> {
    const response = await this.api.get<DashboardStats>('/dashboard/stats');
    return response.data;
  }

  async getActivity(limit = 50): Promise<any[]> {
    const response = await this.api.get('/activity', {
      params: { limit }
    });
    return response.data;
  }

  // Agent endpoints
  async configureAgent(config: any): Promise<any> {
    const response = await this.api.post('/agent/configure', config);
    return response.data;
  }

  async getAgentConfig(): Promise<any> {
    const response = await this.api.get('/agent/config');
    return response.data;
  }

  async testAgent(input: string): Promise<any> {
    const response = await this.api.post('/agent/test', { input });
    return response.data;
  }

  // Model selection endpoints
  async getCurrentModel(): Promise<any> {
    const response = await this.api.get('/agent/model/current');
    return response.data;
  }

  async selectModel(model: string): Promise<any> {
    const response = await this.api.post('/agent/model/select', { model });
    return response.data;
  }

  // Settings endpoints
  async getSettings(): Promise<any> {
    const response = await this.api.get('/settings');
    return response.data;
  }

  async updateSettings(settings: any): Promise<any> {
    const response = await this.api.put('/settings', settings);
    return response.data;
  }

  // Health check
  async healthCheck(): Promise<boolean> {
    try {
      await this.api.get('/health');
      return true;
    } catch {
      return false;
    }
  }
}

// Export singleton instance
export const apiService = new APIService();

// Export for use in components
export default apiService;

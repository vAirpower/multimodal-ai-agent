# SUPER PROMPT: Complete Multimodal AI Agent Project to 100%

## CRITICAL PROJECT INFORMATION

**Project Location**: `/Users/abluhm/AI_Projects/multimodal-ai-agent`
**Python Version**: 3.12
**Virtual Environment**: `venv` (already created)
**Current Completion**: 70%
**Remaining Work**: Frontend, WebSocket Integration, Testing, Deployment

## PROJECT OVERVIEW

You are building a **Multimodal AI Agent** - an advanced AI system that can:
1. Process multiple document formats (PDF, Word, Excel, images)
2. Maintain long-term memory using vector and graph databases
3. Execute tools and reason about tasks
4. Provide real-time interaction through WebSocket
5. Swap between different LLM providers (Anthropic, OpenAI)

## CURRENT PROJECT STATE

### ✅ COMPLETED COMPONENTS (DO NOT RECREATE)

#### Phase 1: Foundation (100% Complete)
- Virtual environment at `/Users/abluhm/AI_Projects/multimodal-ai-agent/venv`
- All Python dependencies installed
- Git repository initialized
- Scripts located at `/Users/abluhm/AI_Projects/multimodal-ai-agent/scripts/`

#### Phase 2: Core Implementation (100% Complete)
**Database Layer**:
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/database/chromadb_manager.py` - Vector database
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/database/neo4j_manager.py` - Graph database

**LLM Providers**:
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/llm/base_provider.py` - Abstract base
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/llm/anthropic_provider.py` - Claude integration
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/llm/openai_provider.py` - GPT integration
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/llm/provider_manager.py` - Provider management

**Document Processing**:
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/ingestion/document_parser.py` - Multi-format parser
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/ingestion/ingestion_manager.py` - Ingestion pipeline

**Memory System**:
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/memory/mem0_manager.py` - Long-term memory

#### Phase 4.1: Agent Framework (100% Complete)
**Agent System**:
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/agents/base_agent.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/agents/multimodal_agent.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/agents/agent_executor.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/agents/prompt_manager.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/agents/context_manager.py`

**Tools**:
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/tools/base_tool.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/tools/search_tool.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/tools/memory_tool.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/tools/calculator_tool.py`
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/tools/web_search_tool.py`

#### Phase 4.2: FastAPI Backend (95% Complete)
**API Layer**:
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/api/app.py` - Main FastAPI app
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/api/models.py` - Pydantic models
- `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/api/middleware.py` - Authentication & middleware

**Routes** (all in `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/api/routes/`):
- `agent.py` - Agent endpoints
- `chat.py` - Chat endpoints
- `document.py` - Document management
- `memory.py` - Memory operations
- `tool.py` - Tool execution
- `auth.py` - Authentication
- `websocket.py` - WebSocket endpoint

### ❌ REMAINING WORK (30%)

## PHASE 5.1: REACT FRONTEND IMPLEMENTATION

### STEP 1: Create Frontend Project

```bash
# Navigate to project root
cd /Users/abluhm/AI_Projects/multimodal-ai-agent

# Create React app with Vite and TypeScript
npm create vite@latest frontend -- --template react-ts

# Navigate to frontend directory
cd frontend
```

### STEP 2: Install ALL Dependencies

```bash
# Core dependencies
npm install axios@1.6.8 \
  react-router-dom@6.23.1 \
  @tanstack/react-query@5.40.1 \
  socket.io-client@4.7.1 \
  zustand@4.5.2

# UI components and styling
npm install @radix-ui/react-dialog@1.0.5 \
  @radix-ui/react-dropdown-menu@2.0.6 \
  @radix-ui/react-label@2.0.2 \
  @radix-ui/react-slot@1.0.2 \
  @radix-ui/react-tabs@1.0.4 \
  @radix-ui/react-tooltip@1.0.7 \
  class-variance-authority@0.7.0 \
  clsx@2.1.1 \
  tailwind-merge@2.3.0 \
  lucide-react@0.379.0

# Markdown and code highlighting
npm install react-markdown@9.0.1 \
  remark-gfm@4.0.0 \
  react-syntax-highlighter@15.5.0 \
  @types/react-syntax-highlighter@15.5.13

# Form handling
npm install react-hook-form@7.51.5 \
  @hookform/resolvers@3.4.2 \
  zod@3.23.8

# Dev dependencies
npm install -D tailwindcss@3.4.3 \
  postcss@8.4.38 \
  autoprefixer@10.4.19 \
  @types/node@20.12.12 \
  @types/react@18.3.3 \
  @types/react-dom@18.3.0 \
  @vitejs/plugin-react@4.3.0 \
  vite@5.2.11
```

### STEP 3: Configure Tailwind CSS

```bash
# Initialize Tailwind
npx tailwindcss init -p
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/tailwind.config.js`:
```javascript
/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: [
    './pages/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './app/**/*.{ts,tsx}',
    './src/**/*.{ts,tsx}',
  ],
  prefix: "",
  theme: {
    container: {
      center: true,
      padding: "2rem",
      screens: {
        "2xl": "1400px",
      },
    },
    extend: {
      colors: {
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
        },
        secondary: {
          DEFAULT: "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },
        destructive: {
          DEFAULT: "hsl(var(--destructive))",
          foreground: "hsl(var(--destructive-foreground))",
        },
        muted: {
          DEFAULT: "hsl(var(--muted))",
          foreground: "hsl(var(--muted-foreground))",
        },
        accent: {
          DEFAULT: "hsl(var(--accent))",
          foreground: "hsl(var(--accent-foreground))",
        },
        popover: {
          DEFAULT: "hsl(var(--popover))",
          foreground: "hsl(var(--popover-foreground))",
        },
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
      keyframes: {
        "accordion-down": {
          from: { height: "0" },
          to: { height: "var(--radix-accordion-content-height)" },
        },
        "accordion-up": {
          from: { height: "var(--radix-accordion-content-height)" },
          to: { height: "0" },
        },
      },
      animation: {
        "accordion-down": "accordion-down 0.2s ease-out",
        "accordion-up": "accordion-up 0.2s ease-out",
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
}
```

### STEP 4: Create Environment Configuration

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/.env`:
```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
VITE_PUBLIC_URL=http://localhost:5173
```

### STEP 5: Create Directory Structure

```bash
cd /Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src

# Create all required directories
mkdir -p api components/agent components/chat components/common components/layout
mkdir -p hooks pages services store types utils
```

### STEP 6: Create Core Files

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/api/client.ts`:
```typescript
import axios, { AxiosInstance } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Request interceptor for auth
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      // Token expired, redirect to login
      localStorage.removeItem('access_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/services/websocket.ts`:
```typescript
import { io, Socket } from 'socket.io-client';

class WebSocketService {
  private socket: Socket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;

  connect(url: string, token: string): Socket {
    if (this.socket?.connected) {
      return this.socket;
    }

    this.socket = io(url, {
      auth: { token },
      transports: ['websocket'],
      reconnection: true,
      reconnectionDelay: 1000,
      reconnectionAttempts: this.maxReconnectAttempts,
    });

    this.socket.on('connect', () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
    });

    this.socket.on('disconnect', (reason) => {
      console.log('WebSocket disconnected:', reason);
    });

    this.socket.on('connect_error', (error) => {
      console.error('WebSocket connection error:', error);
      this.reconnectAttempts++;
    });

    return this.socket;
  }

  disconnect(): void {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
    }
  }

  getSocket(): Socket | null {
    return this.socket;
  }

  isConnected(): boolean {
    return this.socket?.connected || false;
  }
}

export default new WebSocketService();
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/types/index.ts`:
```typescript
export interface User {
  id: string;
  username: string;
  email: string;
  created_at: string;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  metadata?: Record<string, any>;
}

export interface Document {
  id: string;
  name: string;
  type: string;
  size: number;
  uploaded_at: string;
  processed: boolean;
}

export interface AgentResponse {
  message: string;
  tools_used: string[];
  execution_time: number;
  metadata: Record<string, any>;
}

export interface ChatSession {
  id: string;
  messages: Message[];
  created_at: string;
  updated_at: string;
}
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/store/authStore.ts`:
```typescript
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  login: (user: User, token: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      login: (user, token) => {
        localStorage.setItem('access_token', token);
        set({ user, token, isAuthenticated: true });
      },
      logout: () => {
        localStorage.removeItem('access_token');
        set({ user: null, token: null, isAuthenticated: false });
      },
    }),
    {
      name: 'auth-storage',
    }
  )
);
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/App.tsx`:
```typescript
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster } from 'react-hot-toast';
import { useAuthStore } from './store/authStore';

// Pages
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import AgentPage from './pages/AgentPage';
import DocumentsPage from './pages/DocumentsPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />;
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<PrivateRoute><DashboardPage /></PrivateRoute>} />
            <Route path="/agent" element={<PrivateRoute><AgentPage /></PrivateRoute>} />
            <Route path="/documents" element={<PrivateRoute><DocumentsPage /></PrivateRoute>} />
          </Routes>
          <Toaster position="top-right" />
        </div>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/main.tsx`:
```typescript
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/index.css`:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 222.2 84% 4.9%;
    --card: 0 0% 100%;
    --card-foreground: 222.2 84% 4.9%;
    --popover: 0 0% 100%;
    --popover-foreground: 222.2 84% 4.9%;
    --primary: 222.2 47.4% 11.2%;
    --primary-foreground: 210 40% 98%;
    --secondary: 210 40% 96.1%;
    --secondary-foreground: 222.2 47.4% 11.2%;
    --muted: 210 40% 96.1%;
    --muted-foreground: 215.4 16.3% 46.9%;
    --accent: 210 40% 96.1%;
    --accent-foreground: 222.2 47.4% 11.2%;
    --destructive: 0 84.2% 60.2%;
    --destructive-foreground: 210 40% 98%;
    --border: 214.3 31.8% 91.4%;
    --input: 214.3 31.8% 91.4%;
    --ring: 222.2 84% 4.9%;
    --radius: 0.5rem;
  }

  .dark {
    --background: 222.2 84% 4.9%;
    --foreground: 210 40% 98%;
    --card: 222.2 84% 4.9%;
    --card-foreground: 210 40% 98%;
    --popover: 222.2 84% 4.9%;
    --popover-foreground: 210 40% 98%;
    --primary: 210 40% 98%;
    --primary-foreground: 222.2 47.4% 11.2%;
    --secondary: 217.2 32.6% 17.5%;
    --secondary-foreground: 210 40% 98%;
    --muted: 217.2 32.6% 17.5%;
    --muted-foreground: 215 20.2% 65.1%;
    --accent: 217.2 32.6% 17.5%;
    --accent-foreground: 210 40% 98%;
    --destructive: 0 62.8% 30.6%;
    --destructive-foreground: 210 40% 98%;
    --border: 217.2 32.6% 17.5%;
    --input: 217.2 32.6% 17.5%;
    --ring: 212.7 26.8% 83.9%;
  }
}
```

### STEP 7: Create Page Components

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/pages/LoginPage.tsx`:
```typescript
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiClient } from '../api/client';
import { useAuthStore } from '../store/authStore';

export default function LoginPage() {
  const navigate = useNavigate();
  const login = useAuthStore((state) => state.login);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await apiClient.post('/api/v1/auth/login', {
        username,
        password,
      });

      const { access_token, user } = response.data;
      login(user, access_token);
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="max-w-md w-full space-y-8 p-8 bg-white rounded-lg shadow">
        <h2 className="text-3xl font-bold text-center">Sign In</h2>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Username
            </label>
            <input
              type="text"
              required
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Password
            </label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md"
            />
          </div>
          {error && (
            <div className="text-red-600 text-sm">{error}</div>
          )}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-2 px-4 border border-transparent rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>
      </div>
    </div>
  );
}
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/frontend/src/pages/AgentPage.tsx`:
```typescript
import React, { useState, useEffect, useRef } from 'react';
import { apiClient } from '../api/client';
import webSocketService from '../services/websocket';
import { Message } from '../types';
import { useAuthStore } from '../store/authStore';

export default function AgentPage() {
  const token = useAuthStore((state) => state.token);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (token) {
      const socket = webSocketService.connect(
        import.meta.env.VITE_WS_URL || 'ws://localhost:8000',
        token
      );

      socket.on('message', (data: Message) => {
        setMessages((prev) => [...prev, data]);
      });

      return () => {
        webSocketService.disconnect();
      };
    }
  }, [token]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await apiClient.post('/api/v1/agent/query', {
        message: input,
        session_id: 'default',
      });

      const assistantMessage: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date().toISOString(),
        metadata: response.data.metadata,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen">
      <header className="bg-white shadow p-4">
        <h1 className="text-2xl font-bold">AI Agent Chat</h1>
      </header>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${
              message.role === 'user' ? 'justify-end' : 'justify-start'
            }`}
          >
            <div
              className={`max-w-2xl px-4 py-2 rounded-lg ${
                message.role === 'user'
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-200 text-gray-800'
              }`}
            >
              {message.content}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="p-4 bg-white border-t">
        <div className="flex space-x-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message..."
            disabled={loading}
            className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </form>
    </div>
  );
}
```

### STEP 8: Fix Backend Issues

**Fix 1**: Update ChromaDB initialization in `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/api/app.py`:

Find line with `ChromaDBManager(persist_directory=...)` and change to:
```python
chroma_db = ChromaDBManager(path=os.getenv("CHROMADB_PATH", "./data/chromadb"))
```

**Fix 2**: Update AuthUtils in `/Users/abluhm/AI_Projects/multimodal-ai-agent/backend/api/middleware.py`:

Change the `create_access_token` method to use default secret_key:
```python
@staticmethod
def create_access_token(
    data: dict,
    secret_key: str = None,
    expires_delta: Optional[timedelta] = None
) -> str:
    """Create a JWT access token"""
    if not secret_key:
        secret_key = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    # rest of the method remains the same
```

### STEP 9: Start Everything

```bash
# Terminal 1: Start Backend
cd /Users/abluhm/AI_Projects/multimodal-ai-agent
source venv/bin/activate
uvicorn backend.api.app:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start Frontend
cd /Users/abluhm/AI_Projects/multimodal-ai-agent/frontend
npm run dev
```

### STEP 10: Test the System

1. Open browser to http://localhost:5173
2. Register a test user at /register (create this page similar to login)
3. Login with the test user
4. Test agent chat functionality
5. Test document upload
6. Verify WebSocket connection

## PHASE 6: TESTING

### Create Test Suite

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/tests/test_api.py`:
```python
import pytest
from fastapi.testclient import TestClient
from backend.api.app import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_login():
    response = client.post("/api/v1/auth/login", json={
        "username": "testuser",
        "password": "testpass"
    })
    assert response.status_code in [200, 401]

def test_agent_query_unauthorized():
    response = client.post("/api/v1/agent/query", json={
        "message": "Hello"
    })
    assert response.status_code == 401

def test_document_upload():
    # Test document upload endpoint
    files = {'file': ('test.txt', b'Test content', 'text/plain')}
    response = client.post("/api/v1/document/upload", files=files)
    assert response.status_code in [200, 401]
```

**Run Tests**:
```bash
cd /Users/abluhm/AI_Projects/multimodal-ai-agent
source venv/bin/activate
pytest tests/
```

## PHASE 7: DEPLOYMENT

### Docker Configuration

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/Dockerfile`:
```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/ ./backend/
COPY data/ ./data/
COPY .env .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "backend.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/docker-compose.yml`:
```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_MODE=no_docker
      - CHROMADB_PATH=/app/data/chromadb
    volumes:
      - ./data:/app/data
      - ./.env:/app/.env
    networks:
      - agent-network

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://backend:8000
    depends_on:
      - backend
    networks:
      - agent-network

networks:
  agent-network:
    driver: bridge
```

### Production Deployment Script

**Create** `/Users/abluhm/AI_Projects/multimodal-ai-agent/deploy.sh`:
```bash
#!/bin/bash

echo "🚀 Deploying Multimodal AI Agent..."

# Build frontend
cd frontend
npm run build

# Build Docker images
cd ..
docker-compose build

# Start services
docker-compose up -d

echo "✅ Deployment complete!"
echo "📍 Backend: http://localhost:8000"
echo "📍 Frontend: http://localhost:3000"
echo "📍 API Docs: http://localhost:8000/docs"
```

## FINAL CHECKLIST

### Backend Completion Tasks
- [ ] Fix ChromaDB initialization parameter issue
- [ ] Fix AuthUtils default secret_key
- [ ] Add missing Pydantic models in models.py
- [ ] Test all API endpoints
- [ ] Add proper error handling
- [ ] Implement rate limiting
- [ ] Add logging throughout

### Frontend Completion Tasks
- [ ] Create all page components
- [ ] Implement document upload UI
- [ ] Add memory visualization
- [ ] Create dashboard with metrics
- [ ] Add dark mode toggle
- [ ] Implement responsive design
- [ ] Add loading states
- [ ] Handle error states

### Integration Tasks
- [ ] Test WebSocket connection
- [ ] Verify authentication flow
- [ ] Test file uploads
- [ ] Validate agent responses
- [ ] Check memory persistence
- [ ] Verify tool execution

### Testing Tasks
- [ ] Write unit tests for backend
- [ ] Write unit tests for frontend
- [ ] Create integration tests
- [ ] Perform load testing
- [ ] Security testing
- [ ] User acceptance testing

### Documentation Tasks
- [ ] API documentation
- [ ] User guide
- [ ] Developer documentation
- [ ] Deployment guide
- [ ] Troubleshooting guide

### Deployment Tasks
- [ ] Set up CI/CD pipeline
- [ ] Configure monitoring
- [ ] Set up logging aggregation
- [ ] Configure backups
- [ ] Security hardening
- [ ] Performance optimization

## CRITICAL FILES TO VERIFY

Before considering the project complete, ensure these files exist and are functional:

1. **Backend Core**:
   - `/backend/api/app.py` - Main FastAPI application
   - `/backend/api/models.py` - All Pydantic models
   - `/backend/api/middleware.py` - Authentication middleware
   - All route files in `/backend/api/routes/`

2. **Frontend Core**:
   - `/frontend/src/App.tsx` - Main React app
   - `/frontend/src/api/client.ts` - API client
   - `/frontend/src/services/websocket.ts` - WebSocket service
   - All page components in `/frontend/src/pages/`

3. **Configuration**:
   - `/.env` - Environment variables with all keys
   - `/frontend/.env` - Frontend environment variables
   - `/docker-compose.yml` - Docker orchestration
   - `/requirements.txt` - Python dependencies

## TROUBLESHOOTING GUIDE

### Common Issues and Solutions

1. **Import Errors**:
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt`
   - Check Python path includes project directory

2. **Database Connection Issues**:
   - ChromaDB: Ensure path exists and is writable
   - Neo4j: Check connection string and credentials

3. **API Not Starting**:
   - Check port 8000 is not in use
   - Verify all environment variables are set
   - Check for syntax errors in Python files

4. **Frontend Build Errors**:
   - Delete `node_modules` and reinstall
   - Clear npm cache: `npm cache clean --force`
   - Ensure Node.js version is 18+

5. **WebSocket Connection Failed**:
   - Verify CORS settings in backend
   - Check WebSocket URL in frontend .env
   - Ensure authentication token is valid

## ENVIRONMENT VARIABLES REFERENCE

### Backend (.env)
```env
# LLM API Keys
ANTHROPIC_API_KEY=your_anthropic_key_here
OPENAI_API_KEY=your_openai_key_here
GROQ_API_KEY=your_groq_key_here

# Database Configuration
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=multimodal123!

# Application Settings
APP_ENV=development
LOG_LEVEL=INFO
SECRET_KEY=your_secret_key_here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=30

# ChromaDB
CHROMADB_PATH=/Users/abluhm/AI_Projects/multimodal-ai-agent/data/chromadb
CHROMADB_PERSIST=true
DATABASE_MODE=no_docker
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
VITE_PUBLIC_URL=http://localhost:5173
```

## COMPLETION VERIFICATION

To verify the project is 100% complete:

1. **Start Backend**:
   ```bash
   cd /Users/abluhm/AI_Projects/multimodal-ai-agent
   source venv/bin/activate
   uvicorn backend.api.app:app --reload
   ```
   - Visit http://localhost:8000/docs
   - All endpoints should be visible
   - Health check returns {"status": "healthy"}

2. **Start Frontend**:
   ```bash
   cd /Users/abluhm/AI_Projects/multimodal-ai-agent/frontend
   npm run dev
   ```
   - Visit http://localhost:5173
   - Login page should appear
   - No console errors

3. **Test Core Features**:
   - Create a user account
   - Login successfully
   - Send a message to the agent
   - Upload a document
   - View memory graph
   - Execute a tool

4. **Run Tests**:
   ```bash
   cd /Users/abluhm/AI_Projects/multimodal-ai-agent
   pytest tests/
   ```
   - All tests should pass

5. **Check Logs**:
   - No error messages in terminal
   - WebSocket connects successfully
   - API requests return 200 status

## PROJECT COMPLETION METRICS

The project is considered 100% complete when:

✅ All backend endpoints are functional
✅ Frontend UI is complete and responsive
✅ WebSocket real-time communication works
✅ Authentication and authorization functional
✅ Document processing works for all formats
✅ Agent can execute all tools
✅ Memory persistence is working
✅ All tests pass
✅ Documentation is complete
✅ Deployment scripts work

## FINAL NOTES

This super prompt contains EVERYTHING needed to complete the Multimodal AI Agent project from 70% to 100%. Follow each step sequentially, test thoroughly, and ensure all components integrate properly.

**Remember**:
- Always activate the virtual environment before working on backend
- Test each component individually before integration
- Keep the .env files updated with correct values
- Commit changes to git frequently
- Document any deviations from this guide

**Project Path**: `/Users/abluhm/AI_Projects/multimodal-ai-agent`
**Python Version**: 3.12
**Node Version**: 18+

END OF SUPER PROMPT

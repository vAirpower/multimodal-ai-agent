// User and Authentication Types
export interface User {
  id: string
  email: string
  name: string
  role: 'admin' | 'user'
  createdAt: string
  updatedAt: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  password: string
  name: string
  confirmPassword?: string
}

// Chat Types
export interface Message {
  id: string
  conversationId: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: string
  metadata?: Record<string, any>
  tools?: ToolCall[]
  attachments?: Attachment[]
}

export interface ChatMessage {
  id: string
  conversationId: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: string
  metadata?: Record<string, any>
  tools?: ToolCall[]
  attachments?: Attachment[]
}

export interface Conversation {
  id: string
  title: string
  userId: string
  messages: Message[]
  createdAt: string
  updatedAt: string
  metadata?: Record<string, any>
}

export interface ToolCall {
  id: string
  name: string
  arguments: Record<string, any>
  result?: any
  status: 'pending' | 'running' | 'completed' | 'failed'
}

// Document Types
export interface Document {
  id: string
  name: string
  type: string
  size: number
  mimeType: string
  content?: string
  embedding?: number[]
  metadata?: Record<string, any>
  uploadedAt: string
  processedAt?: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  error?: string
}

export interface Attachment {
  id: string
  documentId: string
  name: string
  type: string
  url: string
}

// Memory Types
export interface Memory {
  id: string
  userId: string
  type: 'episodic' | 'semantic' | 'procedural'
  content: string
  context?: string
  embedding?: number[]
  metadata?: Record<string, any>
  createdAt: string
  updatedAt: string
  accessCount: number
  lastAccessedAt: string
}

export interface MemoryRelation {
  id: string
  sourceId: string
  targetId: string
  relationType: string
  strength: number
  metadata?: Record<string, any>
}

// Agent Types
export interface Agent {
  id: string
  name: string
  description: string
  model: string
  temperature: number
  maxTokens: number
  systemPrompt: string
  tools: string[]
  capabilities: string[]
  status: 'active' | 'inactive' | 'maintenance'
}

export interface AgentConfig {
  model: string
  temperature: number
  maxTokens: number
  topP?: number
  frequencyPenalty?: number
  presencePenalty?: number
  systemPrompt?: string
}

// Tool Types
export interface Tool {
  id: string
  name: string
  description: string
  category: string
  parameters: ToolParameter[]
  enabled: boolean
  status: 'active' | 'inactive'
  icon?: string
  rateLimit?: number
  cost?: number
  createdAt: string
  updatedAt: string
}

export interface ToolParameter {
  name: string
  type: 'string' | 'number' | 'boolean' | 'array' | 'object'
  description: string
  required: boolean
  default?: any
  enum?: string[]
}

// WebSocket Types
export type ConnectionStatus = 'connected' | 'disconnected' | 'connecting' | 'reconnecting' | 'error'

export interface WebSocketMessage {
  type: 'chat' | 'notification' | 'status' | 'error' | 'tool_call' | 'stream'
  payload: any
  timestamp: string
  id?: string
  metadata?: Record<string, any>
}

export interface WSMessage {
  type: 'chat' | 'notification' | 'status' | 'error' | 'tool_call' | 'stream'
  payload: any
  timestamp: string
}

export interface StreamChunk {
  id: string
  conversationId: string
  delta: string
  isComplete: boolean
}

// API Response Types
export interface ApiResponse<T> {
  data: T
  message?: string
  status: number
}

export interface APIResponse<T> {
  data: T
  message?: string
  status: number
}

export interface ApiError {
  message: string
  code: string
  details?: Record<string, any>
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  pageSize: number
  hasMore: boolean
}

// Settings Types
export interface Settings {
  theme: 'light' | 'dark' | 'system'
  language: string
  notifications: NotificationSettings
  privacy: PrivacySettings
  display: DisplaySettings
}

export interface NotificationSettings {
  enabled: boolean
  sound: boolean
  desktop: boolean
  email: boolean
  types: {
    messages: boolean
    documents: boolean
    system: boolean
  }
}

export interface PrivacySettings {
  shareAnalytics: boolean
  saveHistory: boolean
  allowDataExport: boolean
}

export interface DisplaySettings {
  fontSize: 'small' | 'medium' | 'large'
  fontFamily: string
  compactMode: boolean
  showTimestamps: boolean
  animationsEnabled: boolean
}

// Dashboard Types
export interface Stats {
  totalConversations: number
  totalMessages: number
  totalDocuments: number
  totalMemories: number
  activeAgents: number
  storageUsed: number
  apiCallsToday: number
  tokensUsedToday: number
}

export interface DashboardStats {
  totalConversations: number
  totalMessages: number
  totalDocuments: number
  totalMemories: number
  activeAgents: number
  storageUsed: number
  apiCallsToday: number
  tokensUsedToday: number
  recentActivity: Activity[]
}

export interface Activity {
  id: string
  type: 'conversation' | 'document' | 'memory' | 'system'
  action: string
  description: string
  timestamp: string
  metadata?: Record<string, any>
}

// Form Types
export interface FormField {
  name: string
  label: string
  type: 'text' | 'email' | 'password' | 'number' | 'select' | 'checkbox' | 'textarea' | 'file'
  placeholder?: string
  required?: boolean
  validation?: ValidationRule[]
  options?: SelectOption[]
}

export interface ValidationRule {
  type: 'required' | 'email' | 'minLength' | 'maxLength' | 'pattern' | 'custom'
  value?: any
  message: string
}

export interface SelectOption {
  value: string
  label: string
  disabled?: boolean
}

// Utility Types
export type Status = 'idle' | 'loading' | 'success' | 'error'

export interface LoadingState {
  isLoading: boolean
  message?: string
  progress?: number
}

export interface ErrorState {
  hasError: boolean
  message?: string
  code?: string
  retry?: () => void
}
